# Phase 04 — Cross-Project Source Research (ARM Mali / Android NVN Ports)

Date: `2026-11-26`  
Reference workspace: `D:\malipeanut-references` (read-only external checkouts; no runtime code copied or merged in this phase).

## Checked-Out Reference Repositories

| Repository | URL | Checked-Out Commit | License (Verified) | Relevance to MaliPeanutGPT |
|---|---|---|---|---|
| `nx2android-mtk` | `https://github.com/ak48835small/nx2android-mtk` | `552ffa7` | **MIT** (`nxnative/LICENSE`); `bcdec` MIT/Unlicense (`dm/third_party/bcdec/LICENSE`) | MediaTek Dimensity / Mali bring-up (`docs/MALI.md`), multi-FD gralloc handling in `pool_zero_copy`, sampler/border-color/linear-filter fallbacks. |
| `nx2android` | `https://github.com/shirai91/nx2android` | `2b6c4ee` | **MIT** (`nxnative/LICENSE`); `bcdec` MIT/Unlicense; `zstd` BSD-3-Clause | Mature AHB slab allocator, `zc_place`/`zc_unplace`, `nvn_dirty.c` lock-free state machine, `nvn_bc.c`, `nvn_deswizzle.c`, `gfx_vk_quirks.c`. |
| `BOTWRecompAndroid` | `https://github.com/mamcjr/BOTWRecompAndroid` | `208746b` | **MIT** (`LICENSE`) | Direct ARM Mali-G925 & r49p1+ findings (`rpcompat.c` Scudo churn, `copy_buffer_` 0-byte guard, `rt_kind_key` integer saturation, `gfast`/`gmap` arena, `wb_*` write-back, `bc1_astc.c`). |
| `MHGURecomp` | `https://github.com/morerokk/MHGURecomp` | `50903d8` | **MIT** (`LICENSE`) | Clean self-contained `bcn.c` BC1–BC5 decoder with SNORM `-128` clamping and Khronos rounding notes. |

*(Optional repositories `LASRecompAndroid`, `TOTKDroid`, `SMO-android-port` were not needed because all Priorities A–C were covered directly by the four primary repositories above.)*

---

## Priority A — Memory Mechanisms

### A1. `AHardwareBuffer` BLOB Allocation & Chunking
1. **Repository & Commit**: `nx2android-mtk` (`552ffa7`), `nx2android` (`2b6c4ee`).
2. **Source File & Function**: `nxnative/dm/android/gfx_vk_core.c` — `pool_zero_copy()` (`ZC_CHUNK = 0x10000000` / 256 MiB, `AHARDWAREBUFFER_FORMAT_BLOB`).
3. **Technical Explanation**: Allocates `AHardwareBuffer` with `AHARDWAREBUFFER_FORMAT_BLOB` and `CPU_READ_OFTEN | CPU_WRITE_OFTEN | GPU_DATA_BUFFER` usage, capping each chunk at 256 MiB (`ZC_CHUNK`) because large BLOBs trigger vendor gralloc allocator aborts.
4. **Existing Equivalent in Peanuts**: None for AHB; `dm/gfx/vk_android/vka_mem.c` `place()` allocates Vulkan `VkDeviceMemory` directly (`V.mali_staging`) or uses `V.fd_alias` (`vka_fd_probe`).
5. **Required Adaptation**: On Xiaomi 15T Pro (`Mali-G925` stock driver), `AHardwareBuffer` allocates a new gralloc buffer whose virtual address cannot replace an already-in-use fixed guest address unless `mmap(MAP_FIXED)` succeeds on its extracted DMA-BUF FD — which still requires `vkGetAndroidHardwareBufferPropertiesANDROID` + `MAP_SHARED | MAP_FIXED` testing before adoption.
6. **License Compatibility**: MIT (compatible with Peanuts / Banana Native).
7. **Implementation Risk**: **Medium–High** (MediaTek gralloc may reject `MAP_FIXED` or map uncached, causing slow CPU reads as noted in `nx2android-mtk/docs/MALI.md`: ~160 ms/16 MiB uncached readback).
8. **Acceptance Test**: Probe `AHardwareBuffer_allocate(BLOB)` -> `recv_fds` -> `mmap(MAP_FIXED)` + `vkBindBufferMemory` in a standalone self-test on Xiaomi 15T Pro and measure CPU read/write bandwidth vs Copy Mode.

