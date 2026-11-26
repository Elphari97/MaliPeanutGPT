# MaliPeanutGPT — Upstream Diff & Function Classification Audit

Updated: `2026-11-26` (Phase 03 read-only audit against verified upstream base `719d4f7`).

## 1. Diff Scope & Verification Summary

- **Verified Upstream Base**: `719d4f7` (`origin/main`, Peanuts Native 0.1.7, commit *"Fix block-linear mip writeback alignment (#170)"*).
- **Gemini Fork Head**: `aad5e71` (`exp-gpt`, commit *"android: configure APK package dev.nxnative.peanutmali.gpt with Peanut Mali GPT branding and Mali icon"*).
- **Current Working Tree (`mali-port-dev`)**: `3d42b0e` + uncommitted Phase 02 build docs (`BUILD_GUIDE.md`), `.gitignore`, and `scripts/mali_build.ps1`.
- **Runtime Source Equality**: `git diff aad5e71..HEAD` touches zero runtime C/C++/Java/Gradle/CMake source files; runtime behavior on `mali-port-dev` matches `aad5e71` identically.
- **Diff Size (`719d4f7..aad5e71`)**: `20 files changed, 1377 insertions(+), 97 deletions(-)`.
  - Supporting third-party decoder headers/sources already present in `719d4f7`: [bc_decoder.h](../../dm/peanuts/third_party/bc_decoder/bc_decoder.h) and [bc_decoder.cpp](../../dm/peanuts/third_party/bc_decoder/bc_decoder.cpp) (`MPL-2.0`, Skyline/SwiftShader BC1–BC7 CPU decoder), compiled into `libnxhost.so` via the `aad5e71` CMake edit.

---

## 2. Classification Legend

Each modified function or build/config block is classified under one category:

- **A — Complete and verified implementation**: Logic is complete, edge-case safe, and verified against device/test runs.
- **B — Functional but unverified implementation**: Sound implementation for its narrow path, but lacks automated verification or real-device sign-off on `aad5e71`.
- **C — Incomplete implementation**: Solves part of the problem while missing required cases, callers, paths, or error guards.
- **D — Capability or readiness bypass**: Suppresses readiness/error signals, disables checks without implementing underlying requirements, or falsely reports/assumes support.
- **E — Unsafe workaround**: Masks symptoms with data loss, unguarded concurrency/memory hazards, out-of-bounds/zeroed placeholders, or incorrect Vulkan/NVN semantics.
- **F — Unrelated modification**: Branding, documentation, environment docs, or compiler-warning cleanups unrelated to Mali correctness.

---

## 3. Audit of Modified Files (`719d4f7..aad5e71`)

### 3.1 `dm/gfx/vk_android/vka.h`

| Symbol / Block | Lines | Description of Change | Class |
|---|---|---|---|
| `vka_dev` struct (`mali_staging`) | `vka.h:92` | Adds `int mali_staging;` flag gated by `DM_VK_MALI_STAGING`. | **B** |
| Mali sync API declarations | `vka.h:256-259` | Declares `vka_mali_sync_to_gpu`, `vka_mali_sync_ro`, `vka_mali_sync_from_gpu`, `vka_mali_sync_reset`. | **C** |
| `vka_img` struct (`mali_bc_dec`) | `vka.h:287` | Adds `uint8_t mali_bc_dec;` flag tracking CPU-decoded BCn textures. | **B** |
| `vka_tex_redo_img` declaration | `vka.h` (tex decls) | Declares dead helper `vka_tex_redo_img(vka_img *)` whose call sites were reverted in `b4322e6`. | **C** |

Source: [vka.h](../../dm/gfx/vk_android/vka.h)

---

### 3.2 `dm/gfx/vk_android/vka_dev.c`

| Function | Lines | Description of Change | Class | Evidence / Notes |
|---|---|---|---|---|
| `vka_init` (`DM_VK_MALI_STAGING` parse) | `vka_dev.c:316-318` | Reads `getenv("DM_VK_MALI_STAGING")`, sets `V.mali_staging = atoi > 0 || strcmp("true") == 0`. | **B** | Clean env parsing; read once at init (restart-only). Note: not registered in `vka_ctl.c` restart-only table check (unverified if present). |
| `vka_init` (no placed/alias log downgrade) | `vka_dev.c:426-429` | Replaces `VRED("no placed maps...")` with `VLOG("...running with shadow/staging buffers")` when `V.mali_staging` is set. | **B** | Valid when `mali_staging` actually supplies shadow buffers; however no Mali-G925 capability/readiness validation runs here (`vka_readiness.c` untouched). |

