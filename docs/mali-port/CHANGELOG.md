# Changelog (Mali-G925 Port)

## Milestone 5D Verified (`mali-m5d-verified`)
- **Resource Lifetime (`vka_tbuf.c`)**: Fixed premature destruction in `retire_view()` and `retire_img()` (`vka_fence_last()` -> `vka_fence_last() + 1`) so evicted buffer-texture views/images are never destroyed mid-submission.
- **Shadow Memory Correctness (`vka_tex.c`, `vka_mem.c`, `vka_draw.c`, `vka_exec.c`, `vka_tbuf.c`)**:
  - Added `vka_tex_gw_sync_cpu_to_gpu()` to subtract active `g_gw` intervals and sync only uncovered CPU sub-ranges on partial overlaps; fixed missing `g_gw` guard and 16 MiB clamp in `inst_ib()`.
  - Added `gw_t.mali_synced` and `vka_tex_gw_sync_done()` on fence waits (`mtl_wait`, `mtl_wait_acq`, `mtl_finish`, `copy_bt`) so `vka_tex_prepare()` never overwrites newer CPU writes.
  - Added `g_hole` guard in `mali_sync_dir()`, physical-range invalidation in `vka_mali_sync_invalidate_range()`, physical-range recording for virtual-pool writes in `gw_add()`, and `vka_tex_gw_drop_pool_range()` in `mtl_pool_del()`.
- **Deterministic Selftests (`vka_selftest.c`)**: Added `mali_mem_lifetime_selftest()` (5/5 `PASS` on Xiaomi 15T Pro in `0100C49025D3E000-20261127-084756.log`).

## `142a753` — Milestone 5C.2–5C.4 (Texture Prepare, GW Coalescing & BCn Readback Batching)
- Added `M5C texprof` per-resource top-reupload tracker and `vka_tex_prepare()` phase timers.
- Coalesced retired `g_gw` ranges before `vka_mali_sync_from_gpu()` in `vka_tex_prepare()`.
- Replaced redundant `vka_mali_sync_to_gpu()` in `upload_rows_tracked()` / `upload_bands_tracked()` with `vka_mali_sync_invalidate_range()`.
- Added `vka_tex_gw_pending_fence()` so `copy_bt` skips waits for completed fences and avoids splitting `g_cb` for earlier submissions.

## `0e7d38b` — Milestone 5C.1 (Zero-Overhead Stall Timestamping)
- Added per-slot `g_stall_qp` pass/dispatch GPU timestamping (`DM_VK_M5C_STALL_TS=1`), dumping Top 12 slowest steps when a part exceeds `200 ms`.

## `ec54222` — Milestone 5B Verified (`mali-m5b-verified`)
- Replaced hash-based RO sync cache with sorted disjoint coalesced intervals (`g_mali_ivs`), reducing `bytes_to_gpu` by 5.65x (`58.6 GB` -> `10.4 GB` at f1200) and `vertex buffers+dynamic` by 10x (`35.9–47.1` -> `3.35–4.01 us/draw`).
- Replaced mid-frame `vka_queue_idle()` in `copy_bt` with dependency-specific `VkFence` readback (`g_readback_fence`).

## `07c9fa6` — Milestone 4C Verified (`mali-m4c-verified`)
- Restored FC 27 menu text, UI, team logos, player skin, faces, hands, and knees on stock Mali-G925 (`DM_VK_MALI_STAGING=1`, `DM_VK_PSO_ASYNC=0`).