### A2. Vulkan `AHardwareBuffer` Import
1. **Repository & Commit**: `nx2android` (`2b6c4ee`), `nx2android-mtk` (`552ffa7`).
2. **Source File & Function**: `nxnative/dm/android/gfx_vk_core.c` — `pool_zero_copy()`, `slab_new()`.
3. **Technical Explanation**: Queries `vkGetAndroidHardwareBufferPropertiesANDROID`, creates a `VkBuffer` with `VkExternalMemoryBufferCreateInfo(VK_EXTERNAL_MEMORY_HANDLE_TYPE_ANDROID_HARDWARE_BUFFER_BIT_ANDROID)`, and allocates dedicated `VkDeviceMemory` (`VkMemoryDedicatedAllocateInfo` + `VkImportAndroidHardwareBufferInfoANDROID`).
4. **Existing Equivalent in Peanuts**: `vka_dev.c` / `vka_readiness.c` currently detect `VK_ANDROID_external_memory_android_hardware_buffer` (`AHB ext=1` verified on Xiaomi 15T Pro), but do not import buffers.
5. **Required Adaptation**: Would only be useful for zero-copy if the extracted DMA-BUF FD maps `MAP_FIXED` at guest addresses and is CPU-cached; otherwise Copy Mode (`DM_VK_MALI_STAGING=1`) remains safer.
6. **License Compatibility**: MIT.
7. **Implementation Risk**: **Medium** (dedicated allocation per pool; MediaTek gralloc uncached CPU mapping hazard).
8. **Acceptance Test**: `vkGetAndroidHardwareBufferPropertiesANDROID` returns non-zero `memoryTypeBits` and `vkBindBufferMemory` succeeds on Xiaomi 15T Pro.

### A3. Native Handle & DMA-BUF Validation (and `memfd` / Opaque FD Fallback)
1. **Repository & Commit**: `nx2android-mtk` (`552ffa7`), `BOTWRecompAndroid` (`208746b`).
2. **Source File & Function**: `nx2android-mtk/nxnative/dm/android/gfx_vk_core.c` (`pool_zero_copy`); `BOTWRecompAndroid/runtime/nvn/vulkan/exec.c` (`vk_heap_place`, lines 5761–5795) & `memfd_probe.c`.
3. **Technical Explanation**: `nx2android` sends the AHB handle over an `AF_UNIX` `SOCK_SEQPACKET` `socketpair` (`AHardwareBuffer_sendHandleToUnixSocket` + `recv_fds`). `BOTWRecompAndroid` tries `VK_EXTERNAL_MEMORY_HANDLE_TYPE_OPAQUE_FD_BIT` and falls back to `VK_EXTERNAL_MEMORY_HANDLE_TYPE_DMA_BUF_BIT_EXT` when opaque FD export is rejected, logging `maxBufferSize` and `maxMemoryAllocationSize` on failure.
4. **Existing Equivalent in Peanuts**: `vka_fd_alias.h` (`vka_fd_probe`), which returned `-8` (`VK_ERROR_FEATURE_NOT_PRESENT`) on Xiaomi 15T Pro.
5. **Required Adaptation**: Already confirmed unavailable via `VK_KHR_external_memory_fd` on stock Mali-G925; keep as readiness/probe diagnostic only.
6. **License Compatibility**: MIT.
7. **Implementation Risk**: **Low**.
8. **Acceptance Test**: Readiness log accurately reports FD export / DMA-BUF probe result without crashing.

### A4. Multiple File Descriptors in MediaTek Gralloc
1. **Repository & Commit**: `nx2android-mtk` (`552ffa7`).
2. **Source File & Function**: `nxnative/dm/android/gfx_vk_core.c` — `pool_zero_copy()` (lines 344–357); `docs/MALI.md`.
3. **Technical Explanation**: MediaTek gralloc hands over multiple FDs in `native_handle` (e.g. 3 FDs on Dimensity Mali-G610: FD 0 returns `EPERM`, FD 2 returns `EINVAL`, and **FD 1** is the mappable DMA-BUF). `pool_zero_copy` iterates `fds[0..nfd-1]` and tests `mmap(PROT_READ | PROT_WRITE, MAP_SHARED)` on each.
4. **Existing Equivalent in Peanuts**: None (Peanuts does not use AHB pool mapping).
5. **Required Adaptation**: Essential to know if AHB zero-copy is ever prototyped on Dimensity 9400+ in Milestone 6.
6. **License Compatibility**: MIT.
7. **Implementation Risk**: **Low** (if gated behind a self-test).
8. **Acceptance Test**: Loop over all received FDs logs `dma-buf is fd X of N` rather than failing on `fds[0]`.