Source: [vka_dev.c](../../dm/gfx/vk_android/vka_dev.c)

---

### 3.3 `dm/gfx/vk_android/vka_mem.c`

| Function | Lines | Description of Change | Class | Evidence / Notes |
|---|---|---|---|---|
| `seg_t` struct (`mali_mapped`) | `vka_mem.c:49-50` | Adds `void *mali_mapped;` persistent CPU pointer for shadow buffers. | **B** | Used to distinguish shadow segments from `V.placed` and `V.fd_alias`. |
| `place` (Mali branch) | `vka_mem.c:506-536` | Allocates `VkBuffer` + first `HOST_VISIBLE \| HOST_COHERENT` `VkDeviceMemory`, maps persistently, copies `[lo, hi)` once via `memcpy`, inserts into `g_sg`. | **C** | Misses `HOST_CACHED` preference (`V.guest_type` ignored); runs before `V.placed`/`V.fd_alias` if `DM_VK_MALI_STAGING=1`; does not interact safely with `join()` or `compact()` if pools are placed by parts. |
| `seg_free` | `vka_mem.c:659-665` | Calls `vkUnmapMemory` when `waited && s->mali_mapped` before destroying buffer/freeing memory. | **B** | Skipped cleanly if not waited (`waited == 0` on hang). |
| `mali_seg_destroy` & `unplace` (Mali branch) | `vka_mem.c:728-754` | Increments `vka_seg_gen`, defers `vkUnmapMemory`/`vkDestroyBuffer`/`vkFreeMemory` via `vka_after(vka_fence_last() + 1, mali_seg_destroy, copy)`. | **E** | Schedules destruction at `vka_fence_last() + 1`, a future fence that may never execute if `unplace` happens after the last submission or during pool teardown while idle (memory leak until a later submission). |
| `can_place` | `vka_mem.c:1086` | Allows placement when `V.placed \|\| V.fd_alias \|\| V.mali_staging`. | **B** | Required gate for Mali shadow mode. |
| `vka_mali_sync_reset` | `vka_mem.c:1103-1105` | Atomically increments `g_mali_sync_epoch`. | **B** | Called on submission begin and `vka_rp_ub_defer`. |
| `vka_mali_sync_to_gpu` | `vka_mem.c:1107-1120` | Uncached `memcpy` from `[addr, addr+size)` into `s.mali_mapped`, clamping `size` to `16 MiB` and `g_sg[i].hi - addr`. | **C** | Uses `sg_find(addr)` instead of `vka_gpu_addr_run()` -> **fails silently on NVN virtual pool addresses**; silent 16 MiB truncation. |
| `vka_mali_sync_ro` | `vka_mem.c:1122-1150` | Epoch-cached `memcpy` from `[addr, addr+size)` into `s.mali_mapped`, 16 MiB clamp. | **C** | Three defects: (1) uses `sg_find(addr)` -> **misses virtual pool buffers**; (2) 4-way probe `k = 0..3` reads slots `h..h+3` but always overwrites `g_mali_sync_cache[h]` (collapsing to 1-way direct-mapped); (3) unsynchronized concurrent read/write if called outside single replay thread, and ignores `g_hole` truncation. |
| `vka_mali_sync_from_gpu` | `vka_mem.c:1151-1164` | Copies from `s.mali_mapped` back to guest RAM `[addr, addr+size)`. | **C** | **Zero callers in the entire repository.** GPU compute writes, `vkCmdCopyBuffer` / `vkCmdFillBuffer` / `vkCmdCopyImageToBuffer` into shadow buffers are never visible to CPU reads (`vka_cpu_read`, `cpu_read`, `rd_cb`, `mdi_cpu`, `read_indices`, etc.). |
| *(Missing)* `join` / `contiguous_segs_due` / `compact` | `vka_mem.c:1381, 1518, 1680` | Unmodified functions ignore `mali_mapped`. | **C** | Major omission: large pools (`>= 1 GiB`) placed by 16 MiB parts trigger `join()`, which calls `VK_MEMORY_MAP_PLACED_BIT_EXT` (`vkMapMemory2KHR`) on Mali; `compact()` omits `mali_mapped` guard and calls `die()` if map compaction triggers. |

