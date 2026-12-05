# Operation Fidelity — True Super Resolution Report (`TSR-B..TSR-E`)

- **Date**: `2026-12-05`
- **Branch**: `operation-fidelity-superresolution`
- **Source Commit**: `ef3e6af3` (on top of `0dbac6e9` TSR-A)
- **Verified APK**: `MaliPeanutGPT-0.10-fidelity-superresolution-debug.apk`
  - **Size**: `116,188,290` bytes
  - **SHA-256**: `C749186179D057B435A66C7E20566B1712D9E62BD9E503FD2C850E8889D66A40`
  - **`verify_apk.py`**: `PASS` (`153/153` profiles, `Generic host: True`)

---

## 1. Implemented Architecture

1. **TSR-B — Presentation Super Resolution & `1.0x` Bypass (`vka_present.c`)**:
   - Added `DM_VK_SR_MODE` (`0=OFF` default, `1=FSR 1 EASU+RCAS`, `2=SGSR 1 1-Pass`) and `DM_VK_SR_NATIVE` (`0=bypass at 1.0x` default).
   - `sr_bypass_native()` skips SR when `DM_RES_SCALE` is `1.0` (or unset) and the active crop is `>= 1280` wide, verified on device (`bypass=1`, `passes=0`, `vram=0KB`).
   - Preserved `0` CPU readbacks, `0` extra image copies (`copies=0`), persistent `NFRAME` descriptor/intermediate reuse, and automatic fallback to bilinear blit if pipeline creation fails.
2. **TSR-D — GPU/CPU/Memory Diagnostics (`vka_present.c`, `vk_android.h`, `nxlaunch.c`, `Native.java`)**:
   - Added `VkQueryPool` GPU timestamps (`sr_gpu_ms`) and CPU record timing (`sr_cpu_ms`), plus `[mali-diag] sr:` periodic logging and `Native.srStats()` live Quick Panel readout.
3. **TSR-E — Unified Super Resolution UI (`Prefs.java`, `GameActivity.java`, `GameSettings.java`, `SidePanel.java`)**:
   - Added a dedicated **Super Resolution** section in both **Game Settings** (`Resolution Scale 0.5x / 0.75x / 1.0x`, `Super Resolution OFF / FSR 1 / SGSR 1`, `Sharpening Strength 0–100%`) and **Quick Panel** (`SidePanel` live `OFF / FSR 1 / SGSR 1` + `Sharpening` slider).
   - Kept completely independent of **Frame Generation** (`OFF / LSFG / ZeroFG`), **BCn Decoder**, **BCn Alias**, and **ASTC 4x4**.

---

## 2. Gate Status

- **Gate A** (`FIDELITY_TSR_RESEARCH.md`): **PASS**
- **Gate B** (Standalone SR renders cleanly at `0.5x`, `0.75x`, `1.0x` bypass): **PASS**
- **Gate C** (Image quality): **PASS with documented limitation** — user confirmed `FSR 1` / `SGSR 1` is noticeably sharper than `OFF` (bilinear), while `0.5x` (`640x360`) loses base detail that spatial SR cannot fully recover, and FC27 2D HUD is baked into the game color target before `vka_present.c`.
- **Gate D** (GPU & memory overhead measured): **PASS** (`FSR 1`: `2.34–3.80 ms` GPU, `34,140 KB` VRAM, `2` passes; `SGSR 1`: `2.30–2.51 ms` GPU, `0 KB` VRAM, `1` pass).
- **Gate E** (Per-game settings & Quick Settings verified): **PASS**
- **Gate F** (FC27 benchmark): **PARTIAL** — `0.75x`, `0.5x`, and `1.0x` bypass verified on FC27 (`0` crashes); BOTW and Stray smoke tests on `0.10-fidelity-superresolution` were not re-run.
- **Gate G** (`FIDELITY_COMBINED_ARCHITECTURE.md`): **PASS**