### A5. Guest Virtual Address Aliasing
1. **Repository & Commit**: `nx2android` (`2b6c4ee`).
2. **Source File & Function**: `nxnative/dm/android/gfx_vk_core.c` — `zc_place()`, `vk_pool_remap_ro()`, `zret_keep()`.
3. **Technical Explanation**: Replaces anonymous guest pool pages with `MAP_SHARED | MAP_FIXED` DMA-BUF pages, retains finalized pools up to 256 MiB (`ZRET_BYTES`) so CPU/GPU cache coherence isn't violated on teardown, and remaps read-only in one contiguous `mmap` during `nvn_dirty_defrag`.
4. **Existing Equivalent in Peanuts**: `dm/gfx/vk_android/vka_mem.c` `vka_gpu_addr_run()` + `nvn_sparse_run()` (handles NVN virtual pools mapped onto physical pools).
5. **Required Adaptation**: Already adapted in Milestone 3 via `mali_sync_dir()` in `vka_mem.c` (`nvn_sparse_run` resolution for Copy Mode).
6. **License Compatibility**: MIT.
7. **Implementation Risk**: **Low** (Copy Mode path already working).
8. **Acceptance Test**: Virtual-pool VBOs/IBOs/SSBOs/UBOs/buffer textures render without MMU faults (verified in Milestone 3).

### A6. Pool Registration, Nested Pools, and Destruction
1. **Repository & Commit**: `nx2android` (`2b6c4ee`).
2. **Source File & Function**: `nxnative/dm/android/gfx_vk_core.c` — `pool_within()`, `g_nest_mu`, `zcf_take()` / `zcf_free_now()`; `dm/gfx/nvn/nvn_dirty.c` (`MAX_RANGE = 262,144` paged blocks).
3. **Technical Explanation**: Prevents nested pool remaps from clobbering inner pools (`g_nest_mu`), recycles freed AHB buffers after fence completion (`zcf_free_now`), and uses lock-free paged blocks in `nvn_dirty.c` for up to 262k pools without reallocation.
4. **Existing Equivalent in Peanuts**: `vka_mem.c` `place()` / `unplace()` / `mali_seg_destroy()`, `g_sg`.
5. **Required Adaptation**: Ensure `unplace()` / `mali_seg_destroy()` in `vka_mem.c` never frees `s->buf`/`s->mem` while still referenced by an in-flight submission (already deferred via `vka_after(vka_fence_last() + 1, ...)`), and never run `join()`/`compact()` on `mali_mapped` segments.
6. **License Compatibility**: MIT.
7. **Implementation Risk**: **Low**.
8. **Acceptance Test**: Zero `GROUP_ERROR_FATAL` MMU faults across scene transitions and pool finalizations.

### A7. Shared Backing Storage (AHB Slab Allocator)
1. **Repository & Commit**: `nx2android` (`2b6c4ee`).
2. **Source File & Function**: `nxnative/dm/android/gfx_vk_core.c` — `slab_new()`, `slab_take()`, `slab_give()`.
3. **Technical Explanation**: Packs many small NVN pools into shared 2–8 MiB `AHardwareBuffer` slabs (`SLAB_SLOTS`), tracking per-slot retirement fences so small pools do not exhaust `maxMemoryAllocationCount` or gralloc FD limits.
4. **Existing Equivalent in Peanuts**: `vka_mem.c` allocates one `VkBuffer` + `VkDeviceMemory` per segment (`maxMemoryAllocationCount = 16384` on Mali-G925).
5. **Required Adaptation**: Only needed if Mali-G925 approaches the 16,384 allocation limit or if AHB zero-copy is pursued in Milestone 6.
6. **License Compatibility**: MIT.
7. **Implementation Risk**: **Medium**.
8. **Acceptance Test**: Allocation count stays well below `maxMemoryAllocationCount` under sustained play.

### A8. Copy Fallback
1. **Repository & Commit**: `BOTWRecompAndroid` (`208746b`), `nx2android-mtk` (`552ffa7`).
2. **Source File & Function**: `BOTWRecompAndroid/runtime/nvn/vulkan/exec.c` — `vk_heap_place()` (`NOT_PLACED()` + `gcopy_mode`); `nx2android-mtk/nxnative/dm/android/gfx_vk_core.c` (copied pool fallback).
3. **Technical Explanation**: When placed maps, FD export, and host-pointer import are unavailable (e.g., ARM Mali stock drivers), the backend keeps guest pools as normal CPU `mmap` memory and synchronizes ranges to/from Vulkan shadow/staging buffers per draw/dispatch/upload.
4. **Existing Equivalent in Peanuts**: `DM_VK_MALI_STAGING=1` (`V.mali_staging`) in `vka_mem.c`, `vka_draw.c`, `vka_tex.c`, `vka_tbuf.c`.
5. **Required Adaptation**: Milestone 3 fixed virtual-pool sync, `!vka_tex_gw_since` guards, and `vka_mali_sync_from_gpu`. Remaining Copy Mode gaps (such as `copy_bt(..., 0)` or `bcrt_flush` on `mali_bc_dec`) belong to Milestone 4.
6. **License Compatibility**: MIT.
7. **Implementation Risk**: **Low**.
8. **Acceptance Test**: Complete rendering in Copy Mode (`DM_VK_MALI_STAGING=1`) with no stale reads or overwrites.

