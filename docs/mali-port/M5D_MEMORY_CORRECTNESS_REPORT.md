# Milestone 5D — Shadow Memory Correctness Report

Date: `2026-11-27`  
Branch: `mali-port-dev` (over M5C checkpoint `5dcfa78`)

## 1. Scope Audited

Inspected the current implementation in:
- [vka_mem.c](../../dm/gfx/vk_android/vka_mem.c)
- [vka_draw.c](../../dm/gfx/vk_android/vka_draw.c)
- [vka_exec.c](../../dm/gfx/vk_android/vka_exec.c)
- [vka_tex.c](../../dm/gfx/vk_android/vka_tex.c)
- [vka_tbuf.c](../../dm/gfx/vk_android/vka_tbuf.c)

## 2. Path-by-Path Audit & Verification

| Path | Mechanism | Audit Result | Action Taken |
|---|---|---|---|
| `mali_sync_dir()` (`vka_mem.c`) | Loops `while (rem)` across physical segments (`g_sg`) and sparse virtual pool runs (`nvn_sparse_run` + `mtl_pool_need`). | **Defect found**: did not check `g_hole` when `g_nhole > 0`, risking a `SIGSEGV` if a partial `vka_mem_release()` hole exists inside a `mali_mapped` segment. | Added `vkh_piece(&g_hole, ...)` hole-skipping guard under `g_rw` when `g_nhole > 0`. |
| `vka_mali_sync_ro()` & Interval Sync Cache (`vka_mem.c`) | Sorted disjoint interval array `g_mali_ivs` (`MALI_SYNC_MAX_INTERVALS = 2048`), binary search hit, gap-only `mali_sync_dir()`, generation check (`g_mali_iv_gen`), reset per submission (`vka_draw_sub_begin`). | **Already correct** for single-VA and physical->virtual invalidation (`is_vpool` entries dropped on `vka_mali_sync_invalidate_range`). **Defect found**: `virtual -> physical` invalidation missed non-`is_vpool` physical entries when `vka_mali_sync_invalidate_range` was called with a virtual pool address. | Split `mali_invalidate_range_one()` and resolved `nvn_sparse_run()` in `vka_mali_sync_invalidate_range()` so virtual pool invalidations also invalidate underlying physical cache entries. |
| `vka_mali_sync_to_gpu()` (`vka_mem.c`) | Uncached CPU->shadow copy via `mali_sync_dir(addr, size, 1)` across segments and virtual pools. | **Already correct** (no 16 MiB clamp, cross-segment and virtual-pool safe). | Documented; no change to `vka_mali_sync_to_gpu()` itself. |
| `vka_mali_sync_from_gpu()` (`vka_mem.c`) | Calls `vka_mali_sync_invalidate_range()` then `mali_sync_dir(addr, size, 0)`. | **Already correct**. | Documented. |
| Partial overlapping writes (`vka_draw.c`, `vka_exec.c`, `vka_tbuf.c`, `vka_tex.c`) | Callers previously used `if (!vka_tex_gw_since(addr, size, 0)) vka_mali_sync_*(addr, size)`. | **Defect found**: (1) Partial overlap between a pending GPU write `[A, B)` and a larger CPU-written binding `[A-X, B+Y)` skipped syncing the uncovered CPU sub-ranges `[A-X, A)` and `[B, B+Y)`. (2) `inst_ib()` (`vka_draw.c`) lacked the `!vka_tex_gw_since()` guard entirely and retained a 16 MiB clamp. | Added `vka_tex_gw_sync_cpu_to_gpu(addr, size, ro)` (`vka_tex.c`) to subtract active `g_gw` intervals (and resolved physical intervals for virtual pools) and sync only uncovered sub-ranges. Updated all callers including `inst_ib()`. |
| GPU write -> newer CPU write (`vka_tex.c`, `vka_exec.c`) | `vka_tex_prepare()` coalesced all retired `g_gw` entries (`w->fence <= done`) and called `vka_mali_sync_from_gpu()` unconditionally at the next submission. | **Defect found**: If the guest waited on a fence (`mtl_wait` / `mtl_wait_acq` / `mtl_finish`) or `copy_bt` synced it, and the CPU then wrote newer data to guest RAM before the next `vka_tex_prepare()`, `vka_tex_prepare()` overwrote the newer CPU data with stale shadow buffer contents. | Added `mali_synced` flag to `gw_t`, `vka_tex_gw_sync_done(vka_done())` called on fence waits (`mtl_wait`, `mtl_wait_acq`, `mtl_finish`, `copy_bt`), and skipped `mali_synced` entries in `vka_tex_prepare()` and `vka_tex_gw_since()`. |
| Virtual pool aliasing (`vka_tex.c`, `vka_mem.c`) | `g_gw` recorded only the virtual address `dst` passed by the command. | **Defect found**: A GPU write to virtual address `V1` was not visible to `vka_tex_gw_since()` / `vka_tex_gw_sync_cpu_to_gpu()` when accessed via physical address `P` or another virtual alias `V2`. | In `gw_add()`, when `V.mali_staging` is active and `dst` is a virtual pool address, resolved `nvn_sparse_run()` chunks and also recorded the physical range in `g_gw`. |
| Pool remapping / Allocation reuse (`vka_mem.c`, `vka_tex.c`) | `mtl_pool_del()` invalidated `g_mali_ivs` / `g_mali_sync_cache`, but left completed `g_gw` entries in `vka_tex.c`. | **Defect found**: Reusing the same guest address range for a new pool could hit stale `g_gw` entries from the finalized pool. | Added `vka_tex_gw_drop_pool_range(addr, size)` called from `mtl_pool_del()` when `V.mali_staging` is active. |
| Scoped `GW_OPAQUE` readback (`vka_exec.c`, `vka_tex.c`) | `copy_bt()` (`mali_bc_dec`) uses `vka_tex_gw_pending_fence(..., g_readback_safe_seq, ...)` (`DM_VK_MALI_BATCH_READBACK=1`) and `g_readback_fence`. | **Already correct** (waits only for the overlapping pending fence or flushes once if `fence == 0`, then syncs from GPU). | Added `vka_tex_gw_sync_done(vka_done())` after wait so `g_gw` entries are marked synced. |

## 3. Invariants Preserved

- **Adreno / Turnip (`V.mali_staging == 0`)**: All new helpers early-return when `!V.mali_staging`; `inst_ib()` and all draw/exec paths preserve identical non-Mali behavior.
- **No new memory backend / no AHardwareBuffer**: Uses existing Copy Mode shadow buffer architecture.
