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
| A | Source integration, automated tests & genuine native-pack APK build | **PASSED** | Built with `-PnxPackEngine=native -PnxPackStage=D:\malipeanutgpt\.mali-dev\ondevice-stage`. All 6 native packer `.so` libs + `python.zip` + `tools.zip` verified in APK. |
| B | App install, library scan, FC27 profile & import | **PENDING DEVICE TEST** | No ADB device attached (`adb devices` empty). |
| C | Fresh FC27 preparation using 0.1.9 on-device pipeline | **PENDING DEVICE TEST** | No ADB device attached. |
| D | Preparation recovery (Pause/Resume/Cancel/Thermal) | **PENDING DEVICE TEST** | No ADB device attached. |
| E | FC27 runtime correctness (menus, pitch, players, stadium) | **PENDING DEVICE TEST** | No ADB device attached. |
| F | FC27 performance regression (30 FPS & 60 FPS) | **PENDING DEVICE TEST** | No ADB device attached. |
| G | Stability (2 consecutive Kick Off matches + Manager Mode) | **PENDING DEVICE TEST** | No ADB device attached. |
| H | Power & thermal baseline | **PENDING DEVICE TEST** | No ADB device attached. |

---

## 2. Genuine Native-Pack APK Artifact (Gate A)

- **Gradle Command**:
  ```powershell
  .\gradlew.bat "-PnxApp=peanuts" "-PnxGenericHost=false" "-PnxGames=0100C49025D3E000" "-PnxFullPackageId=dev.nxnative.peanutmali.m7a.fullstack" "-PnxLabel=Peanut Mali M7A" "-PnxPackEngine=native" "-PnxPackStage=D:\malipeanutgpt\.mali-dev\ondevice-stage" assembleDebug --offline --console=plain
  ```
- **Result**: `BUILD SUCCESSFUL in 32s`
- **Archived APK**: `.mali-dev/artifacts/m7a-upstream-019-fullstack/MaliPeanutGPT-M7A-019-NativePack-debug.apk`
- **APK Size**: `39,713,973` bytes (~37.9 MiB)
- **APK SHA-256**: `FD2724F60D09A143605955AE806EF6B1E18A33F2D3739572DFC086B5B1C92E64`
- **Package ID**: `dev.nxnative.peanutmali.m7a.fullstack` (`BuildConfig.NX_PACK_ENGINE = "native"`)
- **Packaged Native Libraries (`lib/arm64-v8a/`)**:
  - `libnxhost_0100C49025D3E000.so` (`13,455,808` bytes)
  - `libnxlaunch_0100C49025D3E000.so` (`52,472` bytes)
  - `libnximport.so` (`220,080` bytes)
  - `libnxadreno.so` (`339,480` bytes)
  - `libhook_impl.so` (`277,016` bytes)
  - `libmain_hook.so` (`4,480` bytes)
  - `libpython3.14.so` (`5,821,368` bytes)
  - `libdmsh_xlate.so` (`4,423,296` bytes)
  - `libSPIRV-Tools-shared.so` (`2,752,776` bytes)
  - `libzbicdec.so` (`89,072` bytes)
  - `libnxpack.so` (`14,848` bytes)
  - `libcra.so` (`4,064` bytes)
- **Packaged On-Device Assets (`assets/pack/`)**:
  - `python.zip` (`5,655,773` bytes — includes `nxpack_worker`, `_nxaes`, `_nxyaz0`, `capstone`, `lz4`)
  - `tools.zip` (`2,671,050` bytes)
  - `version.txt` (`17` bytes)
- *Previous fake-packer APK* archived separately as `MaliPeanutGPT-M7A-019-FakePack-NONFUNCTIONAL-debug.apk` (non-functional preparation test artifact).

---

## 3. Automated Test Results

- **`dmsh_chain.py --check`**: Exited `0`.
- **`prepare_pc_translator.py` (with `.NET SDK 10.0.114`)**: Exited `0` (`xlate_source = d8620367e2650772`).
- **`xlate_tree.py --check-lib`**: Exited `0` (`tree b7dd533fc98c15bc`).
- **Peanuts & Android Suite** (`test_build_queue.py`, `test_build_reuse.py`, `test_first_import.py`, `test_reimport.py`, `test_keys_check.py`, `test_shader_upgrade.py`, `test_shader_reuse.py`, `test_android_games.py`, `test_vk_android_abi.py`):
  - **177 tests run: `OK (skipped=26)`** (skipped tests require JDK on PATH, C compiler on Windows PATH, or `spirv-val` on PATH).
- **`test_vk_android_upgrade.py` + `test_peanuts_build.py`**:
  - 24 passed, 11 skipped (`spirv-as` not on PATH), 2 expected environment/compatibility errors:
    - `test_hops_reach_this_tree`: `vk_android_upgrade.NoPath: no upgrade from version c679ddfbc5db to c1eff1d2d8c1 (stops at 327c6383b614)` (confirms 0.1.7 shader libraries require rebuild).
    - `test_cluster_warning`: `os.statvfs` missing on Windows.

---

## 4. Device Test Instructions (For User — Xiaomi 15T Pro)

1. Install the genuine native-pack APK side-by-side (does not overwrite `dev.nxnative.peanutmali.gpt`):
   ```powershell
   adb install -r "D:\malipeanutgpt\.mali-dev\artifacts\m7a-upstream-019-fullstack\MaliPeanutGPT-M7A-019-NativePack-debug.apk"
   ```
2. Open **Peanut Mali M7A**, select FC27 (`0100C49025D3E000`), and run **Prepare** directly on-device (produces fresh `c1eff1d2d8c1` shader library).
3. Capture logs while launching FC27 (30 FPS and 60 FPS):
   ```powershell
   adb logcat -s nxhost:V > "0100C49025D3E000-m7a-nativepack.log"
   ```
