# M7C Verification Report — MaliPeanutGPT v0.5 Preview (FullStack)

- **Build Version**: `0.5-preview-rc1` (`MaliPeanutGPT v0.5 Preview — FullStack`)
- **Branch**: `m7a-upstream-019-fullstack`
- **Base Baseline**: `m7b-019-recovered-build` (`de2fa073`), checkpoint tag `m7c-baseline-checkpoint`
- **Upstream Base**: Peanut Native `0.1.9` (`v0.1.9-1` / `21d82420`)
- **Target Device**: Xiaomi 15T Pro (MediaTek Dimensity 9400+, ARM Mali-G925, stock system Vulkan driver)
- **Primary Title**: EA SPORTS FC 27 (`0100C49025D3E000`, v589824, shader cache `v-c1eff1d2d8c1`)

---

## 1. Source, Build & Packaging Verification (Observed)

| Check | Status | Evidence |
|---|---|---|
| M7C-1 Default backend policy (`Prefs.java`) | **PASSED (Source + Build)** | `defaultMaliBackend()` returns `M6G` (`2`) for FC27 (`0100C49025D3E000`) on `Mali-G925` (or empty `facts()`), `FlowState` (`1`) for other Mali GPUs/titles; `Basic Mali` (`0`) remains fallback; explicit user prefs preserved. |
| M7C-1 Startup config logging (`GameActivity.java`, `vka_dev.c`) | **PASSED (Source + Build)** | Logs `mali-config: title=... backend=... requestedFpsCap=...` and `[vk] mali-effective: staging=... robust=... readback_opt=... upload_opt=... arch_opt=... b2t_mirror=... enc=... worker=...` at startup. |
| M7C-2 Upstream 87-profile safeguard (`android/app/build.gradle`) | **PASSED (Build Test)** | Verified `-PnxApp=peanuts -PnxGames=0100C49025D3E000` fails Gradle configuration (`M7C-2 safeguard: nxGames is missing 86 upstream release-titles ...`) unless `-PnxDevSingleGame=true` is explicitly passed. Dynamically derives expected set from `peanuts/release-titles.txt`. |
| Python unit tests (`test_android_games.py`, `test_vk_android_abi.py`) | **PASSED** | `Ran 16 tests in 1.393s — OK (skipped=7)` (`test_every_supported_game_by_default`, `test_listed_games_have_what_the_build_reads`, `test_no_single_game_default`, ABI & dominance checks all `ok`). |
| RC1 APK build (`assembleDebug`) | **PASSED** | `BUILD SUCCESSFUL in 50s`. Artifact: `.mali-dev/artifacts/m7c-v0.5-preview-rc1/MaliPeanutGPT-v0.5-preview-rc1-debug.apk` (`94,758,650` bytes, SHA-256 `E5EE527B4EDBC9B6D0F22AF5BB66050CA7E420F9792A5D458B16BB1A142BBEE1`). |
| APK contents inspection | **PASSED** | `87` `.profile.bin` files in `assets/profiles/`, `3` pack assets in `assets/pack/`, `12` `arm64-v8a` `.so` libraries (`libnxhost.so`, `libnxpack.so`, `libdmsh_xlate.so`, `libpython3.14.so`, `libSPIRV-Tools-shared.so`, etc.). |
| ADB install on Xiaomi 15T Pro (`IJKJ6PBY55PZRWWW`) | **PASSED** | `adb install -r` -> `Performing Streamed Install / Success`. |

---

## 2. Device Runtime & Extended Verification Gates

| Gate | Description | Status | Notes |
|---|---|---|---|
| Baseline M7B Kick Off 60 FPS (`de2fa073`) | FC27 Kick Off, M6G default, no `env.txt` | **PASSED (M7B)** | `56.07 FPS avg`, `25.08 FPS 1% low`, `GPU p50/p95 12.58/16.83 ms`, `CPU recording 14.2 ms`, `7,883/7,883` shaders, `0` crashes (`0100C49025D3E000-20261201-161354.log`). |
| **Gate F** | Two consecutive FC27 Kick Off matches at native 60 FPS without crash (RC1 APK) | **PARTIAL (1 match / 30,900+ frames, thermal stop)** | Ran `0100C49025D3E000-20261201-163657.log` (~10 min, `30,900+` frames, `0` crashes, `0` `GROUP_ERROR_FATAL`, `[vk] mali-effective: staging=1 robust=1 readback_opt=1 upload_opt=1 arch_opt=1 b2t_mirror=0 enc=1 worker=1`). Stopped after 1 match because battery reached `43.6°C`. |
| **Gate G** | Manager Mode gameplay, menus, and transitions | **PENDING** | Needs on-device user test on `v0.5-preview-rc1`. |
| **Gate H** | Sustained thermal and power consumption measurements | **OBSERVED (Thermal Limit Reached)** | Idle `36.7°C` (`3801 mV`, `37%`) -> after ~10 min (`f30900`): `43.6°C` (`3757 mV`, `33%`, USB-connected). Observed thermal drift in `[vk] pace`: `GPU p50` rose `12.7 -> 14.6 ms`, big CPU `1900 -> 1500 MHz`, `headroom 0.28 -> 0.55`, steady FPS `56.0 -> 53.3 FPS`. |
| **Gate K** | Prepare pause/resume and interruption recovery | **PENDING** | Needs on-device user test on `v0.5-preview-rc1`. |
| Launch/Lifecycle | Cold/warm launch, repeated exit/relaunch, background/foreground, upgrade install | **PENDING** | Upgrade install succeeded via ADB; full lifecycle run pending user test. |

---

## 3. Honesty & Compatibility Scope

- All 87 upstream profiles are packaged and recognized in the launcher (`assets/profiles/`).
- Recognition and packaging do **not** imply all 87 games are gameplay-verified on Mali-G925 stock; only FC27 (`0100C49025D3E000`) has full runtime and gameplay verification on Xiaomi 15T Pro.
- Non-Mali / Adreno / Turnip code paths remain preserved (`vka_tex_b2t_mirror` and Mali paths are capability/env-gated).
