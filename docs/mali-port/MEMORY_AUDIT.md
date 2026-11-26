# MaliPeanutGPT — Memory Architecture & Synchronization Audit

Updated: `2026-11-26` (Phase 03 read-only audit against `719d4f7` and `aad5e71` / `mali-port-dev`).

## 1. Summary Verdict

MaliPeanutGPT's current memory subsystem (`DM_VK_MALI_STAGING=1`) implements a **partial, asymmetric Copy Mode** (`guest RAM -> VkBuffer shadow copy`), leaving three critical gaps that break complex engines such as Frostbite (`0100C49025D3E000`) and risking crashes/hangs under memory pressure:

1. **No Virtual/Sparse Pool Address Resolution Before Shadow Sync**: `vka_mali_sync_ro()` and `vka_mali_sync_to_gpu()` index `sg_find((uintptr_t)addr)` directly without resolving NVN virtual pool mappings (`nvn_sparse_run()`), even though vertex, index, and storage bindings were changed to use `vka_gpu_addr_run()`.
2. **Zero GPU-to-CPU Synchronization**: `vka_mali_sync_from_gpu()` has **zero callers**, and `CopyTextureToBuffer` on `mali_bc_dec` textures is **skipped** (`vka_exec.c:1062-1064`). GPU writes to shadow buffers (compute SSBOs, `vkCmdCopyBuffer`, `vkCmdFillBuffer`, `vkCmdUpdateBuffer`, `bcrt_flush`, counter/query results written into buffers) are never reflected back into guest RAM.
3. **Unprotected `join()` / `compact()` / Partial-Pool Paths on `mali_mapped` Segments**: `vka_mem.c:join()`, `contiguous_segs_due()`, and `compact()` only check `!fd_alias` and ignore `mali_mapped`, still attempting `VK_EXT_map_memory_placed` (`vkMapMemory2KHR`) on Mali when pools >= 1 GiB are placed by parts or when `vm.max_map_count` triggers compaction.

---

## 2. Mechanism-by-Mechanism Audit

### 2.1 Vulkan Device Init, Capabilities & Readiness (`vka_dev.c`, `vka_readiness.c`)

- **Placed memory (`VK_EXT_map_memory_placed`)**: Probed in `vka_readiness.c:49-111` (`placed_memory_probe`) and `vka_dev.c` (`vka_placed_probe`). Never faked (`V.placed` remains `0` on drivers lacking it).
- **Exported FD alias (`VK_KHR_external_memory_fd` + `mmap`)**: Probed in `vka_fd_alias.h:1-77` (`vka_fd_probe`). Requires `EXTERNAL_MEMORY_FEATURE_EXPORTABLE_BIT` and bidirectional `mmap` coherency. Not faked (`V.fd_alias = 0` on Mali if unsupported).
- **`AHardwareBuffer` (`VK_ANDROID_external_memory_android_hardware_buffer`) & `VK_EXT_external_memory_host`**: A repo-wide search over `dm/gfx/vk_android/*` and `dm/host/*` found **0 references** to `AHardwareBuffer`, `hardware_buffer`, or `VK_EXT_external_memory_host`. Zero-copy host-pointer import or AHB wrapping is not implemented or probed yet.
- **Readiness suppression (`vka_readiness.c` vs `vka_dev.c`)**:
  - `vka_readiness.c` is untouched since `719d4f7`: it still reports `memory.placedUsable=0` and `memory.fdAlias=0` and does **not** report Mali staging support, host memory import capability, BC decode mode, or subgroup=16 fallback status.
  - `vka_dev.c:426-429` downgrades `[RED] no placed maps or exported guest memory alias...` to `VLOG` when `V.mali_staging` is enabled (`DM_VK_MALI_STAGING=1`), assuming Copy Mode handles everything `placed`/`fd_alias` did.

---

### 2.2 Pool Allocation, Memory Types & Segment Lifecycle (`vka_mem.c`)

