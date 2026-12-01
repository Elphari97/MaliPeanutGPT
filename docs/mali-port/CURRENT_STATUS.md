# Current Status

- **Branch**: `m7a-upstream-019-fullstack` (`0.6-m8b-0b3r`)
- **M8B-0B3R Full Profile Restoration**: **Completed & Verified (`87/87` profiles)**
  - Fixed `android/app/build.gradle` and `scripts/mali_build.ps1` so full-profile generic-host builds (`libnxhost.so`, `87/87` `.profile.bin` + `.seed`, native packer) are mandatory by default unless `-PnxDevSingleGame=true` is explicitly passed; added `dm/tools/verify_apk.py` post-build APK verification and `BuildConfig.NX_PROFILE_COUNT` / `NX_MILESTONE` startup identity logging.
  - Archived & installed `MaliPeanutGPT-0.6-m8b-0b3r-debug.apk` (`94,793,798` B, SHA-256 `26851A1D...`) on Xiaomi 15T Pro (`dev.nxnative.peanutmali.m7a.fullstack`, `versionName=0.6-m8b-0b3r`).
- **M8B-0B3 Resolution Scale Recovery**: **Preserved (`1.0x / 0.75x / 0.5x`)**
  - `DM_VK_MALI_RS_COMPUTE=1` (`vka_draw.c`, `vka_tex.c`), `DM_VK_MALI_GW_ROW_OPT=1` (`M8B-1b`), `DM_VK_PUSH_DELTA=1` (`M8B-2`), `PowerMonitor` (`M8B-0A`), and `CpuAffinity` (`M8B-0C`) all preserved.
- **Baselines preserved**: `m7c-v0.5-preview-rc1` (`03dc1b16`), `m8b-integrated-v1` (`a7eb4248`), `m8b-0b3` (`b4635aff`), `m8b-0b3r-baseline` (`b4635aff`).
