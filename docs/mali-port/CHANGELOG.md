# Changelog (Mali-G925 Port)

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