- **Memory Type Selection in `place()` (`vka_mem.c:510-516`)**:
  - Original Adreno code (`vka_dev.c:394-397`) selects `V.guest_type` in priority order: `DEVICE_LOCAL | HOST_VISIBLE | HOST_CACHED` -> `HOST_VISIBLE | HOST_CACHED` -> `HOST_VISIBLE | HOST_COHERENT`.
  - Gemini's `place()` ignores `V.guest_type` and picks the **first** memory type with `HOST_VISIBLE | HOST_COHERENT` (`vka_mem.c:511-516`), ignoring `HOST_CACHED` (causing uncached reads if GPU->CPU reads ever run) and `DEVICE_LOCAL`.
  - Furthermore, `if (V.mali_staging)` precedes `V.fd_alias` and `V.placed` in `place()`, so enabling `DM_VK_MALI_STAGING=1` overrides even devices that have working `placed` or `fd_alias`.
- **Whole-Pool Initial Copy (`vka_mem.c:525`)**:
  - `place()` runs `memcpy(p, (const void *)lo, n)` across the entire placed range without consulting `prot_runs` / `prot_known` (unlike the main path at lines `561-567`). Although `lo` is normally readable anonymous guest RAM, any guard page or `PROT_NONE` hole inside `[lo, hi)` (e.g., freed sub-ranges tracked via `vka_holes.h`) would trigger an immediate `SIGSEGV` inside `place()`!
- **Deferred Destruction (`vka_mem.c:728-754`, `unplace()` & `mali_seg_destroy()`)**:
  - On `unplace()` when `s.mali_mapped != NULL`:
    - Increments `vka_seg_gen` and schedules `vka_after(vka_fence_last() + 1, mali_seg_destroy, copy)`.
    - **Bug (`vka_fence_last() + 1`)**: Look at `vka_dev.c:658-663`: `vka_after(fence, ...)` runs when `g_done >= fence`. Using `vka_fence_last() + 1` means if `unplace()` runs after the final submission (or during a pause/unload where no future submission claims `vka_fence_last() + 1`), the callback **never runs** and the Vulkan buffer + `VkDeviceMemory` leak until a new submission happens. Compare with the main `unplace()` path (`line 755`), which waits on `vka_fence_last()`, or `vka_tex.c`, which schedules cleanup at `vka_fence_last()`.
- **Broken `join()` / `contiguous_segs_due()` / `compact()` Paths (`vka_mem.c:1381-1735`)**:
  - Under `DM_VK_PLACE_PART_MB` (default `1024` MiB, or lower under `vka_lowram.h`), pools >= 1 GiB are placed in 16 MiB parts. When a buffer or texture spans two parts, `mtl_pool_need` queues a join (`vka_mem_join_due()` -> `join()`).
  - `contiguous_segs_due()` (`line 1518`), `vka_mem_join_due()` (`line 1569, 1596`), and `compact()` (`line 1684`) check `fd_alias` but **never check `mali_mapped`**.
  - On Mali (`V.placed == 0`), `join()` calls `vkMapMemory2KHR` with `VK_MEMORY_MAP_PLACED_BIT_EXT` -> guaranteed failure (`VRED ... which are not joined: lookups over the whole range fail`). Even worse, `compact()` (`line 1708-1719`) unmaps memory and calls `die()` if placed map fails!
- **File-Backed Pools Interaction (`dm_gfx_pool_fileback`, `vka_mem.c:1930-2033`)**:
  - Because `mali_staging` never remaps `[lo, hi)` away from anonymous RAM (it keeps `mali_mapped` separate), placing a file-backed shader pool calls `fb_placed(lo, hi)` (`line 599` is skipped by early `return 1;` at `line 535`!). Notice: `fb_placed` is **never called** on the `mali_staging` return path at `line 535`, so shader pools remain file-backed in guest RAM while shadow copies sit in Vulkan `HOST_VISIBLE` memory (relatively benign, though inconsistent with `g_fbs.cut` tracking).

---

### 2.3 GPU Address Translation (`vka_mem.c:947-1048`) vs Mali Sync (`vka_mem.c:1103-1164`)

This is the single highest-impact memory bug in `aad5e71`:

