# Milestone 5D — Resource Lifetime Audit Report

Date: `2026-11-27`  
Branch: `mali-port-dev` (over M5C checkpoint `5dcfa78`)

## 1. Audited Lifetimes

| Resource | Implementation | Lifetime / Retirement Mechanism | Audit Result |
|---|---|---|---|
| Shadow buffers (`vka_mem.c`) | `place()` / `unplace()` / `mali_seg_destroy()` | `detach()` removes segment from `g_sg` under `g_rw` wrlock, bumps `g_sg_gen` and `vka_seg_gen`, invalidates sync cache, and defers `mali_seg_destroy()` via `vka_after(vka_fence_last() + 1, ...)`. | **Safe**: `vka_fence_last() + 1` covers both submitted and currently-recording submissions. |
| Pool finalization (`vka_mem.c`, `vka_tex.c`) | `mtl_pool_del()`, `vka_tex_drop_pool()` | Waits on `g_lzcv` if `lazy == 2`, detaches segments, unplaces asynchronously (`V.mali_staging`), drops `g_gw` completed entries for the pool range (M5D fix), and evicts unheld images (`!im->holds`). | **Fixed** stale `g_gw` retention across pool reuse at the same address. |
| Main image & view destruction (`vka_tex.c`) | `unref_locked()`, `im_unhold_locked()`, `img_destroy()` | Uses `vto_retire_fence(im->last_fence, g_recorded_fence)` and `vka_after(f, img_destroy, im)`; `im_unhold_locked` uses `vka_fence_last() + 1`. | **Safe**. |
| Buffer-texture images & views (`vka_tbuf.c`) | `retire_view()`, `retire_img()` | Eviction on `NVIEW` / `NIMG` capacity or `vka_seg_gen` change inside `vka_tbuf_view()` / `vka_tbuf_refresh()`. | **Defect found**: Both `retire_view()` and `retire_img()` passed `vka_fence_last()` (without `+ 1`) to `vka_after()`. If the previous submission had already completed (`g_done >= vka_fence_last()`), `vka_after()` destroyed the `VkBufferView` / `VkImage` / `VkImageView` / `VkDeviceMemory` **immediately** while the currently-recording command buffer (`g_cb`) still referenced it. **Fixed** both to `vka_fence_last() + 1`. |
| Draw-path texel buffer views (`vka_draw.c`) | `tbuf_view()`, `g_tbc`, `g_tbv` | Uses `vka_after(vka_fence_last() + 1, tbv_destroy, ...)`. | **Safe**. |
| Descriptor sets & pools (`vka_draw.c`, `vka_exec.c`) | `g_dp[NSLOT][MAXPOOLS]` (`NSLOT = 8`) | `vka_rp_sub_begin()` waits on `g_slot[k].vf` or `vka_wait_done(g_slot[k].fence, UINT64_MAX)` before calling `vka_draw_sub_begin()` -> `vkResetDescriptorPool()`. | **Safe**. |
| Staging / scratch buffers (`vka_dev.c`) | `sblk`, `vka_scratch()`, `vka_scratch_retire()`, `sblk_trim()` | Class 0 retires at submission `fence`; Class 1 (upload batch) retires at upload timeline `val`. `sblk_idle()` checks `b->fence <= (b->up ? udone : done)`. | **Safe** (even for unsignalled commits, `vka_done()` only advances when a later commit signals past `fence`). |
| Deferred destruction & fences (`vka_dev.c`) | `vka_after()`, completion thread, `g_done` | Completion thread runs `post_rec` callbacks, updates `g_done` with `__ATOMIC_RELEASE`, then drains `g_after` entries with `a->fence <= g_done`. | **Safe**. |

## 2. Assessment of Earlier Startup `GROUP_ERROR_FATAL` (`0xb0002c2` / `0x10002c2`)

- In earlier M5B/M5C runs (`212222.log`, `215115.log`), a `GROUP_ERROR_FATAL` warning (`status(0xb0002c2)` / `0x10002c2`) was observed once during menu startup, after which the driver recovered.
- While the `vka_tbuf.c` `retire_view()` / `retire_img()` premature-destruction bug (`vka_fence_last()` without `+ 1`) **is** a verified mechanism that can cause a use-after-free GPU fault if `NVIEW`/`NIMG` or `vka_seg_gen` triggers mid-submission, **there is no direct device-log evidence linking that specific startup warning to `vka_tbuf.c`**. Root-cause attribution for `0xb0002c2` remains unconfirmed until verified on-device.