Source: [vka_mem.c](../../dm/gfx/vk_android/vka_mem.c)

---

### 3.4 `dm/gfx/vk_android/vka_draw.c`

| Function | Lines | Description of Change | Class | Evidence / Notes |
|---|---|---|---|---|
| `draws_on` | `vka_draw.c:59-64` | Enables draws by default when `V.mali_staging` is set (unless `DM_VK_DRAW=0`). | **B** | Without `DM_VK_MALI_STAGING=1` or `DM_VK_DRAW=1`, upstream skips all draws/dispatches while continuing to signal events/fences. |
| `vka_draw_sub_begin` & `vka_rp_ub_defer` | `vka_draw.c:166, 298` | Calls `vka_mali_sync_reset()` per submission and on inline UB update deferral. | **B** | Keeps `vka_mali_sync_ro` cache coherent across deferred UB writes in a pass (though misses deferred UB writes when address lies in virtual pool). |
| `bcrt_attach` | `vka_draw.c:495-524` | Computes native `bw/bh/bpb` via `nvn_fmt_bpb` for `im->mali_bc_dec` and skips `vkCmdCopyImage` from `im->img` to `sh->img`. | **E** | Because `im->img` is `RGBA8`/`RGBA16F` and `sh->img` holds packed BC blocks as uncompressed pixels, skipping the initial copy leaves `sh->img` zero/uninitialized when a pass uses `LOAD_OP_LOAD` or partial scissor over an existing BC texture. |
| `bcrt_flush` | `vka_draw.c:525-552` | When `im->mali_bc_dec && im->mem`, copies compressed blocks from `sh->img` into shadow buffer `b` via `vkCmdCopyImageToBuffer`, then calls `vka_img_written(R.bc[k].im)`. | **C** | **Critical rendering break**: `vkCmdCopyImageToBuffer` writes compressed blocks only to shadow `VkBuffer b`. It neither calls `vka_mali_sync_from_gpu` to update guest RAM nor decodes the updated blocks back into `im->img`! Marking `vka_img_written` sets `gpu_owned = 1`, freezing `im->img` with stale/empty contents whenever the texture is later sampled (`vka_tex_redo_img` call was reverted in `b4322e6`). |
| `rp_begin` | `vka_draw.c:627, 644` | Forces `im->mali_bc_dec` targets with `has_cview` into `bcrt_attach`; otherwise overrides `R.cf[i]` / `R.ckind[i]` with `im->f.vk`/`im->f.kind`. | **E** | If a `mali_bc_dec` image has `has_cview[i] && !set_format`, `!(im->usage & COLOR_ATTACHMENT_BIT)` already fails at line 627 (`bcrt_attach` returns `VK_NULL_HANDLE` -> `[RED]` "not drawn into"), so line 644 is mostly unreachable for `mali_bc_dec`. Wait: when `set_format` is true, it routes into broken `bcrt_flush`. |
| `ubo_desc` | `vka_draw.c:1035` | Calls `vka_mali_sync_to_gpu(addr, size)` up to `run`. | **C** | Uses `vka_addr_run` (not `vka_gpu_addr_run`) -> UBO in a virtual pool fails to bind (`0`); syncs even if identical across draws. |
| `ssbo_desc` | `vka_draw.c:1303-1313` | Resolves `run = vka_gpu_addr_run(...)`, skips `vka_mali_sync_ro` if `vka_tex_gw_since(addr, sync_sz, 0)`, clamps `desc_range` to `sync_sz` (`<= 16 MiB`) on `V.mali_staging`. | **C** | **Two bugs**: (1) `vka_mali_sync_ro(addr, ...)` passes **virtual `addr`**, so virtual-pool SSBOs hit `sg_find` miss and **stay zero/un-synced**; (2) clamping `desc_range` to 16 MiB silently truncates >16 MiB SSBOs (out-of-bounds reads in shader return 0). |
| `vin_bind` | `vka_draw.c:2122-2128` | Calls `vka_gpu_addr_run(...)` then `vka_mali_sync_ro(addr, sync_sz)` with 16 MiB clamp; binds `g_zero.buf` if `run == 0`. | **E** | **Two bugs**: (1) passes **virtual `addr`** to `vka_mali_sync_ro`, so virtual-pool vertex buffers bind `cb/co` pointing to **unsynchronized shadow RAM**; (2) when `run == 0` (unplaced), silently binds `g_zero.buf` (draw executes with all-zero vertices). Also, if `size > 16 MiB`, bytes beyond 16 MiB are un-synced. |
| `inst_ib` | `vka_draw.c:2320-2324` | Calls `vka_gpu_addr(di->ibuf, ...)` and `vka_mali_sync_ro(di->ibuf, idx_sync)`. | **C** | Passes **virtual `di->ibuf`** to `vka_mali_sync_ro`; silently drops indices >16 MiB from sync. |
| `draw_body` (indirect + `icand` + `else` IB sync) | `vka_draw.c:3179, 3201-3220` | Calls `vka_mali_sync_to_gpu(ind, 16\|20)` for single indirect draws, and `vka_mali_sync_ro(di->ibuf, idx_sync)` (16 MiB cap) for `icand` and `else` paths. | **C** | (1) `vka_mali_sync_ro(di->ibuf, ...)` fails for virtual-pool index buffers; (2) `mdi_ranges` (`vkCmdDrawIndirectCount` / `vkCmdDrawIndexedIndirectCount` lines 3178, 3218) has **NO `vka_mali_sync_to_gpu` on `ind` or `mdi` count buffer** -> MDI indirect draws read stale/zero indirect args and counts!; (3) indirect draws do not use `vka_gpu_addr_run` and do not handle GPU-written indirect buffers safely if `GW` wrote them. |
| `vka_dispatch` | `vka_draw.c:3618` | Calls `vka_mali_sync_to_gpu(dp->ind, 12)` before `vka_addr(dp->ind, 12, ...)`. | **B** | Syncs direct guest RAM indirect dispatch args, though vulnerable if GPU previously wrote `dp->ind` via compute/copy (no `vka_tex_gw_since` guard!). |

