# Current Status

- **Branch**: `m7a-upstream-019-fullstack` (`0.6-m8b-final` / v0.5 Preview RC2)
- **M8B Final Mali GPU Bandwidth & Barrier Optimization**: **Completed & Full-Match Verified (`58.72 FPS` gameplay, `12.31 ms` GPU p50, `15.26 ms` GPU p95, `5.95 W`, `101.3 mJ/frame`, `41.7°C` peak)**
  - `DM_VK_MALI_BAR_OPT=1` (`vka_exec.c`, `vka_draw.c`) eliminated **`90,914`** redundant post-pass full barriers (`bar_dedup`), cut full barriers per frame by **`-64.7%`** (`34 -> 12`), scoped transfer barriers to `TRANSFER_BIT`, and trimmed color-stage dependencies on depth-only passes.
  - `DM_VK_MALI_TBDR_OPT=1` (`vka_exec.c`, `vka_draw.c`) added safe lookahead `STORE_OP_DONT_CARE` (`0` hits on FC27's pass layout, `0` false positives).
  - Full-match A/B vs `M8B-1e` (both starting at `35.7°C`, Native `1.0x`, `Balanced`, unplugged): GPU busy `p50` `12.58 -> 12.31 ms`, `p95` **`18.47 -> 15.26 ms` (`-17.4%`)**, gameplay FPS `58.30 -> 58.72` (`1% low` `42.1 -> 43.5`), all-run FPS `55.18 -> 56.54`, peak battery temp `42.2 -> 41.7°C`, `0` crashes.
  - Archived & verified `MaliPeanutGPT-0.6-m8b-final-debug.apk` (`87/87` profiles, `libnxhost.so`, native packer, SHA-256 `D7E858110A9E3E74E9E7F6D5BCFA16ADC8BDDF2090D1E9969515DAE7BDC4F47D`).
- **M8B-1e Memory Traffic & Readback Optimization**: **Completed & Full-Match Verified (`58.99 FPS`, `5.93 W`, `100.5 mJ/frame` over `595s` at `1.0x`)**
  - `DM_DIRTY_CHUNK=1` (`nvn_dirty.c` 64-page `cgen` summary) + `DM_VK_MALI_HOST_CACHED=1` on `MALI_BACKEND_M6G` (`Prefs.java`) cut `gw_sync` by **`-90.4%`** (`38.7s -> 3.7s`), `gw_up` by **`-89.7%`** (`22.6s -> 2.3s`), `bytes_to_gpu` by **`-50.4%`**, `bytes_from_gpu` by **`-67.8%`**, CPU `recording` p50 to **`13.90 ms`**, and sustained **`58.99 FPS`** (`46.1` 1% low, `5.93 W`, `100.5 mJ/frame`, `0` crashes).
  - Archived & verified `MaliPeanutGPT-0.6-m8b-1e-debug.apk` (`87/87` profiles, `libnxhost.so`, native packer).
- **M8B-2b Stage Writes Optimization**: **Completed & Verified (`-23.3%` `stage_writes`)**
  - `DM_VK_MALI_SW_CACHE=1` (`vka_draw.c`, `vka_tex.c`, `vka_mem.c`) caches UBO/SSBO descriptors per submission (`65%` hit rate, `806,218 / 1,246,188`), reducing matched Kick Off `stage_writes` from `6.05 us` to **`4.64 us/draw`** (`-23.3%`) and `draw path` from `14.78 us` to **`12.26 us/draw`** (`-17.1%`) at native `1.0x` (`59.10 FPS` avg, `47.3` 1% low, `6.57 W`, `0` crashes).
  - Archived & installed `MaliPeanutGPT-0.6-m8b-2b-debug.apk` (`94,793,842` B, SHA-256 `735BF1D6...`, `87/87` profiles, `libnxhost.so`).
- **M8B-0B3R Full Profile Restoration**: **Completed & Verified (`87/87` profiles)**
  - Fixed `android/app/build.gradle` and `scripts/mali_build.ps1` so full-profile generic-host builds (`libnxhost.so`, `87/87` `.profile.bin` + `.seed`, native packer) are mandatory by default unless `-PnxDevSingleGame=true` is explicitly passed; added `dm/tools/verify_apk.py` post-build APK verification and `BuildConfig.NX_PROFILE_COUNT` / `NX_MILESTONE` startup identity logging.
  - Archived & installed `MaliPeanutGPT-0.6-m8b-0b3r-debug.apk` (`94,793,798` B, SHA-256 `26851A1D...`) on Xiaomi 15T Pro (`dev.nxnative.peanutmali.m7a.fullstack`, `versionName=0.6-m8b-0b3r`).
- **M8B-0B3 Resolution Scale Recovery**: **Preserved (`1.0x / 0.75x / 0.5x`)**
  - `DM_VK_MALI_RS_COMPUTE=1` (`vka_draw.c`, `vka_tex.c`), `DM_VK_MALI_GW_ROW_OPT=1` (`M8B-1b`), `DM_VK_PUSH_DELTA=1` (`M8B-2`), `PowerMonitor` (`M8B-0A`), and `CpuAffinity` (`M8B-0C`) all preserved.
- **Baselines preserved**: `m7c-v0.5-preview-rc1` (`03dc1b16`), `m8b-integrated-v1` (`a7eb4248`), `m8b-0b3` (`b4635aff`), `m8b-0b3r-baseline` (`b4635aff`).
