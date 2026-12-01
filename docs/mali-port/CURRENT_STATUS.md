# Current Status

- **Branch**: `m7a-upstream-019-fullstack` (`0.6-m8b-1c`)
- **M8B-1c Deep GPU-Write Upload Optimization**: **Completed & Full-Match Verified (`58.18 FPS` sustained at `1.0x`)**
  - `DM_VK_MALI_GW_ROW_OPT2=1` (`vka_tex.c`: `gw_content_slice()`, `upload_rows_tracked_ovr()`, `tbuf_rows_copy_ovr()`) raised `gw_row_opt` hits from `2,413` to **`90,545` (`84.1%`, `573.8 GB` saved)**, cut `gw_up` by **`-75.5%`** (`79.0s -> 19.4s`), cut CPU `recording` p50 from `17.40 ms` to **`15.40 ms`**, and lifted full-match (`595s`) Native `1.0x` FPS from `54.74` to **`58.18 FPS`** (`46.5` 1% low, `Balanced` `cpu0..6`, `6.36 W`, `0` crashes).
  - Archived & installed `MaliPeanutGPT-0.6-m8b-1c-debug.apk` (`94,793,922` B, SHA-256 `A943C72E...`, `87/87` profiles, `libnxhost.so`).
- **M8B-2b Stage Writes Optimization**: **Completed & Verified (`-23.3%` `stage_writes`)**
  - `DM_VK_MALI_SW_CACHE=1` (`vka_draw.c`, `vka_tex.c`, `vka_mem.c`) caches UBO/SSBO descriptors per submission (`65%` hit rate, `806,218 / 1,246,188`), reducing matched Kick Off `stage_writes` from `6.05 us` to **`4.64 us/draw`** (`-23.3%`) and `draw path` from `14.78 us` to **`12.26 us/draw`** (`-17.1%`) at native `1.0x` (`59.10 FPS` avg, `47.3` 1% low, `6.57 W`, `0` crashes).
  - Archived & installed `MaliPeanutGPT-0.6-m8b-2b-debug.apk` (`94,793,842` B, SHA-256 `735BF1D6...`, `87/87` profiles, `libnxhost.so`).
- **M8B-0B3R Full Profile Restoration**: **Completed & Verified (`87/87` profiles)**
  - Fixed `android/app/build.gradle` and `scripts/mali_build.ps1` so full-profile generic-host builds (`libnxhost.so`, `87/87` `.profile.bin` + `.seed`, native packer) are mandatory by default unless `-PnxDevSingleGame=true` is explicitly passed; added `dm/tools/verify_apk.py` post-build APK verification and `BuildConfig.NX_PROFILE_COUNT` / `NX_MILESTONE` startup identity logging.
  - Archived & installed `MaliPeanutGPT-0.6-m8b-0b3r-debug.apk` (`94,793,798` B, SHA-256 `26851A1D...`) on Xiaomi 15T Pro (`dev.nxnative.peanutmali.m7a.fullstack`, `versionName=0.6-m8b-0b3r`).
- **M8B-0B3 Resolution Scale Recovery**: **Preserved (`1.0x / 0.75x / 0.5x`)**
  - `DM_VK_MALI_RS_COMPUTE=1` (`vka_draw.c`, `vka_tex.c`), `DM_VK_MALI_GW_ROW_OPT=1` (`M8B-1b`), `DM_VK_PUSH_DELTA=1` (`M8B-2`), `PowerMonitor` (`M8B-0A`), and `CpuAffinity` (`M8B-0C`) all preserved.
- **Baselines preserved**: `m7c-v0.5-preview-rc1` (`03dc1b16`), `m8b-integrated-v1` (`a7eb4248`), `m8b-0b3` (`b4635aff`), `m8b-0b3r-baseline` (`b4635aff`).