### A9. GPU Arena (`gfast_buf`)
1. **Repository & Commit**: `BOTWRecompAndroid` (`208746b`).
2. **Source File & Function**: `runtime/nvn/vulkan/exec.c` — `gfast_info()`, `gfast_prepare()` (lines 5893–5955).
3. **Technical Explanation**: Allocates a 32 MiB device-local `gfast_buf` for compute dispatches that read/write global memory in loops, copying bound SSBO ranges into `gfast_buf` before dispatch and reversing `gfast_cp` copies after storing dispatches to avoid slow host-visible PCIe/uncached shader writes.
4. **Existing Equivalent in Peanuts**: `V.mali_staging` uses `type 0 (0x7)` which is already `DEVICE_LOCAL | HOST_VISIBLE | HOST_COHERENT` on Mali-G925 UMA.
5. **Required Adaptation**: Not required for correctness on Mali-G925 UMA (`type 0` has `DEVICE_LOCAL`), though `gfast_cp` reverse-copy pattern is a clean reference if compute-to-CPU writeback is ever needed.
6. **License Compatibility**: MIT.
7. **Implementation Risk**: **Low**.
8. **Acceptance Test**: Compute dispatches reading/writing SSBOs produce correct results.

### A10. `GMap` Address Translation
1. **Repository & Commit**: `BOTWRecompAndroid` (`208746b`).
2. **Source File & Function**: `runtime/nvn/vulkan/exec.c` — `gmap_tab[(GMAP_MAX + 1) * 4]` at binding `GMAP_BUFFER_INDEX` (lines 5889–5955).
3. **Technical Explanation**: Passes a compact `[guest_lo, guest_hi, arena_offset]` table to shaders so raw 64-bit guest pointers translate into bounds-checked offsets inside the GPU arena/copy buffer.
4. **Existing Equivalent in Peanuts**: `vka_mem_chunks()` -> `gmem_map` (`DMSH_GMEM_MAP_ENTRIES`) + `vka_mem_sink()`.
5. **Required Adaptation**: Verify that in `V.mali_staging` mode, `gmem_map` / `vka_mem_sink()` never exposes stale `s.bda` values after `unplace()` and that `gmem_map` includes all active shadow buffers.
6. **License Compatibility**: MIT.
7. **Implementation Risk**: **Low**.
8. **Acceptance Test**: Shaders using raw global memory (`BDA`) neither fault (`0x250002c2`) nor read zeros.

### A11. CPU/GPU Ownership and Synchronization
1. **Repository & Commit**: `BOTWRecompAndroid` (`208746b`).
2. **Source File & Function**: `runtime/nvn/vulkan/exec.c` — `cbwin` (`LARECOMP_CB_WINDOW`, lines 5533–5545) and `gfast_cp` post-dispatch copy-back.
3. **Technical Explanation**: Keeps CPU writes and GPU reads race-free in Mali Copy Mode by snapshotting/copying command/constant windows (`cbwin`) and tracking pending GPU writes so CPU-side syncs never clobber GPU outputs.
4. **Existing Equivalent in Peanuts**: `vka_tex_gw_since()` + `vka_mali_sync_from_gpu()` + `vka_mali_sync_ro()` epoch cache.
5. **Required Adaptation**: Verify whether any remaining GPU-written buffer or render target in EA SPORTS FC 27 (e.g., `bcrt_flush`, compute SSBOs, or `CopyTextureToBuffer`) misses GPU->CPU or GPU->image sync in Milestone 4.
6. **License Compatibility**: MIT.
7. **Implementation Risk**: **Medium**.
8. **Acceptance Test**: No flickering, missing geometry, or stale data between CPU and GPU passes.

### A12. Dirty-Page Tracking
1. **Repository & Commit**: `nx2android` (`2b6c4ee`).
2. **Source File & Function**: `nxnative/dm/gfx/nvn/nvn_dirty.c` — `PG_NONE`/`PG_PROT`/`PG_BUSY` state machine, `find_span()` (lines 14–80).
3. **Technical Explanation**: Fixes a signal-handler race where `mprotect` and `state` updates were reordered, and fixes `find_span()` to match a range containing the entire `[a, a+len)` span when adjacent 4 KiB guest pools share a 16 KiB host page.
4. **Existing Equivalent in Peanuts**: `dm/gfx/nvn/nvn_dirty.c` (Peanuts already shares the Banana Native ancestor; `find_span` and `PG_BUSY` should be checked if 16 KiB pages or race conditions appear).
5. **Required Adaptation**: Note Xiaomi 15T Pro uses 4 KiB pages (`page faults`, `4096` alignment), and `mprotect failures 0` in the device log; no change needed unless `mprotect` errors appear.
6. **License Compatibility**: MIT.
7. **Implementation Risk**: **Low**.
8. **Acceptance Test**: `mprotect failures 0` and `missed 0` in `[nvn] packaged textures` log line.

