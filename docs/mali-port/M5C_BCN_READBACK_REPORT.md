# M5C.4 — BCn Readback Batching Report

- **M5C.4 Commit**: `142a753`
- **Baseline (`190801.log`)**: `1,625` `readback_wait` calls (`3,677.6 ms`) during Kick Off loading (`frames 900–1078`).

## 1. Root Cause of Remaining Unnecessary Flushes

- `copy_bt` (`mali_bc_dec`) called `vka_tex_gw_since(c->src, span, g_readback_safe_seq)` which matched **all** `g_gw` entries with `seq > g_readback_safe_seq`, including:
  1. Writes from earlier submissions whose `fence <= vka_done()` (already completed on GPU, awaiting retirement in the next `vka_tex_prepare()`).
  2. Writes from earlier already-submitted command buffers (`fence > vka_done()`), which do not require splitting/flushing the *current* open command buffer (`g_cb`).

## 2. Dependency-Specific Batching (`vka_tex_gw_pending_fence`)

- Added `vka_tex_gw_pending_fence(addr, n, since_seq, &need_flush, &wait_fence)` (gated by `DM_VK_MALI_BATCH_READBACK=1`):
  - **Already completed (`fence <= vka_done()`)**: 0 waits, 0 flushes; proceeds directly to `vka_mali_sync_from_gpu(c->src, span)`.
  - **In-flight in earlier submission (`fence > vka_done()`, `need_flush == 0`)**: waits on `vka_wait_done(wait_fence, vka_hang_ns())` **without** splitting `g_cb`.
  - **Recorded in current open `g_cb` (`fence == 0`, `need_flush == 1`)**: flushes and waits on `g_readback_fence` with explicit `VK_PIPELINE_STAGE_HOST_BIT` barrier and updates `g_readback_safe_seq`.