1. **`vka_gpu_addr_run()` resolves virtual pools, but `vka_mali_sync_*()` does NOT**:
   - In `vka_draw.c`:
     - `ssbo_desc()` (`vka_draw.c:1303, 1309-1310`): resolves `run = vka_gpu_addr_run(addr, ...)`, then calls `vka_mali_sync_ro(addr, sync_sz)`.
     - `vin_bind()` (`vka_draw.c:2122, 2126`): resolves `run = vka_gpu_addr_run(addr, ...)`, then calls `vka_mali_sync_ro(addr, sync_sz)`.
     - `inst_ib()` (`vka_draw.c:2320, 2323`): calls `vka_gpu_addr(di->ibuf, ...)`, then `vka_mali_sync_ro(di->ibuf, idx_sync)`.
     - `draw_body()` (`vka_draw.c:3208, 3214`): resolves `run = vka_gpu_addr_run(di->ibuf, ...)`, then calls `vka_mali_sync_ro(di->ibuf, idx_sync)`.
   - Inside `vka_mali_sync_ro(uint64_t addr, uint64_t size)` (`vka_mem.c:1139-1148`):
     - Calls `int i = sg_find((uintptr_t)addr);` directly!
     - When `addr` is an **NVN virtual pool address**, `g_sg` contains only **physical** pool segments `[physical, physical + len)`. Thus `sg_find(virtual_addr)` misses (`i < 0` or `addr >= g_sg[i].hi`), returning immediately as a silent no-op!
     - **Result**: The `VkBuffer cb` returned by `vka_gpu_addr_run` points to the physical segment's **shadow buffer**, whose contents were only copied once at `place()` time (or remain zeros if CPU wrote after `mtl_pool_need`). Every subsequent CPU vertex/index/SSBO write into virtual-pool memory is **never synced** to the shadow buffer!

2. **Paths Using `vka_addr` / `vka_addr_run` Instead of `vka_gpu_addr` (No Virtual Pool Support & Missing Sync)**:
   - `ubo_desc()` (`vka_draw.c:1035-1036`): calls `vka_mali_sync_to_gpu` then `vka_addr_run` (no virtual pool support).
   - `mdi_ranges()` (`vka_draw.c:2637-2639`) & `mdi_cpu()` (`vka_draw.c:2641-2648`): `vkCmdDrawIndirectCount` / `vkCmdDrawIndexedIndirectCount` paths call `vka_addr(ind, ...)` and `vka_addr(cnt, 4, ...)` with **NO `vka_mali_sync_to_gpu` at all**! If `V.draw_count` is true on Mali-G925 (`DM_VK_MDI_GPU=1`), indirect-count multi-draws execute directly from stale/zero shadow buffers!
   - `vka_mem_chunks()` (`vka_mem.c:1038-1048`): exposes `g_sg[i].bda` (shadow buffer BDA!) keyed by physical guest address `[g_sg[i].lo, g_sg[i].hi)` for raw global memory shaders (`gmem_map` in `vka_draw.c:1363`). **Critical coherence gap**: any buffer accessed via raw BDA (`vka_mem_chunks` / `GMEM_MAP`) without explicit descriptor binding is **never** passed through `vka_mali_sync_to_gpu`/`vka_mali_sync_ro`, and shader stores into BDA (`gmem_map`) are **never** synced back via `vka_mali_sync_from_gpu`!

3. **`vka_mali_sync_ro()` Cache & Clamp Bugs (`vka_mem.c:1122-1150`)**:
   - **Broken 4-way associative cache**: Lines `1129-1136` probe 4 slots `(h + k) & 127` for `k = 0..3`, but lines `1145-1147` always write only `g_mali_sync_cache[h]`. Slots `h+1..h+3` are never populated (effectively 1-way direct-mapped cache with 3x wasted comparisons per miss).
   - **Hard 16 MiB clamp**: Both `vka_mali_sync_to_gpu` and `vka_mali_sync_ro` truncate `size > 16 MiB` to `16 MiB` silently (`lines 1109, 1124`). In `ssbo_desc()`, `desc_range` is ALSO clamped to `16 MiB` (`vka_draw.c:1311-1312`). Any SSBO or vertex buffer larger than 16 MiB has its upper bytes truncated to 0 (`SSBO`) or unsynchronized (`VBO`).
   - **No multi-segment spanning or hole awareness**: `sg_find` assumes `[addr, addr + size)` lies in at most one `g_sg[i]`, clamping at `g_sg[i].hi` without advancing to `g_sg[i+1]` (whereas `vka_mali_sync_*` callers assume full `[addr, addr+size)` or at least `run` is synced). Also never checks `g_hole` before dereferencing `(const void *)(uintptr_t)addr` -> reading a released hole inside `[g_sg[i].lo, g_sg[i].hi)` can `SIGSEGV` if guest pages were unmapped via `vka_mem_release`!