### A13. GPU Write-Back
1. **Repository & Commit**: `BOTWRecompAndroid` (`208746b`).
2. **Source File & Function**: `runtime/nvn/vulkan/exec.c` — `wb_eligible()`, `wb_queue()`, `wb_apply()`, `vk_last_writeback_seq()` (lines 2090–2215).
3. **Technical Explanation**: Maintains a two-tier staging ring (`WB_SMALL = 128` slots for <= 4 KiB targets, `WB_BIG = 32` slots up to 1 MiB for linear render targets), copies GPU-written targets out after their pass, waits if slots fill (never silently dropping), and swizzles/copies back to guest RAM on fence retirement.
4. **Existing Equivalent in Peanuts**: `vka_mali_sync_from_gpu()` (for buffers) and `copy_bt(..., 0)` (for `OP_COPY_T2B`, currently skipped for `mali_bc_dec`).
5. **Required Adaptation**: Direct blueprint if EA SPORTS FC 27 reads back GPU-rendered textures (`CopyTextureToBuffer` or `ReadTexels` on `mali_bc_dec` or `bcrt_flush()`).
6. **License Compatibility**: MIT.
7. **Implementation Risk**: **Medium**.
8. **Acceptance Test**: CPU readbacks of GPU-rendered targets return valid non-zero pixels without stalls.

---

## Priority B — Texture Mechanisms

### B1–B3. BC1–BC7 Decoding, Signed/Unsigned Variants, & BC6H HDR
1. **Repository & Commit**: `nx2android` (`2b6c4ee`), `MHGURecomp` (`50903d8`), `BOTWRecompAndroid` (`208746b`).
2. **Source File & Function**:
   - `nx2android/nxnative/dm/gfx/tex/nvn_bc.c` (`nvn_bc_decode`, `nvn_bc_pixel_size`, `nvn_bc_block_size`) wrapping `bcdec.h` (`BCDEC_BC4BC5_PRECISE`).
   - `MHGURecomp/runtime/nvn/bcn.c` (`color_block`, `channel_block`).
   - `BOTWRecompAndroid/runtime/nvn/bc1_astc.c` (lossless BC1 -> ASTC 4x4 transcoding).
3. **Technical Explanation**:
   - `nvn_bc.c` decodes all NVN formats `0x41..0x50`: BC1/2/3/7 -> `RGBA8` (forcing alpha=255 for opaque BC1 `0x41`/`0x45`), BC4 UNORM/SNORM (`0x49`/`0x4a`) -> `R8`, BC5 UNORM/SNORM (`0x4b`/`0x4c`) -> `R8G8`, BC6H SF16/UF16 (`0x4f`/`0x50`) -> `RGBA16F` (`0x3c00` alpha=1.0). Copies blocks to aligned `uint64_t in[2]` to prevent unaligned loads.
   - `MHGURecomp/bcn.c` clamps SNORM `-128` to `-127` per Khronos RGTC spec.
   - `BOTWRecompAndroid/bc1_astc.c` losslessly transcodes BC1 to ASTC 4x4 (16 bytes/block instead of 64 bytes/block RGBA8 — 4x memory bandwidth savings on Mali!).
4. **Existing Equivalent in Peanuts**: `dm/gfx/vk_android/vka_bc_dec.cpp` (uses Skyline/SwiftShader `bc_decoder`, MPL-2.0) decoding BC1–BC7 to `RGBA8` (`BC1..5,7`) and `RGBA16F` (`BC6H`).
5. **Required Adaptation**: **Verify `vka_bc_dec.cpp` / `vka_tex.c` against `0x41..0x50` signed/unsigned formats and `R8`/`R8G8` vs `RGBA8` channel expectations** — notably, Peanuts decodes BC4/BC5 to `RGBA8` whereas `nx2android` decodes BC4 -> `R8` and BC5 -> `R8G8` (check if swizzles/alpha or shader expectations differ on EA SPORTS FC 27 skin/normal/UI textures!). Also `bc1_astc.c` is a great Milestone 6 memory optimization.
6. **License Compatibility**: `nvn_bc.c` & `bcn.c` & `bc1_astc.c` are **MIT**; `bcdec.h` is **MIT / Unlicense**; Peanuts `bc_decoder` is **MPL-2.0**. All compatible.
7. **Implementation Risk**: **Low** (already have `vka_bc_dec.cpp`; only verify edge cases in Milestone 4).
8. **Acceptance Test**: UI font/badge atlases and player skin/kit textures render without dashed/striped blocks or green/red noise.

