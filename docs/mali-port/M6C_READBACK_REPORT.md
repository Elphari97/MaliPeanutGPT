# M6C — Targeted GPU-to-CPU Readback Report

## 1. Executive Summary & Decision Gate

- **Device**: Xiaomi 15T Pro (Dimensity 9400+, ARM Mali-G925-Immortalis MC12, stock Vulkan 1.3.278 driver `0xc401000`).
- **Baseline Checkpoint**: `7624b63` (`mali-m6b-verified`), `DM_VK_MALI_HOST_CACHED=0`.
- **Decision**: **HOLD / DISABLED BY DEFAULT (`DM_VK_MALI_READBACK_OPT=0`)**. Do **not** tag `mali-m6c-verified`.
  - M6C.1 attribution proved that **89.5%** of `bytes_from_gpu` in FC 27 gameplay comes from `mtl_wait` / `mtl_wait_acq` / `mtl_finish` (`vka_tex_gw_sync_done`) and **95.3%** of `g_gw` bytes are `GW_OPAQUE` (primarily RW SSBOs at `vka_draw.c:1685`).
  - M6C.2 gated skipping GPU-to-CPU readbacks for `NVN_MEMORY_POOL_FLAGS_CPU_NO_ACCESS` pools (unless needed by `GW_TAKES(im)` texture re-uploads or explicit `copy_bt`) behind `DM_VK_MALI_READBACK_OPT=0/1`, and passed **8/8** Mali selftests (`5` M5D + `2` M6B + `1` M6C `m6c readback-opt`).
  - However, M6C.3 Run B (`DM_VK_MALI_READBACK_OPT=1`) failed gameplay visual/load validation: black menu background, missing players in team selection, flickering, stuck match loading, and 2 `GROUP_ERROR_FATAL` warnings.
  - **Root Cause**: `vka_mali_sync_reset()` clears the RO sync cache on every submission/frame (`626` resets by frame 600). When GPU-to-CPU readback was skipped on `CPU_NO_ACCESS` pools and the `g_gw` entry was retired, guest RAM stayed stale (zeros). On the next frame, `vka_mali_sync_ro()` missed the reset sync cache and copied stale guest RAM *back over* `s.mali_mapped`, overwriting the GPU's own SSBO outputs.

## 2. M6C.1 — Readback Attribution Audit

### Counter Semantics Verified
- `g_m5b_diag.bytes_from_gpu` (`vka_mem.c:1304, 1335`) is incremented exclusively inside `mali_sync_dir(addr, size, 0)`, called only by `vka_mali_sync_from_gpu(addr, size)` (`vka_mem.c:1489`), measuring exact bytes copied from `s.mali_mapped` to guest RAM.
- `g_m5b_diag.gw_range_syncs` counts calls to `vka_mali_sync_from_gpu()`.

### Measured Call-Site & Kind Breakdown (FC 27 Active Gameplay, Run A `runA_baseline.log`, Frame 5447)
- `bytes_from_gpu`: **`37,766.93 MB`** (`66,917` `gw_range_syncs`)
  1. `mtl_wait` / `mtl_wait_acq` / `mtl_finish` (`vka_tex_gw_sync_done`): **`33,816.14 MB` (`89.5%`)**, `58,833` span syncs
  2. `vka_tex_prepare` (`mali_gw_sync_spans_locked`): **`3,913.89 MB` (`10.4%`)**, `6,414` span syncs (of which **`3,577.53 MB` / `91.4%`** had no overlapping `GW_TAKES(im)` image)
  3. `copy_bt` (`vka_exec.c:1251-1252`, `mali_bc_dec` load-time): **`400.56 MB` (`1.1%`)**, `1,619` calls (`4,643.6 ms` `readback_wait`)
  4. `vka_tex_gw_drop_pool_range`: **`0.00 MB`**
- `g_gw` write kinds (pre-coalesce):
  - `GW_OPAQUE`: **`50,242.41 MB` (`95.3%`)** (`tbuf`: `2,254.48 MB`; RW SSBOs `vka_draw.c:1685`: `~47,987.93 MB`)
  - `GW_COPY`: **`2,432.47 MB` (`4.6%`)**
  - `GW_FILL`: **`17.01 MB`**
  - `GW_UPDATE`: **`0.07 MB`**
- Top `gw_up` textures (`vka_tex_prepare` at 5400 prepares):
  - `serial 4228` `16384x34 fmt 0x2e tgt 10`: `gw 2292`, `19,295.10 MB`
  - `serial 4537` `16384x14 fmt 0x2e tgt 10`: `gw 2292`, `7,597.85 MB`
  - `serial 4239` `16384x4 fmt 0x29 tgt 10`: `gw 2331`, `1,155.97 MB`

## 3. M6C.2 — Implemented Optimization (`DM_VK_MALI_READBACK_OPT=0/1`, Default `0`)

- `dm/gfx/nvn/nvn_mtl.h`, `dm/gfx/nvn/hle_nvn.c`: Marks `NVN_MEMORY_POOL_FLAGS_CPU_NO_ACCESS` pools on Android via `mtl_pool_set_cpu_no_access()`.
- `dm/gfx/vk_android/vka_mem.c`, `vka.h`: Tracks `cpu_no_access` on `pool_ent` (`mtl_pool_add` / `mtl_pool_del`), exposing `vka_mem_is_cpu_no_access(addr, size)`.
- `dm/gfx/vk_android/vka_tex.c`: When `DM_VK_MALI_READBACK_OPT=1` (and `V.mali_staging`):
  - `mtl_wait` / `mtl_wait_acq` / `mtl_finish` (`M6C_SRC_MTL_WAIT`) skips `CPU_NO_ACCESS` spans and leaves `w->mali_synced = 0`.
  - `vka_tex_prepare` (`M6C_SRC_TEX_PREP`) skips `CPU_NO_ACCESS` spans that do not overlap any `GW_TAKES(im)` image, while still syncing overlapping `GW_TAKES(im)` spans.
  - `copy_bt` (`vka_exec.c:1252`) continues to call `vka_mali_sync_from_gpu()` unconditionally.
- `dm/gfx/vk_android/vka_selftest.c`: Added `mali_readback_opt_selftest()` verifying `CPU_NO_ACCESS` skip, explicit readback, `mtl_pool_del` cleanup, and CPU-accessible reuse.
- Adreno/Turnip (`V.mali_staging == 0`) is completely untouched.

## 4. Required Architectural Prerequisite for M6D

To safely skip GPU-to-CPU readbacks on `CPU_NO_ACCESS` (or GPU-resident) buffers without corruption, **CPU-to-GPU re-uploads (`vka_mali_sync_ro`) must not overwrite `s.mali_mapped` with stale guest RAM after `vka_mali_sync_reset()`**:
1. Either keep a persistent GPU-written / GPU-authoritative ownership state on `CPU_NO_ACCESS` pools (so `vka_mali_sync_ro` does not re-copy guest RAM over `s.mali_mapped` after initial placement unless `OP_COPY_B2B`/`upload` requires it), **or**
2. Eliminate unnecessary per-frame `vka_mali_sync_reset()` invalidations for GPU-authoritative ranges, **and/or**
3. Address `tgt 10` (`NVN_TEXTURE_TARGET_BUFFER`) GPU-to-GPU image upload directly from `s.mali_mapped` / `vka_tbuf.c` without the GPU->CPU->GPU round-trip.
