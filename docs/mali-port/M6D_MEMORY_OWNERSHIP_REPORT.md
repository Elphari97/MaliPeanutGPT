# M6D — Persistent Memory Ownership & Readback Recovery Report

## 1. Executive Summary & Decision Gate

- **Device**: Xiaomi 15T Pro (Dimensity 9400+, ARM Mali-G925-Immortalis MC12, stock Vulkan 1.3.278 driver `0xc401000`).
- **Starting Checkpoint**: `55adef0` (`m6c-experimental`), `DM_VK_MALI_HOST_CACHED=0`, `DM_VK_MALI_READBACK_OPT=0`.
- **Decision**: **PARTIAL PASS** — **Keep `DM_VK_MALI_READBACK_OPT=0` by default; do not tag `mali-m6d-verified` yet.**
  - Confirmed M6D.1 cross-frame data-authority failure with a failing production-path selftest (`m6d cross-frame-authority: FAIL`, `got 0xaaaaaaaa want 0xfa0`) before the fix.
  - Implemented persistent GPU-authoritative interval tracking (`g_gpu_auth` in `vka_mem.c`), preserved GPU authority across `vka_mali_sync_reset()` and `vka_tex_gw_sync_cpu_to_gpu(..., ro=0)` (indirect draw/dispatch buffers), and added host-CPU-read reconciliation (`vka_mali_auth_reconcile` + `vka_tex_gw_reconcile_done`).
  - **Selftests**: **9/9** Mali selftests (`5` M5D + `2` M6B + `1` M6C + `1` M6D `cross-frame-authority`) **PASS** (`graphics selftest returned 0: PASS`).
  - **Gameplay**: Gate B visual regression (menu background, team selection players/hair, match loading) and Gate C/D (>2 min active Kick Off gameplay) **PASSED** visually, cutting active-gameplay `bytes_from_gpu` by **91.4%** (`9.213 -> 0.792 MB/frame`) and `longframes` by **>50%** (`2,071 -> 785`).
  - **Remaining Gap**: `2` `GROUP_ERROR_FATAL` warnings occurred at frame `2637` (early transition) in Gate B (vs `0` in Gate A), and extended 2-consecutive-match validation has not yet been run.

## 2. M6D.1 — Confirmed Root Cause & Pre-Fix Failure

### Root Causes Identified
1. **Per-frame RO cache reset vs. persistent authority**: `vka_draw_sub_begin()` (`vka_draw.c:166`) calls `vka_mali_sync_reset()` every submission, clearing `g_mali_ivs`. When `DM_VK_MALI_READBACK_OPT=1` skipped GPU->guest readback and `vka_tex_prepare()` retired `g_gw`, guest RAM remained stale; on the next frame `vka_mali_sync_ro()` missed `g_mali_ivs` and uploaded stale guest RAM over `s.mali_mapped`.
2. **Indirect draw/dispatch `ro = 0` overwrites**: `vka_draw.c` (`3200`, `3238`, `3639`, `2655`, `2656`) and `vka_tbuf.c:175` call `vka_tex_gw_sync_cpu_to_gpu(..., 0)` before GPU indirect reads, which previously called `vka_mali_sync_to_gpu()` and overwrote GPU-written indirect buffers in `g_gpu_auth` with stale guest RAM (causing `GROUP_ERROR_FATAL`, missing hair, and match-load failure).
3. **In-`g_gw` host CPU reads**: Host reads (`cpu_read`, `vka_tex_gw_read`, `upload_tracked`, `upload_fill`) between `mtl_wait` (which skipped `CPU_NO_ACCESS` readback) and `vka_tex_prepare()` (which retires `g_gw` into `g_gpu_auth`) needed to reconcile completed `!mali_synced` `g_gw` entries without re-locking `g_tmu`.

### Pre-Fix Failing Regression Test
- APK: `m6d-repro` (`A1CAD1D7EF406C03DB162819478930F45E4D0C910A3364071DADD55AE5FEF764`), log `.mali-dev/logs/m6d/repro_before_fix.log`:
  - `selftest: m6d authority ssbo[0] got 0xaaaaaaaa want 0xfa0 (Pattern A = 0xaaaaaaaa)`
  - `selftest: m6d cross-frame-authority: FAIL`

## 3. M6D.2 — Persistent Data-Authority Implementation

- **`g_gpu_auth` (`dm/gfx/vk_android/vka_mem.c`)**:
  - Sorted, coalesced interval array (`MALI_GPU_AUTH_MAX_IVS = 8192`) storing physical ranges where `s.mali_mapped` is strictly newer than guest RAM.
  - Survives `vka_mali_sync_reset()` (`auth_surviving_resets` counter).
  - Virtual pool addresses are resolved via `nvn_sparse_run()` in `mali_auth_resolve_spans()` so physical/virtual aliases share physical authority.
  - Partial overwrites (`vka_mali_sync_to_gpu`) carve out `[addr, addr + size)` and split remaining `[lo, addr)` / `[addr + size, hi)` intervals.
  - Capacity eviction reconciles (`vka_mali_sync_from_gpu`) before dropping metadata (`auth_unknown_fallbacks`).
  - Pool destruction (`mtl_pool_del`) clears `[mem, mem + size)`.
- **RO & indirect `ro=0` preservation**:
  - `vka_mali_sync_ro()` and `vka_mali_sync_to_gpu_preserve_auth()` subtract `g_gpu_auth` via `mali_sync_ro_subtract_gpu_auth()`, skipping stale guest->shadow uploads (`auth_stale_uploads_prevented`, `auth_upload_bytes_avoided`).
- **Host CPU read reconciliation**:
  - `vka_mali_auth_reconcile()` syncs overlapping `g_gpu_auth` spans via `vka_mali_sync_from_gpu()` before host reads in `cpu_read()`, `vka_tex_gw_read()`, `upload()`, `upload_tracked()`, `upload_fill()`, `upload_rows_tracked()`, and `upload_bands_tracked()`.
  - `vka_tex_gw_reconcile_done()` (outside `g_tmu`) and `mali_gw_sync_spans_locked(..., M6C_SRC_RECONCILE, ...)` (inside `g_tmu`) reconcile completed `!mali_synced` `g_gw` entries.
- **M6C Attribution Discrepancy Fixed (`dm/gfx/vk_android/vka_exec.c:1251-1256`)**:
  - `copy_bt` now snapshots `b0` *after* `vka_tex_gw_sync_done(vka_done())`, eliminating the `+363.66 MB` double-count between `rb_mtl_wait_bytes` and `rb_copy_bt_bytes`. Verified in Gate A: `4,517.26 + 43,014.16 + 0.00 + 36.91 = 47,568.33 MB` vs `bytes_from_gpu = 47,568.32 MB`.

## 4. Modified Source Files

- `dm/gfx/vk_android/vka.h`
- `dm/gfx/vk_android/vka_mem.c`
- `dm/gfx/vk_android/vka_tex.c`
- `dm/gfx/vk_android/vka_draw.c`
- `dm/gfx/vk_android/vka_exec.c`
- `dm/gfx/vk_android/vka_selftest.c`