### B4–B5. CPU Texture Upload & Buffer-to-Texture Copies
1. **Repository & Commit**: `BOTWRecompAndroid` (`208746b`), `nx2android` (`2b6c4ee`).
2. **Source File & Function**: `BOTWRecompAndroid/runtime/nvn/vulkan/exec.c` — `copy_buffer_()` (`vk_copies_nonempty`, lines 5899–5910); `nx2android/nxnative/dm/gfx/tex/nvn_bc.c` (`fits()` overflow checks).
3. **Technical Explanation**: `BOTWRecompAndroid` discovered that **0-byte `VkBufferCopy` regions** reached `vkCmdCopyBuffer` and failed Vulkan validation specifically on **Mali-G925**, so `copy_buffer_()` filters empty regions. `nvn_bc.c` validates strides/slices with overflow-safe division before pointer math.
4. **Existing Equivalent in Peanuts**: `vka_tex.c` (`upload_fill`, `upload_rows_tracked`, `upload_bands_tracked`), `vka_exec.c` (`copy_bt`).
5. **Required Adaptation**: Audit `copy_bt` and `upload_sparse_parts` for `mali_bc_dec` stride/slice/zero-size edge cases in Milestone 4.
6. **License Compatibility**: MIT.
7. **Implementation Risk**: **Low**.
8. **Acceptance Test**: Zero validation errors and clean texture uploads across all mip levels and sparse tiles.

### B6–B7. Switch Block-Linear Deswizzling & Mipmap Chains
1. **Repository & Commit**: `nx2android` (`2b6c4ee`).
2. **Source File & Function**: `nxnative/dm/gfx/tex/nvn_deswizzle.c` — `nvn_bl_offset()`, `nvn_deswizzle_geom()`, `move()`.
3. **Technical Explanation**: Implements Tegra X1 GOB addressing (`64 bytes x 8 rows`), per-level `tileH`/`tileD` (`nvn_tex_level_tiles`), padded row GOB widths (`lb = nvn_tex_level_gobs(d, level) * 64` for sparse tiled levels), and a 64-byte whole-GOB fast copy path (`DM_MOVIE_FAST`).
4. **Existing Equivalent in Peanuts**: `dm/gfx/tex/nvn_deswizzle.c` (same upstream lineage).
5. **Required Adaptation**: Verify that when `vka_tex.c` calls `vka_bc_decode()` on `mali_bc_dec` textures across mip levels and sparse tiled levels (`upload_sparse_parts`), the deswizzled pitch matches `grid_w * bpb` (especially for non-multiple-of-4 or padded GOB mip levels!).
6. **License Compatibility**: MIT.
7. **Implementation Risk**: **Low–Medium** (a pitch mismatch on mip levels or sparse textures produces exact dashed/striped grid artifacts like those seen in Milestone 3 Team Select!).
8. **Acceptance Test**: Mipmapped and sparse BCn textures render cleanly at all zoom levels.

### B8–B9. Texture Views & GPU-Written Textures
1. **Repository & Commit**: `BOTWRecompAndroid` (`208746b`).
2. **Source File & Function**: `runtime/nvn/vulkan/exec.c` — `rt_kind_key()` & `rt_format()` (lines 3837–3865).
3. **Technical Explanation**: Two critical Mali findings:
   - **Texture view format typing**: When a game renders into a BC texture through an uncompressed integer view (e.g. `RGBA16_UINT`, one texel = one BC4 block), typing the shader by the texture's base format (`BC` = float) instead of `rt_format()` causes Mali to write floats into an integer target -> **all-zero blocks**.
   - **Mali integer saturation**: NVIDIA Maxwell writes low bits of wider registers into `R8`/`R16` integer RTs; **Mali saturates instead** (`0xFFFF`). `rt_kind_key()` introduces dedicated shader keys (`5..8`) for 8/16-bit integer RTs on Mali to mask/narrow outputs.
4. **Existing Equivalent in Peanuts**: `vka_draw.c` `bcrt_attach()` / `bcrt_flush()` + `R.ckind[i]` (which handles `mali_bc_dec` RTs by writing to a shadow attachment and copying blocks into `vka_addr(im->mem + off)` without updating `im->img`!).
5. **Required Adaptation**: Directly relevant to **Milestone 4**! In Peanuts `vka_draw.c:525`, `bcrt_flush()` + `vka_tex.c:1876` (`g_bc_sync`) must be audited for `mali_bc_dec` render targets and integer RT views.
6. **License Compatibility**: MIT.
7. **Implementation Risk**: **Medium**.
8. **Acceptance Test**: Dynamically rendered UI/badge/atlas/BCn render targets display valid graphics instead of striped/black blocks.