Source: [vka_draw.c](../../dm/gfx/vk_android/vka_draw.c)

---

### 3.5 `dm/gfx/vk_android/vka_tex.c`

| Function | Lines | Description of Change | Class | Evidence / Notes |
|---|---|---|---|---|
| `fmt_of_slow` | `vka_tex.c:133-155` | Maps `vka_bc_is_bcn(nf)` to `R16G16B16A16_SFLOAT` (`BC6H`) or `R8G8B8A8_UNORM`/`SRGB` (`BC1..5,7`, `bpb=4, bw=1, bh=1`). Downgrades hardware BC error `[RED]` to `VLOG` if still unmapped. | **B** | Clean software decompression format substitution; leaves uncompressed/ASTC paths intact (`D24` remap at line 130-131 already upstream). Format error downgrade at line 150-151 only fires for unmapped BC formats not in `vka_bc_is_bcn`. |
| `img_create_` (`mali_bc_dec`, `rt_storage`, `cand_4b`, `EXTENDED_USAGE`, `ZSHARE`) | `vka_tex.c:554-656` | Sets `mali_bc_dec=1`; strips `COLOR_ATTACHMENT_BIT` & `ZSHARE`; enables `rt_storage` for `>=960x540` non-compressed color targets; expands 4B RT `cand_4b` (`R8G8B8A8`, `B10G11R11`, `A2B10G10R10`, `R32F`, `B8G8R8A8`) via device checks; sets `EXTENDED_USAGE_BIT` when `MUTABLE_FORMAT_BIT` + `STORAGE_BIT`. | **B** | **Note**: `rt_storage`, `cand_4b`, and `EXTENDED_USAGE_BIT` are **unconditional** (not gated by `V.mali_staging`) — though hardware-checked via `feats()` and `vkGetPhysicalDeviceImageFormatProperties()`, they also change image creation/format lists on Adreno/Turnip. |
| `storage_mode` | `vka_tex.c:786` | Sets `comp = compressed(f) \|\| (V.mali_staging && vka_bc_is_bcn(d->format))`. | **B** | Ensures CPU-decoded BCn textures qualify for `ST_TRACK`. |
| `upload_rows_tracked` | `vka_tex.c:1183, 1187-1202` | Early-outs if `im->mali_bc_dec`; sets 32/128-byte default linear pitch; calls `vka_mali_sync_to_gpu` on dirty range. | **B** | Guard prevents raw memcpy into RGBA8-backed BCn image; linear pitch default (`128` for `LINEAR_RENDER_TARGET`, `32` otherwise) affects non-Mali too when `stride==0`. |
| `upload_bands_tracked` | `vka_tex.c:1217, 1227-1231` | Early-outs if `im->mali_bc_dec`; calls `vka_mali_sync_to_gpu` on dirty range. | **B** | Keeps Mali shadow buffer updated if another binding reads it; safe fallback to full `upload_`. |
| `upload_sparse_parts` | `vka_tex.c:1371-1479` | Uses native BC block dims via `nvn_fmt_bpb`, deswizzles blocks, decodes via `vka_bc_decode`, uploads RGBA8/16F rows (1 MiB batch cap). | **C** | Notice `upload_sparse_parts` reads sparse physical pool pages directly via `nvn_sparse_copy()` (`nvn_sparse_*`), which reads CPU memory — does not sync GPU-written sparse buffers, and skips 3D BCn zero-row fast clear (`st == 1 && !is3d` falls through to `memset` + scratch). |
| `bc_alias_match` & `vka_tex_prepare` (`g_bc_sync`) | `vka_tex.c:1873-1884, 4037` | `bc_alias_match` computes `bw/bh` via `nvn_fmt_bpb` for `mali_bc_dec`; `vka_tex_prepare` skips `dst->mali_bc_dec`. | **C** | **Rendering break**: because `vka_tex_prepare` skips `dst->mali_bc_dec`, GPU-written uncompressed BC aliases (`src`, e.g., BC encoder compute/render output sharing `im->mem`) are never transferred or decoded into `dst->img`! |
| `first_mode` | `vka_tex.c:1900-1901` | Forces `ST_ZERO -> ST_TRACK` for `mali_bc_dec` if `t->mem && mem_any_mapped(...)`. | **B** | Avoids losing initial BC data on CPU-decoded textures. |
| `vka_tex_get` (`g_bc_sync` queue trigger) | `vka_tex.c:2283` | Queues `bc_sync_queue_locked(o)` for `im->mali_bc_dec` as well as hardware BC. | **C** | Queues `src` for `g_bc_sync`, which then skips `dst->mali_bc_dec` at `vka_tex_prepare:4037`. |
| `upload` | `vka_tex.c:2493` | Calls `vka_mali_sync_to_gpu((uintptr_t)t->mem, t->L.size)`. | **B** | Redundant for CPU-read `t->mem`, useful only to keep shadow buffer coherent if `t->mem` is later read on GPU. |
| `upload_` | `vka_tex.c:2502, 2516-2547, 2550-2552` | Disables `upload_mt` for `mali_bc_dec`; adds linear/deswizzle + `vka_bc_decode` loop into scratch + `vkCmdCopyBufferToImage`; adds 32/128-byte default linear pitch. | **B** | Note: `linear` branch reads only `y < bc_by` rows of `lvl 0` and assumes packed tight strides when `im->d.stride` and `d->stride` are 0 (`default_st` aligned 32/128). Works for standard BC1..BC7. |
| `tiled_wb_kind` | `vka_tex.c:2658` | Disables block-linear compute writeback when `im->mali_bc_dec`. | **B** | Valid: `im->img` has RGBA8 pixels, not BC blocks. |
| `vka_tex_redo_img` | `vka_tex.c:2867-2874` | Sets `gpu_owned=0; cpu_dirty=0; redo_add_locked(im);`. | **C** | Defined and exported, **0 callers** after `b4322e6`. |
| `mtl_tex_write_region` | `vka_tex.c:3022` | Forces `redo_add_locked(im)` when `im->mali_bc_dec`. | **B** | Safe fallback to whole re-upload & decode via `upload_`. |

