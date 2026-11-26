# M5B.3 — Dependency-Specific GPU Readback Report

- **M5B.3 Commit**: `60c1e8b` (`mali-port(m5b.3): replace mid-frame queue_idle with dependency-specific fence readback`)
- **Target Path**: `copy_bt` (`mali_bc_dec` CPU decode of GPU-written BCn sources) in `dm/gfx/vk_android/vka_exec.c`

## 1. Problem in Verified Baseline (`07c9fa6`)

- `flush_wait_cb()` called `part_submit(&pa)` followed by `vka_queue_idle()` (`vkWaitSemaphores` up to `vka_fence_queued()` + `vkQueueWaitIdle(V.q)` holding `V.qmu`), and did **not** record a `VK_PIPELINE_STAGE_HOST_BIT` memory barrier before `vkEndCommandBuffer`.
- Every GPU-written BCn `copy_bt` call (including consecutive mip levels of the same texture) triggered a full queue drain, splitting submissions up to `7.1–9.0` times/frame and adding `29.0–34.1 ms` in `other records`.

## 2. M5B.3 Solution

1. **Explicit Device-to-Host Memory Dependency**:
   - After `vka_enc_sync()`, `flush_wait_cb()` records `VkMemoryBarrier` (`VK_ACCESS_MEMORY_WRITE_BIT` -> `VK_ACCESS_HOST_READ_BIT | VK_ACCESS_HOST_WRITE_BIT`, `ALL_COMMANDS_BIT` -> `HOST_BIT`).
   - Mali shadow buffers are allocated `HOST_VISIBLE | HOST_COHERENT` (`vka_mem.c`), so the host barrier makes GPU writes visible immediately after fence completion.
2. **Dependency-Specific `VkFence` Wait**:
   - Submits the current command buffer via `vka_submit_fence(pa.cb, 0, g_readback_fence, pa.gate)` and waits **only** on `g_readback_fence` via `vkWaitForFences(..., vka_hang_ns())` — avoiding `vkQueueWaitIdle` and `V.qmu` contention.
3. **Safe Readback Coalescing (`g_readback_safe_seq`)**:
   - Records `seq_now = vka_tex_gw_seq()` before submitting the readback fence, and advances `g_readback_safe_seq = seq_now` once `vkWaitForFences` succeeds.
   - Subsequent `copy_bt` calls check `vka_tex_gw_since(c->src, span, g_readback_safe_seq)`. If no newer GPU write touched `[c->src, c->src + span)` after the completed fence, `flush_wait_cb()` is skipped while `vka_mali_sync_from_gpu(c->src, span)` still copies that mip/region from shadow to guest RAM.
4. **A/B Switch**:
   - `DM_VK_MALI_FENCE_READBACK=1` (default) uses the fence path; `0` preserves the legacy `vka_queue_idle()` fallback for A/B comparison.