---

## Priority C — Vulkan Compatibility Mechanisms

### C1. Null Descriptor Fallback
1. **Repository & Commit**: `nx2android-mtk` (`552ffa7`), `BOTWRecompAndroid` (`208746b`).
2. **Source File & Function**: `nx2android-mtk/docs/MALI.md` & `gfx_vk_core.c`; `BOTWRecompAndroid/runtime/nvn/vulkan/device.c` (lines 897–909).
3. **Technical Explanation**: ARM Mali stock drivers lack `VK_EXT_robustness2` (`nullDescriptor = false`, verified on Xiaomi 15T Pro: `null descriptors no`). `nx2android-mtk` binds dummy views/buffers for all unbound slots.
4. **Existing Equivalent in Peanuts**: `vka_draw.c` (`g_zero.buf`, `g_sink.buf`, `placeholder()`).
5. **Required Adaptation**: Verify that every unbound or fallback UBO/SSBO/texel/image slot binds a valid non-null descriptor matching the shader's expected descriptor type and dimension.
6. **License Compatibility**: MIT.
7. **Implementation Risk**: **Low**.
8. **Acceptance Test**: Zero `VK_NULL_HANDLE` descriptor writes when `V.null_desc == 0`.

### C2. Descriptor Limits
1. **Repository & Commit**: `nx2android-mtk` (`552ffa7`).
2. **Source File & Function**: `nxnative/dm/android/gfx_vk_core.c` (`V.family == GF_MALI`), `docs/MALI.md`.
3. **Technical Explanation**: Older Bifrost Mali GPUs cap per-stage samplers/sampled images at 16, whereas Valhall+ (like Mali-G610 and Xiaomi 15T Pro's Mali-G925) report 500,000+ (`maxPerStageDescriptorSampledImages`).
4. **Existing Equivalent in Peanuts**: `vka_readiness.c` / `vka_dev.c` already log limits.
5. **Required Adaptation**: None needed on Mali-G925 (Valhall/5th-Gen).
6. **License Compatibility**: MIT.
7. **Implementation Risk**: **Low**.
8. **Acceptance Test**: Readiness & device logs confirm limits exceed shader binding counts.

### C3. Render-Pass Fallback (Mali r49+ Scudo Churn Fix!)
1. **Repository & Commit**: `BOTWRecompAndroid` (`208746b`).
2. **Source File & Function**: `runtime/nvn/vulkan/rpcompat.c` (`vk_begin_rendering`, `vk_rp_compat`, `get_fb`) + `device.c` (`vk_dyn_render_auto_default`, lines 715–733).
3. **Technical Explanation**: On **ARM Mali r49+ (including Xiaomi 15T Pro `v1.r49p1`)**, `vkCmdBeginRendering` (`VK_KHR_dynamic_rendering`) triggers heavy **Scudo `mmap`/`munmap` churn** inside the proprietary driver. `BOTWRecompAndroid` defaults Mali r49+ to cached classic `VkRenderPass` + `VkFramebuffer` objects (`rpcompat.c`) via `LARECOMP_NO_DYNAMIC_RENDERING=1`.
4. **Existing Equivalent in Peanuts**: Peanuts already has classic render pass support (`DM_VK_CLASSIC_RP` when `V.imageless` is true; `vka_draw.c` / `vka_pso.c`).
5. **Required Adaptation**: Test `DM_VK_CLASSIC_RP=1` on Xiaomi 15T Pro (or gate it on Mali r49+ in Milestone 6) to eliminate driver `mmap` churn and frame hitches.
6. **License Compatibility**: MIT.
7. **Implementation Risk**: **Low** (Peanuts already has the `DM_VK_CLASSIC_RP` switch).
8. **Acceptance Test**: Compare `memory maps` count and frame pacing with `DM_VK_CLASSIC_RP=0` vs `=1` on Xiaomi 15T Pro.

### C4. SPIR-V Compatibility
1. **Repository & Commit**: `nx2android` (`2b6c4ee`), `BOTWRecompAndroid` (`208746b`).
2. **Source File & Function**: `nx2android/nxnative/dm/android/gfx_vk_shader.c` (per-stage DescriptorSet decoration rewrite); `BOTWRecompAndroid/device.c` (32-bit `shaderInt64` fallback, `maintenance5` PointSize).
3. **Technical Explanation**: Ensures SPIR-V avoids unsupported capabilities (`shaderInt64` if missing, `KHR_maintenance5` for PointSize=1). On Xiaomi 15T Pro, `KHR_maintenance5` and `shaderInt64` ARE present, while subgroup size is 16 (`stages 0x3f30`, no vertex/geometry subgroups).
4. **Existing Equivalent in Peanuts**: `vka_shader.c` rewrites 64-lane shaders to 1-lane subgroups (`one-invocation subgroups`) when stage subgroup size != 64 or unpinnable.
5. **Required Adaptation**: Audit in Milestone 4 whether any Kick Off match shader using subgroup operations + 1-lane rewrite (e.g., cluster/light culling or skinning) produces wrong results when `subgroupSize == 16`!
6. **License Compatibility**: MIT.
7. **Implementation Risk**: **Medium**.
8. **Acceptance Test**: Match compute/fragment shaders produce valid non-zero lighting and visibility outputs on Mali-G925.

### C5. Storage Image Formats
1. **Repository & Commit**: `BOTWRecompAndroid` (`208746b`).
2. **Source File & Function**: `runtime/nvn/vulkan/device.c` (lines 865–871).
3. **Technical Explanation**: Explicitly checks and enables `shaderStorageImageExtendedFormats` and `shaderStorageImageWriteWithoutFormat` alongside `shaderFloat16`.
4. **Existing Equivalent in Peanuts**: `vka_readiness.c:205-206` & `vka_tex.c:581` (`VK_FORMAT_FEATURE_STORAGE_IMAGE_BIT`).
5. **Required Adaptation**: Verify no storage image format mismatch occurs in `vka_tex.c` when `mali_bc_dec` omits `STORAGE_BIT` or `COLOR_ATTACHMENT_BIT`.
6. **License Compatibility**: MIT.
7. **Implementation Risk**: **Low**.
8. **Acceptance Test**: Zero `VkImageCreateInfo` / `VkImageViewCreateInfo` failures on storage images.

### C6. Mali-Specific Synchronization & Driver Issues
1. **Repository & Commit**: `BOTWRecompAndroid` (`208746b`), `nx2android-mtk` (`552ffa7`).
2. **Source File & Functions**:
   - `BOTWRecompAndroid/device.c` (`lines 572–591`): Disables `VK_EXT_external_memory_host` + `gres` on Mali r54p1+ (caused **missing menu text & grey blocks** + OOM).
   - `BOTWRecompAndroid/exec.c` (`copy_buffer_`, `lines 5897–5910`): Drops 0-byte `vkCmdCopyBuffer` regions (fails validation on **Mali-G925**).
   - `BOTWRecompAndroid/exec.c` (`rt_kind_key`, `lines 3837–3865`): Masks integer RT outputs on Mali to prevent saturation.
   - `BOTWRecompAndroid/rpcompat.c`: Avoids `vkCmdBeginRendering` Scudo churn on **Mali r49+**.
   - `nx2android-mtk/docs/MALI.md`: Handles `customBorderColorWithoutFormat=false` (transparent/opaque black/white fallback) and `VK_FORMAT_FEATURE_SAMPLED_IMAGE_FILTER_LINEAR_BIT` missing on 32-bit float formats (nearest twin).
3. **Existing Equivalent in Peanuts**: `vka_tex.c` (`sampler_of`, `tex_fmt`), `vka_dev.c`.
4. **Required Adaptation**: Check `vka_tex.c` border-color / 32-bit float filter fallbacks and `vka_exec.c` / `vka_mem.c` for any 0-byte `vkCmdCopyBuffer` calls on Mali-G925; test `DM_VK_CLASSIC_RP=1`.
5. **License Compatibility**: MIT.
6. **Implementation Risk**: **Low**.
7. **Acceptance Test**: Clean rendering of menus, text, UI, and 3D match on Xiaomi 15T Pro (`v1.r49p1`) without validation errors or `mmap` exhaustion.

---

## Key Takeaways for MaliPeanutGPT Milestone 4 & Milestone 6

1. **Immediate Milestone 4 leads**:
   - Check `bcrt_flush()` (`vka_draw.c:525`) + `g_bc_sync` (`vka_tex.c:1876`) + `upload_sparse_parts()` (`vka_tex.c:1372+`) + `rt_kind_key` / integer RT views for the **dashed UI grids, missing menu text, and Team Select skin stripes**.
   - Check `vkCmdCopyBuffer` 0-byte region guards and `vka_tex.c` border-color / 32-bit float linear filter fallbacks (`nx2android-mtk/docs/MALI.md`), plus Kick Off's subgroup/compute/tbuf/depth paths.
2. **Immediate Milestone 6 performance wins**:
   - Test `DM_VK_CLASSIC_RP=1` on Xiaomi 15T Pro (`r49p1`) to stop `vkCmdBeginRendering` Scudo `mmap`/`munmap` churn (`BOTWRecompAndroid/rpcompat.c`).
   - Consider lossless `bc1_astc.c` transcoding (`BOTWRecompAndroid`) to cut BC1 memory/bandwidth by 4x on Mali.