Source: [vka_tex.c](../../dm/gfx/vk_android/vka_tex.c)

---

### 3.6 `dm/gfx/vk_android/vka_bc_dec.h` & `vka_bc_dec.cpp`

| Function | Lines | Description of Change | Class | Evidence / Notes |
|---|---|---|---|---|
| `vka_bc_is_bcn` | `vka_bc_dec.cpp:9-22` | Recognizes NVN formats `0x41..0x50` (BC1–BC7 + BC6H). | **B** | Standard NVN BC format enum coverage. |
| `vka_bc_is_srgb` | `vka_bc_dec.cpp:24-34` | Identifies sRGB variants `0x45..0x48`, `0x4E`. | **B** | Clean mapping. |
| `vka_bc_dst_bpp` | `vka_bc_dec.cpp:36-50` | Returns `8` for BC6H (`0x4F`/`0x50`), `4` otherwise. | **B** | Matches `R16G16B16A16_SFLOAT` vs `R8G8B8A8_*`. |
| `vka_bc_decode` | `vka_bc_dec.cpp:52-174` | Decodes BC1–BC7/BC6H blocks via `bc_decoder.h`; BC4 outputs `(v, 0, 0, 255)`; BC5 outputs `(u, v, 0, 255)`; `src == NULL` fills neutral gray (`0x80` / `0.5f`). | **B** | Wait: allocates a `std::vector<uint8_t>` on heap per BC4/BC5 decode call (`lines 110, 128`). Correct channel semantics matching Vulkan spec. |

