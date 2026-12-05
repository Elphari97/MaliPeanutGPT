# Operation Fidelity — Graphics Unification Report (`GU-A..GU-G`)

- **Date**: `2026-12-05`
- **Branch**: `operation-fidelity-unification` (branched from `fidelity-tsr-checkpoint` `1a41b1b1`)
- **Latest Source Commit**: `f60eb250` (on top of `79e2e9b9` and `19b80a04`)
- **Verified APK**: `MaliPeanutGPT-0.11-fidelity-unified-debug.apk`
  - **Size**: `131,458,738` bytes
  - **SHA-256**: `12619218475314DD1946EEBB232605081A1016A828AF88C95167F074DDD9D746`
  - **`verify_apk.py`**: `PASS` (`153/153` profiles, `Generic host: True`)

---

## 1. Completed Graphics Unification Milestones

### GU-A — Independent Super Resolution Output Target (`DM_VK_SR_TARGET`)
- Added selectable **Output Resolution** (`Screen Resolution` default `0`, `Game Native (1.0x)` `1`) independent of `Resolution Scale` (`0.5x / 0.75x / 1.0x`).
- Dynamically resolves unscaled guest dimensions (`g_sr_guest_w x g_sr_guest_h`: `1280x720` Handheld, `1920x1080` Docked) from real frames (`it->src == NULL`), ensuring both real frames and ZeroFG generated frames (`960x540`) upscale to `1280x720` when `Game Native (1.0x)` is selected.
- Uses `g_rot.pipe` (`VK_FILTER_LINEAR`) for the final `Game Native -> Swapchain` blit so `g_pre` (`ROTATE_90/270/180`) is respected on Android displays.

### GU-B — Enable Super Resolution at `1.0x`
- Replaced the unconditional `1.0x` bypass with dimension-based bypass (`sr_w <= cw && sr_h <= ch`):
  - `720p -> 720p` (`Game Native`): bypassed (`bypass=1`, `0` SR cost).
  - `720p -> 2276x1280` (`Screen`): active (`084614.log`: `SGSR 1` `0.50–0.59 ms` GPU, `60.0–60.1 FPS`).

### GU-C / GU-D / GU-E — Unified Graphics Tab, Legacy Upscaler Removal & Quick Settings
- Moved **Frame Generation** and **Frame Generation HUD** from `Advanced` into the `Graphics` (`picture`) tab of `GameSettings.java`.
- Removed the redundant legacy `Upscaler` / `FSR sharpness` rows (for non-DLSS titles) and the duplicate `Resolution scale` row in `GameSettings.java`, leaving `Super Resolution` as the single unified control (`Resolution Scale`, `Algorithm`, `Output Resolution`, `Sharpening Strength`).
- Updated `SidePanel.java` Quick Settings with live `OFF / FSR 1 / SGSR 1`, `Screen / Game Native`, `Sharpening` slider, and runtime dimensions (`Render: WxH | SR: ALGO ->WxH ms (P) | Out: WxH`).

### GU-F — Verified Fusion Pipeline (`Render -> ZeroFG -> SR -> Present`)
- Verified on Xiaomi 15T Pro (`090131.log`):
  - `ZeroFG` runs at scaled render resolution (`960x540`, `out_fmt=64` `A2B10G10R10`).
  - `FSR 1` / `SGSR 1` upscales both real and generated frames either to `Game Native` (`1280x720`, `vram=21,600 KB`) or directly to `Screen` (`2276x1280`, `vram=34,140 KB`), achieving **`60.1–60.3 FPS`** output with **`fg_pace=0/300/0/0`** and **`drop=0`**.