---

### 2.4 CPU-to-GPU Uploads & GPU-to-CPU Readbacks (`vka_tex.c`, `vka_exec.c`, `vka_draw.c`)

- **Texture Uploads (`vka_tex.c`)**:
  - `upload()` (`vka_tex.c:2493`), `upload_rows_tracked()` (`line 1200`), and `upload_bands_tracked()` (`line 1230`) read **guest RAM `t->mem`** directly to deswizzle/decode into `vka_scratch` staging memory -> `VkImage`. Calling `vka_mali_sync_to_gpu` before reading `t->mem` copies `guest -> shadow` even though `upload*` reads `guest` (harmless, keeps shadow coherent with CPU writes, costs redundant `memcpy`).
  - `upload_()` (`vka_tex.c:2502, 2516-2547`) and `upload_sparse_parts()` (`vka_tex.c:1371-1479`) perform CPU BC1–BC7 decode via `vka_bc_decode` when `im->mali_bc_dec` is set.
- **Buffer-to-Buffer / Fill / Inline Update (`vka_exec.c:803-831`)**:
  - `buf_copy` (`OP_COPY_B2B`), `buf_fill` (`OP_CLEAR_BUF`), and `buf_update` (`OP_UPDATE_UB`) operate on Vulkan shadow `VkBuffer`s via `vka_addr_run` + `vka_tex_gw_*`:
    - When `OP_COPY_B2B` or `OP_UPDATE_UB` writes to a buffer on the GPU, **guest RAM does NOT receive those bytes** (unlike Adreno `placed` / `fd_alias` where `VkBuffer` and guest RAM share physical pages!).
    - Therefore, `rd_cb` (`vka_draw.c:960-964`, used by `vka_walk` to read SSBO addresses / bindless texture handles from uniform buffers) reads from `vka_tex_gw_read` ONLY for **inline updates / fills / copies whose bytes the host knows** (`GW_COPY`/`GW_FILL`/`GW_UPDATE` in `gw_t`), and ONLY until `vka_tex_prepare` prunes completed writes (`g_gw[i].fence <= done`, `vka_tex.c:4147`)! Once a `GW_COPY`, `GW_UPDATE`, `GW_OPAQUE` (shader SSBO store), or `OP_COPY_T2B` submission finishes (`fence <= done`), `vka_tex_prepare` **frees the `gw_t` entry assuming guest RAM now holds the GPU's bytes** — which is **FALSE** in Copy Mode because `vka_mali_sync_from_gpu` was never called!
    - Likewise, `cpu_read()` (`vka_draw.c:949-953`) — used by `mdi_cpu()` (line 2642), `mdi` count skip (`line 2691`), `expand && ind` (`line 2786`), and `read_indices()` (`line 2159`) — reads stale/old guest RAM whenever those buffers were populated by GPU compute shaders or `vkCmdCopyBuffer`!
- **`CopyTextureToBuffer` (`vka_exec.c:1062-1064`)**:
  - Explicitly skipped (`VRED_ONCE("CopyTextureToBuffer from Mali software-decoded BCn texture not supported; skipped")`) when `im->mali_bc_dec` is set.
  - Even for non-`mali_bc_dec` textures, `copy_bt(..., to_tex=0)` writes into the **shadow `VkBuffer`**, never into guest RAM (`vka_mali_sync_from_gpu` missing).

---

### 2.5 Dummy Addresses, Zero-Filled Resources, & Ignored Failures