Sources: [vka_bc_dec.h](../../dm/gfx/vk_android/vka_bc_dec.h), [vka_bc_dec.cpp](../../dm/gfx/vk_android/vka_bc_dec.cpp)

---

### 3.7 `dm/gfx/vk_android/vka_exec.c` & `vka_t2tpath.h`

| Function | Lines | Description of Change | Class | Evidence / Notes |
|---|---|---|---|---|
| `copy_bt` | `vka_exec.c:1053-1123` | When `im->mali_bc_dec`: `CopyTextureToBuffer` (`!to_tex`) logs `VRED_ONCE` and **skips**; `CopyBufferToTexture` (`to_tex`) syncs `c->src`, reads via `vka_cpu_read` + zero-pad clamped `vka_addr_run`, decodes via `vka_bc_decode`, uploads via `vkCmdCopyBufferToImage`. | **C** | (1) `CopyTextureToBuffer` is silently dropped (`return;`) on `mali_bc_dec` — data written by GPU into BCn aliases never reaches guest RAM; (2) `to_tex` assumes `c->r.xoffset == 0 && c->r.yoffset == 0` alignment isn't problematic, and only uses `vka_addr_run` if `vka_cpu_read` fails; (3) `buf_copy`, `buf_fill`, `buf_update` (`vka_exec.c:803-831`) remain **unmodified**: no `vka_gpu_addr_run` and no `vka_mali_sync_to_gpu`/`from_gpu`! |
| `t2t_path` | `vka_t2tpath.h:16-29` | Adds `T2T_DEPTH_PLANE` when `exact && skind >= 3 && dkind >= 3 && skind != dkind` and `T2T_COLOR_DRAW` when `!blit_dst && dkind < 3`. | **B** | Clean routing; still returns `T2T_NONE` for scaled/format-converting integer (`kind 1, 2`) or multisampled/stencil copies. |
| `t2t_depth_plane_copy` | `vka_exec.c:1259-1345` | Copies depth plane (`VK_IMAGE_ASPECT_DEPTH_BIT`) via `vka_scratch` buffer with image/buffer barriers (`s->aspect` / `d->aspect`, `VK_PIPELINE_STAGE_COMPUTE_SHADER_BIT`), `vka_img_written(d)`, when both images are D32 pair, D24 pair, or equal format. | **C** | **Two issues**: (1) assumes `4 * nz * width * height` tightly packed depth buffer texels (correct for D32/D24, falls back cleanly via return 0 for D16 mismatch); (2) returns early at `vka_exec.c:1496` without clearing `vka_tex_soft_copy` concern if any; more importantly, leaves destination stencil aspect **untouched/stale** when `d` is `D32_SFLOAT_S8_UINT`! |
| `t2t_color_draw` | `vka_exec.c:1389-1419` | Full-viewport triangle draw fallback using `vka_rot_vert`/`vka_rot_frag` when `!BLIT_DST`. | **C** | **Missing `vka_origin_ll()` viewport Y-flip**! Compare with `t2t_depth_draw` (`vka_exec.c:1234-1236`), which applies `if (vka_origin_ll()) { vy += vh; vh = -vh; }`. In OpenGL/lower-left queue mode (`vka_origin_ll()`), `t2t_color_draw` renders the copied color image **upside-down**! |

