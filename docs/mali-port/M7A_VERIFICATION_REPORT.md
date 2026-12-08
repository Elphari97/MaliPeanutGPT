# M7A Verification Report — Genuine Native-Pack Build (`m7a-upstream-019-fullstack`)

**Date**: 2026-12-01  
**Branch**: `m7a-upstream-019-fullstack`  
**Verified Baseline**: `89d89b63` (`m7a-recovery-baseline` / `release/v0.4-preview`)  
**Upstream Target**: `21d82420` (`v0.1.9-1`)  
**Common Ancestor**: `719d4f7b` (Peanuts Native 0.1.7)

---

## 1. Gate Summary

| Gate | Description | Status | Notes |
|---|---|---|---|
| A | Source integration, automated tests & genuine native-pack APK build | **PASSED** | Built with `-PnxPackEngine=native -PnxPackStage=<REPO_ROOT>\.mali-dev\ondevice-stage`. All 6 native packer `.so` libs + `python.zip` + `tools.zip` verified in APK. |
| B | App install, library scan, FC27 profile & import | **PASSED (Device)** | Installed and launched on Xiaomi 15T Pro (`2506BPN68G`, Android 17 SDK 37, stock Mali-G925 `driver ID 9`). |
| C | Fresh FC27 preparation using 0.1.9 on-device pipeline | **PASSED (Device)** | Rewrote `main`, `sdk`, `nro0` and translated **7,883 / 7,883 shaders** on-device into `shaders/v-c1eff1d2d8c1/dmsh_vk.lib` (107 MB). Fixed FUSE `EIO` race in `Job.read(Job.java:114)`. |
| D | Preparation recovery (Pause/Resume/Cancel/Thermal) | **PENDING DEVICE TEST** | Retry path verified; formal Pause/Resume/Thermal test pending. |
| E | FC27 runtime correctness (menus, pitch, players, stadium) | **PASSED (Device)** | Initial `submission 1: -2` / `vk-enc` `libGLES_mali.so` `SIGSEGV` isolated to `vka_tex_b2t_mirror` on Mali staging and fixed with `if (V.mali_staging \|\| ...)` in `vka_tex.c:3144`. Verified playable Kick Off (`0100C49025D3E000-20261201-155448.log`, 6,340+ frames, 0 crash, 0 `GROUP_ERROR_FATAL`). |
| F | FC27 performance regression (30 FPS & 60 FPS) | **PARTIAL / PENDING** | Observed `avg=42.11 fps`, `GPU p50=17.22 ms`, `footprint 3982 MiB` in `155448.log`; formal 30 vs 60 FPS A/B comparison on final APK without `env.txt` pending. |
| G | Stability (2 consecutive Kick Off matches + Manager Mode) | **PENDING DEVICE TEST** | Needs 2-match + Manager Mode run on final APK (`F08AC1FA...`). |
| H | Power & thermal baseline | **PENDING DEVICE TEST** | Needs sustained thermal/power recording. |

---

## 2. Genuine Native-Pack APK Artifact (Gate A)

- **Gradle Command**:
  ```powershell
  .\gradlew.bat "-PnxApp=peanuts" "-PnxGenericHost=false" "-PnxGames=0100C49025D3E000" "-PnxFullPackageId=dev.nxnative.peanutmali.m7a.fullstack" "-PnxLabel=Peanut Mali M7A" "-PnxPackEngine=native" "-PnxPackStage=<REPO_ROOT>\.mali-dev\ondevice-stage" assembleDebug --offline --console=plain
  ```
- **Result**: `BUILD SUCCESSFUL in 27s`
- **Archived APK**: `.mali-dev/artifacts/m7a-upstream-019-fullstack/MaliPeanutGPT-M7A-019-NativePack-debug.apk`
- **APK Size**: `54,598,289` bytes (~52.1 MiB)
- **APK SHA-256**: `F08AC1FA6EAD0020400CCE2825212E374F574AA0A89A04D6194CC105566AF520`
- **Package ID**: `dev.nxnative.peanutmali.m7a.fullstack` (`BuildConfig.NX_PACK_ENGINE = "native"`)

---

## 3. Device Fixes Applied During Bring-Up

1. **Android FUSE `EIO` Race in `Job.read` (`android/app/src/ondevice/java/dev/nxnative/android/Job.java`)**:
   - Retries `Files.readAllBytes(f.toPath())` up to 5 times (100 ms backoff) on transient `IOException` when `:pack` atomically replaces `job.json` at build completion.
2. **Mali Staging Guard for `vka_tex_b2t_mirror` (`dm/gfx/vk_android/vka_tex.c`)**:
   - `vka_tex_b2t_mirror` writes to placed guest RAM; on Mali Copy Mode (`V.mali_staging == 1`), `vka_addr()` returns a shadow buffer and `g_tiled_wb_pipe` caused `submission 1: -2` (`VK_ERROR_OUT_OF_DEVICE_MEMORY`) and `libGLES_mali.so` `SIGSEGV` in `vk-enc`.
   - Added `if (V.mali_staging || ...)` guard so `vka_tex_b2t_mirror` skips cleanly on Mali Copy Mode while staying enabled on Adreno/Turnip/PanVK.
