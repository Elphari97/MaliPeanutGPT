# M10C-3 — Conventional Framebuffer Validation Report (Gate E)

**Date**: `2026-12-04`  
**Branch**: `m10-operation-legacy`  
**APK**: `MaliPeanutGPT-0.8-m10c-texture-control-debug.apk` (SHA-256 `D4A508A8...`)  
**Device**: Xiaomi 15T Pro (`Mali-G925-Immortalis MC12`, `v1.r49p1-03bet0`)

---

## 1. Source Audit Findings (`vka_draw.c`, `vka_tex.c`)

- Audited `fb_obtain_conv()` and `vka_fb_forget_view()` (`dm/gfx/vk_android/vka_draw.c:434-500`) and all `vkDestroyImageView` call sites across `dm/gfx/vk_android/`.
- **Confirmed**: Only `vka_tex.c:315, 318` (`img_destroy()`, invoked via `vka_after()` after GPU fence completion) destroys render-target `vka_img` views; both call `vka_fb_forget_view(v->v)` prior to `vkDestroyImageView`. Helper/swapchain/storage views (`vka_present.c`, `vka_fsr3.c`, `vka_tex.c:5057/5113`) are never passed to `fb_obtain_conv()`.
- **Bugs Fixed in `M10C-3` (`b4fbc349`)**:
  1. `fb_obtain_conv()` lookup now checks `g_cfbc[idx].used == 1` so `used == 2` tombstones cannot match a stale hash/key.
  2. Added `g_cfbtomb` tracking and rehash trigger (`2 * (g_cfbn + g_cfbtomb + 1) > g_cfbcap`) so destroyed-view tombstones cannot saturate the open-addressed table.

---

## 2. Physical-Device Validation (`DM_VK_CONV_FB=1`)

- **Test Log**: `0100C49025D3E000-20261204-141951.log` (FC27 Kick Off, `DM_VK_CONV_FB=1` via Extra environment).
- **Effective Diagnostics**:
  - `[mali-diag] policy=Performance (override) req_pol=2 ovr_src=extra_env`
  - `[mali-diag] effective: ... classic_rp=1 conv_fb=1`
- **Results**:
  - Reached **`frame 3570`** in FC27 Kick Off gameplay.
  - **`59.9–60.1 fps`** steady gameplay (`GPU busy p50/p90 12.2–12.5 / 13.5–14.8 ms`, `replay recording 9.4–10.5 ms`).
  - **`0` `vkCreateFramebuffer(conv)` errors**, **`0` crashes**, **`0` new `[RED]`s**, **`0` visual glitches**.
- **Cleanup**: `DM_VK_CONV_FB=1` removed after test; normal `imagelessFramebuffer` default (`conv_fb=0`) restored and verified in Cases A, B, and C.
