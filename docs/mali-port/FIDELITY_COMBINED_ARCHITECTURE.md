# Operation Fidelity — Combined FG + SR Architecture (`TSR-G`)

- **Date**: `2026-12-05`
- **Branch**: `operation-fidelity-superresolution`
- **Scope**: Architectural preparation only for the next combined **FG + SR** operation (no combined FG + SR pipeline changes or optimization executed during TSR).

---

## 1. Pipeline Order Comparison

### Option A (Recommended): `Render (0.5x/0.75x) -> ZeroFG -> Super Resolution (FSR 1 / SGSR 1) -> Present`
- **How it maps to current code (`vka_present.c`, `vka_framegen.c`)**:
  - `vka_fg_frame()` (`present_main`) runs **before** `present_one()` (`vka_present.c:1200-1217`).
  - `zfg_frame()` crops to `vka_rs_rect(im, &cx, &cy, &cw, &ch)` (`960x540` at `0.75x`, `640x360` at `0.5x`) and emits `gen[g]` at `(cw, ch)` (`gi.has_crop = 0`).
  - `present_one()` then runs `sgsr_copy()` or `fsr_copy()` on both `gen[g]` and real `im` straight into swapchain `g_simg[idx]`.
- **Advantages**:
  1. **Lower ZeroFG GPU cost & bandwidth**: ZeroFG operates on `56.25%` (`0.75x`) or `25%` (`0.5x`) of `720p` pixels instead of `100%`, reducing ZeroFG compute time and working VRAM proportionally.
  2. **Cleaner Optical Flow**: ZeroFG estimates motion on unsharpened pixels rather than RCAS/SGSR-sharpened edges, avoiding ringing-induced flow noise.
  3. **Zero extra intermediate copies**: `SGSR 1` (1-pass) and `FSR 1` write directly to the swapchain image `g_simg[idx]` in `present_one()`.
- **Items verified in Graphics Unification (`GU-F`, `090131.log`)**:
  1. `Z.out` (`VK_FORMAT_A2B10G10R10_UNORM_PACK32`, `out_fmt=64`) is consumed cleanly by `FSR 1` / `SGSR 1` (`60.1–60.3 FPS`, `drop=0`, `0/300/0/0` pacing).
  2. `g_sr_guest_w x g_sr_guest_h` tracks unscaled guest resolution from real frames (`it->src == NULL`) so `Game Native (1.0x)` upscales both real frames and ZeroFG generated frames (`960x540 -> 1280x720`) instead of bypassing `gen[g]`.
  3. `g_sr_nat` uses `g_rot.pipe` (`VK_FILTER_LINEAR`) for the final `Game Native -> Swapchain` blit so `g_pre` (`ROTATE_90/270`) is handled correctly on Android.

### Option B (Rejected): `Render (0.5x/0.75x) -> Super Resolution (1.0x) -> ZeroFG (at 1.0x) -> Present`
- **Disadvantages**:
  1. Forces ZeroFG to run at full `1280x720` (`~4.1–5.6 ms` + `30.87 MB` VRAM), negating the resolution-scale savings for FG.
  2. Requires an extra `1280x720` intermediate target and barrier before `zfg_frame()`.
  3. Feeds RCAS sharpening halos into ZeroFG's optical flow pyramid.

---

## 2. LSFG Compatibility Note
- LSFG runs through the same `vka_framegen.c` hook before `present_one()`, so Option A also applies to LSFG without altering LSFG's internal flow path.
