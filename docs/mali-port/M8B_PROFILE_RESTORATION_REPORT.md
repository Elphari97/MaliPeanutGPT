# M8B-0B3R — Full Game Profile Restoration Report

- **Milestone**: `M8B-0B3R` (`0.6-m8b-0b3r`, safety baseline `m8b-0b3r-baseline` at `b4635aff`)
- **Branch**: `m7a-upstream-019-fullstack`
- **Target Device**: Xiaomi 15T Pro (Dimensity 9400+, ARM Mali-G925 stock Vulkan driver)
- **Archived Full-Profile APK**: `<REPO_ROOT>\.mali-dev\artifacts\MaliPeanutGPT-0.6-m8b-0b3r-debug.apk`
  - **Size**: `94,793,798` bytes
  - **SHA-256**: `26851A1DD09F83F934FD1B018C3342F85AA30101CF675ACAE363E414FF8B56D0`
  - **Package Identity**: `dev.nxnative.peanutmali.m7a.fullstack` (`versionName=0.6-m8b-0b3r`, `versionCode=1`)
  - **Verification JSON**: `<REPO_ROOT>\.mali-dev\artifacts\MaliPeanutGPT-0.6-m8b-0b3r-debug.apk.verify.json`

---

## 1. Root Cause of Missing Game Profiles

Inspection of `MaliPeanutGPT-0.6-m8b-0b3-debug.apk` (`39,730,365` bytes, SHA-256 `827F41F4...`) vs `MaliPeanutGPT-v0.5-preview-rc1-debug.apk` (`94,758,650` bytes, SHA-256 `E5EE527B...`) confirmed:

1. **`android/app/build.gradle` Loophole**:
   - `nxGenericHost` defaulted to `'false'` whenever `-PnxApp=peanuts` was omitted.
   - The `M7C-2` profile safeguard only ran inside `if ((nxRelease || nxApp == 'peanuts') && !nxDevSingleGame)`, so builds invoked with `-PnxGames=0100C49025D3E000` without `-PnxApp=peanuts` silently bypassed the 87-title check and built a per-title host (`libnxhost_0100C49025D3E000.so` / `libnxlaunch_0100C49025D3E000.so`) with `0` `.profile.bin` assets.
2. **`scripts/mali_build.ps1` Single-Game Default**:
   - `mali_build.ps1` defaulted `$Games = '0100C49025D3E000'` and `$PackEngine = 'fake'`, and did not pass `-PnxApp=peanuts` or `-PnxGenericHost=true`.

The source tree (`dm/games/`, `peanuts/release-titles.txt`, `android/app/gradle.properties`) still contained all 87 upstream `0.1.9` game profiles; the loss was purely in build configuration and APK packaging.

---

## 2. Permanent Full-Profile Build Safeguards Implemented

1. **`android/app/build.gradle`**:
   - Defaults `nxGenericHost` to `'true'` whenever `peanuts/release-titles.txt` is present.
   - Enforces full-profile inventory validation against `peanuts/release-titles.txt` (derived dynamically, not hardcoded) on **all** builds unless `-PnxDevSingleGame=true` is explicitly passed (and forbids `-PnxDevSingleGame=true` on release/live builds).
   - Verifies every `nxGames` entry has `dm/games/<id>/game.tsv` and `dm/games/<id>/shader_map.tsv`.
   - Verifies in `nxGenericProfiles` `doLast` that every title produced a non-empty `<id>.profile.bin` and `<id>.seed` in `assets/profiles/`.
   - Embeds `BuildConfig.NX_PROFILE_COUNT` and `BuildConfig.NX_MILESTONE` for startup log verification (`GameActivity.java`).
2. **`dm/tools/verify_apk.py`**:
   - Post-build APK verifier checking `libnxhost.so` / `libnxlaunch.so` (and rejecting `libnxhost_<id>.so` in full mode), native packer libraries (`libpython3.14.so`, `libnxpack.so`, `libzbicdec.so`, `libcra.so`, `libdmsh_xlate.so`, `libSPIRV-Tools-shared.so`) and `assets/pack/{python.zip,tools.zip,version.txt}`, exact set equality of `assets/profiles/<id>.profile.bin` and `.seed` against `peanuts/release-titles.txt`, non-empty `.profile.bin` sizes, SHA-256, and `aapt2` badging.
   - Confirmed negative test: fails on `MaliPeanutGPT-0.6-m8b-0b3-debug.apk` (`0/87` profiles); passes on `MaliPeanutGPT-v0.5-preview-rc1-debug.apk` and `MaliPeanutGPT-0.6-m8b-0b3r-debug.apk` (`87/87` profiles).
3. **`scripts/mali_build.ps1`**:
   - Defaults to full-profile mode (`-PnxApp=peanuts -PnxGenericHost=true`, all 87 titles from `gradle.properties`, `-PackEngine native`, `-PackStage .mali-dev\ondevice-stage`) and runs `dm/tools/verify_apk.py` automatically.
   - Single-game diagnostic builds require explicit `-SingleGameDev`, archive separately under `.mali-dev\artifacts\single-game-diag\`, and are clearly labeled `fc27-only-diag`.

---

## 3. Verification & Test Results

- **Full-Profile APK Verification (`verify_apk.py`)**:
  - `Generic host: True` (`lib/arm64-v8a/libnxhost.so`, `lib/arm64-v8a/libnxlaunch.so`)
  - `Native packer`: all 6 `.so` libraries + `python.zip`, `tools.zip`, `version.txt` present and non-empty
  - `Profiles`: **`87/87`** `.profile.bin` (all non-empty) and **`87/87`** `.seed` matching `peanuts/release-titles.txt`
- **Gradle Safeguard Negative Test**:
  - `.\gradlew.bat -PnxGames=0100C49025D3E000 help --offline` failed as expected (`EXIT=1`, `Full-profile safeguard: nxGames (1) is missing 86 of 87 upstream release-titles`).
- **Python Unit Tests**:
  - `test_android_games.py`: **3 passed, 0 failed, 0 skipped**
  - `test_vk_android_abi.py`: **6 passed, 0 failed, 7 skipped** (`no C compiler`, `SPIRV-Tools not installed`)
  - `test_docs.py`: **9 passed, 2 failed, 0 skipped** (pre-existing upstream failures: `test_relative_links_and_anchors_resolve` on 38 upstream `docs/banana-native-README*` / `docs/players/*` links, and `test_index_is_current` on `docs/agents/game-patches.md`)
- **Device Installation (`Xiaomi 15T Pro`, `IJKJ6PBY55PZRWWW`)**:
  - Installed `<REPO_ROOT>\.mali-dev\artifacts\MaliPeanutGPT-0.6-m8b-0b3r-debug.apk` (`Performing Streamed Install` -> `Success`).
  - Verified `dumpsys package dev.nxnative.peanutmali.m7a.fullstack`: `versionName=0.6-m8b-0b3r`, `versionCode=1`, `lastUpdateTime=2026-12-01 20:04:33` (app data and user settings preserved).
  - Note: Profile restoration confirms all 87 upstream `0.1.9` profiles and generic host are packaged and discoverable; it does **not** claim all 87 games are playable on Mali without per-title compatibility testing.
