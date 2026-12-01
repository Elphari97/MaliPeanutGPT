# M7A Verification Report — Clean Restart (`m7a-upstream-019-fullstack`)

**Date**: 2026-12-01  
**Branch**: `m7a-upstream-019-fullstack`  
**Verified Baseline**: `89d89b63` (`m7a-recovery-baseline` / `release/v0.4-preview`)  
**Upstream Target**: `21d82420` (`v0.1.9-1`)  
**Common Ancestor**: `719d4f7b` (Peanuts Native 0.1.7)

---

## 1. Gate Summary

| Gate | Description | Status | Notes |
|---|---|---|---|
| A | Source integration, automated tests & clean APK build | **PASSED (with build-env limitation)** | Native `libnxhost.so` & APK built cleanly; 177 Python/wiring tests passed (`OK`, 26 skipped). **Limitation**: Built with `-PnxPackEngine=fake` because `.NET 10 SDK` is not installed on this host to build `nxPackStage` (`libdmsh_xlate.so`). |
| B | App install, library scan, FC27 profile & import | **PENDING DEVICE TEST** | No ADB device attached (`adb devices` empty). |
| C | Fresh FC27 preparation using 0.1.9 pipeline | **PENDING DEVICE TEST** | Requires either `.NET 10` runtime on Windows for desktop `peanuts_build.py` or `.NET 10 SDK` + `android/ondevice/build.sh` for `-PnxPackEngine=native`. |
| D | Preparation recovery (Pause/Resume/Cancel/Thermal) | **PENDING DEVICE TEST** | No ADB device attached. |
| E | FC27 runtime correctness (menus, pitch, players, stadium) | **PENDING DEVICE TEST** | No ADB device attached. |
| F | FC27 performance regression (30 FPS & 60 FPS) | **PENDING DEVICE TEST** | No ADB device attached. |
| G | Stability (2 consecutive Kick Off matches + Manager Mode) | **PENDING DEVICE TEST** | No ADB device attached. |
| H | Power & thermal baseline | **PENDING DEVICE TEST** | No ADB device attached. |

---

## 2. Build & Artifact Verification (Gate A)

- **Gradle Command**:
  ```powershell
  .\gradlew.bat "-PnxApp=peanuts" "-PnxGenericHost=false" "-PnxGames=0100C49025D3E000" "-PnxFullPackageId=dev.nxnative.peanutmali.m7a.fullstack" "-PnxLabel=Peanut Mali M7A" "-PnxPackEngine=fake" assembleDebug --offline --console=plain
  ```
- **Result**: `BUILD SUCCESSFUL in 2m 13s`
- **Archived APK**: `.mali-dev/artifacts/m7a-upstream-019-fullstack/MaliPeanutGPT-M7A-019-FullStack-debug.apk`
- **APK Size**: `18,226,139` bytes
- **APK SHA-256**: `9D6F48993B276C7E75E6E1CDA25D8FE2AA5C891C093372607184BFF6ECCE48AB`
- **Package ID**: `dev.nxnative.peanutmali.m7a.fullstack` (isolated from `dev.nxnative.peanutmali.gpt`)
- **Packaged Native Libraries (`lib/arm64-v8a/`)**:
  - `libnxhost_0100C49025D3E000.so` (`13,455,808` bytes)
  - `libnxlaunch_0100C49025D3E000.so` (`52,472` bytes)
  - `libnximport.so` (`220,080` bytes)
  - `libnxadreno.so` (`339,480` bytes)
  - `libhook_impl.so` (`277,016` bytes)
  - `libmain_hook.so` (`4,480` bytes)
- **Standalone Native CMake Check (`android/host`)**:
  - Built `libnxhost.so` (`GAME=0100C49025D3E000`) with NDK `28.2.13676358` (`[65/68] Linking CXX shared library libnxhost.so`, exit code 0).

---

## 3. Automated Test Results

- **`dmsh_chain.py --check`**: Exited 0.
- **Combined 0.1.9 Preparation, Shader Upgrade, Importer, and ABI Suite** (`test_build_queue.py`, `test_build_reuse.py`, `test_first_import.py`, `test_reimport.py`, `test_keys_check.py`, `test_shader_upgrade.py`, `test_shader_reuse.py`, `test_android_games.py`, `test_vk_android_abi.py`):
  - **177 tests run: `OK (skipped=26)`** (skipped tests require JDK on PATH, C compiler on Windows PATH, or `spirv-val` on PATH).
- **`dm/tools/tests/test_docs.py`**:
  - 9/11 passed; 2 pre-existing upstream failures (`test_relative_links_and_anchors_resolve` on 38 upstream `docs/banana-native-README.md` / `docs/players/*` links, and `test_index_is_current` for `docs/agents/game-patches.md`). All `docs/mali-port/` links and `AGENTS.md` checks passed.
- **Desktop Translator Execution Check (`prepare_pc_translator.py`)**:
  - **FAILED** with exit code `2147516566` (`FrameworkMissingFailure` — `.NET 10` runtime / `.NET SDK 10.0.114` not installed on Windows; only .NET 8.0.15 and 9.0.16 present).

---

## 4. Device Test Instructions (For User — Xiaomi 15T Pro)

1. Install the isolated APK side-by-side (does not overwrite `dev.nxnative.peanutmali.gpt`):
   ```powershell
   adb install -r "D:\malipeanutgpt\.mali-dev\artifacts\m7a-upstream-019-fullstack\MaliPeanutGPT-M7A-019-FullStack-debug.apk"
   ```
2. Because this debug APK uses `-PnxPackEngine=fake` (no `.NET 10 SDK` on this PC to build `nxPackStage`), prepare a fresh FC27 pack on desktop after installing `.NET 10` runtime (or build `nxPackStage` with `.NET 10 SDK` in WSL/Linux and rebuild with `-PnxPackEngine=native`), then push to `/sdcard/Peanut Roms/`.
3. Capture logs while launching FC27:
   ```powershell
   adb logcat -s nxhost:V > "0100C49025D3E000-m7a-fullstack.log"
   ```
