# M5B.0 — GPU Stall Investigation & Instrumentation Report

- **Branch / Baseline**: `mali-port-dev`, verified M4C checkpoint `07c9fa6` (`mali-m4c-verified`)
- **M5B.0 Commit**: `b8e8ae8` (`mali-port(m5b.0): add bounded GPU stall, sync cache, and reupload diagnostics`)
- **Log Analyzed**: `0100C49025D3E000-20261126-183744.log` (EA SPORTS FC 27 Kick Off test on Xiaomi 15T Pro, Mali-G925, stock `r49p1`, `DM_VK_MALI_STAGING=1`, `DM_VK_PSO_ASYNC=0`)

## 1. Observed Stall Timeline Around Frame 992

| Frame / Event | Wall Time | Key Observations from Device Log |
|---|---|---|
| Frame 845 (pace) | ~83.5 s | `20.7 fps`, `replay recording 39.4 ms` (`other records 29.0 ms`), `all queue submits 7.1/frame`, `vertex buffers+dynamic 10.58 us/draw` |
| Frame 974 (pace) | ~87.9 s | `25.7 fps`, `replay recording 37.7 ms` (`other records 34.1 ms`), `all queue submits 9.0/frame` |
| Fence 1065 stall | ~88.5–90.8 s | `[RED] vk: GPU: fence 1065 not reached after 2.0 s (at 1064, 1067 handed to the queue)` |
| Frame 992 | 88.50 s | `GPU 4924.8 ms (busy; span 4925.5 ms, 0.7 waiting)`, `part 1 of 3` ran `4918.1 ms`, `texture uploads 140 first, 61.7 MB / 171.0 ms` |
| Frame 993 | 90.80 s | `whole frame 2291.5 ms`, `waits: GPU fences 2000.3 ms`, `GPU 17.5 ms` |
| Frame 994 | 93.75 s | `whole frame 2947.9 ms`, `waits: acquire 2930.2 ms`, `GPU 38.8 ms` |

## 2. Assessment of the 4918.1 ms GPU Part & `GROUP_ERROR_FATAL`

1. **Real GPU/Queue Stall (Not Just a Timestamp Wrap)**:
   - Wall-clock timestamps advance from `88.50 s` (frame 992) -> `90.80 s` (frame 993) -> `93.75 s` (frame 994) (`5.25 s` total), matching `4924.8 ms` GPU busy + `2930.2 ms` swapchain acquire wait.
   - `other records 29.0–34.1 ms` and `all queue submits 7.1–9.0/frame` on frames 845–974 directly correspond to `flush_wait_cb()` calling `vka_queue_idle()` mid-frame on GPU-written BCn `copy_bt` operations.
2. **`GROUP_ERROR_FATAL (0x10002c2)`**:
   - Observed at `53.2 s` (`[WARN] Received a GROUP_ERROR_FATAL error on group(0)`, `sideband(0x6023b1f000), status(0x10002c2)`) during early menu startup (distinct from the M1 `0x250002c2` MMU fault). The driver recovered and continued cleanly through frame 749, so it is tracked separately from the frame-992 Kick Off load stall.

## 3. Bounded Instrumentation Added (`b8e8ae8`)

- **`vka_m5b_diag_t g_m5b_diag`** (`vka.h`, `vka_mem.c`, `vka_dev.c`, `vka_exec.c`, `vka_tex.c`):
  - `queue_idle_calls`, `queue_idle_ns` (`vka_queue_idle`)
  - `readback_waits`, `readback_wait_ns` (`copy_bt` GPU-written BCn path)
  - `sync_cache_hits`, `sync_cache_misses`, `sync_cache_collisions`, `sync_cache_resets`, `sync_cache_range_invals`
  - `bytes_to_gpu`, `bytes_from_gpu`, `gw_range_syncs`
  - `tex_reupload_gw`, `tex_reupload_dirty`, `tex_reupload_sparse`, `tex_reupload_video`
- **Per-part stall dump (`vka_exec.c`, `vka_draw.c`)**:
  - Tracks per-slot/per-part `draws`, `ind_draws`, `dispatches`, `ind_dispatches`, `copies`, `flush_waits`, `last_vs`, `last_fs`, `last_cs`, `last_ind`.
  - Automatically logged on `GPU time: a part ran ... ms` (`M5B stall part`) and on `fence ... not reached after 2.0 s` (`M5B stall dump`), plus a periodic `M5B diag (frame-300)` line every 300 frames.
