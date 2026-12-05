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
- **Items to verify in the next Combined FG + SR operation**:
  1. Verify `Z.out` (`VK_FORMAT_A2B10G10R10_UNORM_PACK32`, `VK_IMAGE_USAGE_SAMPLED_BIT`) creates a valid `VkImageView` in `sgsr_copy()` / `fsr_copy()` (`raw_unorm_twin` / `g_pfmt` check).
  2. Verify `sr_bypass_native()` sees `gen[g]` (`cw == 960` or `640 < 1280`) as scaled and does **not** bypass SR on generated frames when `DM_RES_SCALE < 1.0`.
  3. Profile combined `Render (0.75x / 0.5x) + ZeroFG (30->60 / 45->60) + SR (FSR 1 / SGSR 1)` against the `< 4 W` target at `60 FPS` output.

### Option B (Rejected): `Render (0.5x/0.75x) -> Super Resolution (1.0x) -> ZeroFG (at 1.0x) -> Present`
- **Disadvantages**:
  1. Forces ZeroFG to run at full `1280x720` (`~4.1–5.6 ms` + `30.87 MB` VRAM), negating the resolution-scale savings for FG.
  2. Requires an extra `1280x720` intermediate target and barrier before `zfg_frame()`.
  3. Feeds RCAS sharpening halos into ZeroFG's optical flow pyramid.

---

## 2. LSFG Compatibility Note
- LSFG runs through the same `vka_framegen.c` hook before `present_one()`, so Option A also applies to LSFG without altering LSFG's internal flow path.