| Issue | Exact Location | Behavior & Consequence |
|---|---|---|
| **Zero vertex stream fallback** | `vka_draw.c:2119-2129` (`vin_bind`) | If `vka_gpu_addr_run()` returns `0`, binds `g_zero.buf` (`65536` bytes of zeros) and executes the draw with zeroed vertex coordinates/attributes. |
| **Zero/sink descriptor fallback** | `vka_draw.c:1695` (`stage_writes`) | If UBO/SSBO lookup fails (`!ok`) and `!V.null_desc`, binds `g_zero.buf` (UBO) or `g_sink.buf` (SSBO); if `V.null_desc`, binds `VK_NULL_HANDLE` (reads 0, drops writes). |
| **Raw global memory sink** | `vka_mem.c:1018-1035` (`vka_mem_sink`) | Returns a 16 KiB `gmem_sink` device address for unmapped pool addresses (`vka_mem_chunks` only indexes placed `g_sg[i]`). Any address missing from `g_sg` reads/writes the sink silently. |
| **Clamped `CopyBufferToTexture` zero-pad** | `vka_exec.c:1074-1079` (`copy_bt`) | If `vka_cpu_read()` fails near a pool edge for `mali_bc_dec`, falls back to `vka_addr_run()` and **zero-fills** the rest of `bc_src` before BCn decoding. |
| **Unwritten virtual-pool shadow ranges** | `vka_draw.c:1309-1310, 2126, 2323, 3214` | Calling `vka_mali_sync_ro(virtual_addr, ...)` silently no-ops, leaving initial `place()` contents (typically all zeros if allocated before CPU fill) bound to VBO/IBO/SSBO! |
| **Ignored `vka_after` fence mismatch** | `vka_mem.c:747` (`unplace`) | Passes `vka_fence_last() + 1`; if no more submissions occur, shadow allocations leak silently. |

---

## 3. Recommended Memory Steps (for Milestones 2 & 3)

1. **Milestone 2 (Capability Probe First)**:
   - Measure actual Xiaomi 15T Pro Mali-G925 stock Vulkan driver properties in `vka_readiness.c` / runtime log: check `VK_EXT_map_memory_placed`, `VK_KHR_external_memory_fd`, `VK_EXT_external_memory_host` (`minImportedHostPointerAlignment`), `VK_ANDROID_external_memory_android_hardware_buffer`, `VkMemoryPropertyFlags` across all memory heaps (`HOST_CACHED` vs `HOST_COHERENT`), `maxMemoryAllocationCount`, and `drawIndirectCount`.
   - Evaluate whether zero-copy (`VK_EXT_external_memory_host` or `fd_alias`) works coherently on Mali-G925 or whether Copy Mode must remain primary.
2. **Milestone 3 (Copy Mode Correctness Fixes)**:
   - Update `vka_mali_sync_ro()` / `vka_mali_sync_to_gpu()` / `vka_mali_sync_from_gpu()` to:
     - Resolve NVN virtual pool addresses via `nvn_sparse_run()` (walking physical runs chunk by chunk) before looking up `sg_find`.
     - Remove or chunk past the fixed 16 MiB clamp safely across multiple contiguous segments / virtual runs.
     - Fix `vka_mali_sync_ro` cache insertion (`free/LRU` way selection instead of always writing `h`) and validate holes (`vkh_piece`).
     - Select `HOST_VISIBLE | HOST_COHERENT | HOST_CACHED` (matching `V.guest_type`) in `place()` and validate `prot_known`/readable spans before initial copy.
     - Fix `join()`, `contiguous_segs_due()`, and `compact()` to handle or safely bypass `mali_mapped` segments (or support joining shadow segments cleanly via `memcpy` without `vkMapMemory2KHR`).
     - Fix `unplace()` `vka_after(vka_fence_last(), ...)` instead of `vka_fence_last() + 1`.
     - Wire **GPU-to-CPU** synchronization (`vka_mali_sync_from_gpu` / host-read staging) on completion of GPU writes (`gw_t` completion, `CopyTextureToBuffer`, compute SSBO outputs needed by CPU, `buf_copy`/`buf_fill`/`buf_update` destinations) so CPU reads (`vka_walk`, `read_indices`, `mdi_cpu`, `cpu_read`) never see stale pre-GPU guest memory.