Sources: [vka_exec.c](../../dm/gfx/vk_android/vka_exec.c), [vka_t2tpath.h](../../dm/gfx/vk_android/vka_t2tpath.h)

---

### 3.8 Other Modified Files (`719d4f7..aad5e71`)

| File / Function | Description | Class |
|---|---|---|
| `vka_fmtlist.h` (`VKFL_MAX`) | Raised `VKFL_MAX` from `4` to `8`. | **B** |
| `vka_present.c:620` (`swap_create`) | Unconditionally calls `rot_ready(pick.format)` instead of `if (rot_rotates(pre) \|\| vka_swap_rb())`. Pre-warms rotation pipeline regardless of transform. | **B** |
| `vka_pso.c` (`prec_hash`) | Parenthesizes `(r->samples > 1 ? 1 : 0)` to fix C operator precedence / compiler warning. | **F** |
| `vka_gprof.c` (`report`) | Removes unused `first` variable to fix compiler warning. | **F** |
| `dm/host/hle_codec_video.c` (`cv_pool_init`, `h_cv_rgba`) | Pre-fills video pool memory and missing decoded frame buffer with opaque black (`0xff000000u`) instead of `0x00000000` (which displays bright green in YUV->RGB / transparent black). | **B** |
| `android/host/CMakeLists.txt` | Enables `CXX`, compiles `bc_decoder.cpp` and `vka_bc_dec.cpp` into `GFX_C`, adds include paths. Note: unconditionally compiled into all Android targets, even without Mali. | **B** |
| `android/app/build.gradle` | Hardcodes `applicationId 'dev.nxnative.peanutmali.gpt'`, `app_name 'Peanut Mali GPT'`, unconditional `peanuts/res`. | **F** |
| `docs/env_switches.tsv` | Documents `DM_VK_MALI_STAGING`. | **F** |
| `.agents/rules/mali.md`, `MALI_PLAN.md`, `PROJECT_CONTEXT.md` | Gemini working notes & context docs (`PROJECT_CONTEXT.md` contains unverified claims of clean 3D rendering). | **F** |

---

## 4. Status of Unchanged Audit-Target Files (Identical to `719d4f7`)

| File | Audit Status | Relevant Implications for Mali-G925 |
|---|---|---|
| [vka_readiness.c](../../dm/gfx/vk_android/vka_readiness.c) | **Unchanged from `719d4f7`** | Still probes only `placedUsable` and `fdAlias`; **zero** probes for `VK_EXT_external_memory_host`, `AHardwareBuffer`, `DM_VK_MALI_STAGING` readiness, or Mali BCn fallback status. |
| [vka_bind.c](../../dm/gfx/vk_android/vka_bind.c) | **Unchanged from `719d4f7`** | Descriptor walk (`vka_walk`) reads CBUF/SSBO/UBO/TEX handles via `rd_cb` (`vka_addr` + `plat_mem_read`) directly from guest RAM; safe against host faults, sees CPU writes immediately, but **cannot see GPU-written UBO/SSBO handles stored only in Mali shadow buffers** unless synced back. |
| [vka_shader.c](../../dm/gfx/vk_android/vka_shader.c) | **Unchanged from `719d4f7`** | `sg_plan()` (`line 41`) requires `subgroupSize` to match `32` or `64` (for 64-lane libraries). On **Mali-G925 (`subgroupSize == 16`)**, `SG_OK(16)` is **false**, forcing every subgroup-using shader stage onto `single_lane` one-invocation SPIR-V rewriting. |
| [vka_selftest.c](../../dm/gfx/vk_android/vka_selftest.c) | **Unchanged from `719d4f7`** | Runs with `vka_draw_force(1)` and `vka_mem_mapped()`, testing linear texture, UBO, SSBO, `COPY_T2B`, and events. **Does not test `DM_VK_MALI_STAGING=1` shadow sync, sparse pools, BCn decode, or `bcrt`.** |
| [nvn_dirty.c](../../dm/gfx/nvn/nvn_dirty.c) | **Unchanged from `719d4f7`** | Protects guest RAM pages via `mprotect(PROT_READ)` and records dirty clocks on `SIGSEGV`. Works alongside `mali_staging` because `place()` no longer remaps guest pages (`mali_mapped`), though virtual-pool pages / GPU writes are never tracked by `nvn_dirty`. |
