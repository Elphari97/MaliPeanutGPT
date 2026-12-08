# MaliPeanutGPT — Reproducible Build Guide

Verified on `2026-11-26` on Windows (`<REPO_ROOT>`).

## 1. Preserved Toolchain Versions

| Component | Verified Version / Path |
|---|---|
| Java (JDK) | OpenJDK `17.0.21.0.2` (`<USER_HOME>\.jdks\ms-17.0.21.0.2`) |
| Gradle Wrapper | `8.14.3` ([gradle-wrapper.properties](../../android/app/gradle/wrapper/gradle-wrapper.properties)) |
| Android Gradle Plugin | `8.13.2` ([build.gradle](../../android/app/build.gradle#L4)) |
| Android SDK | `compileSdk 36`, `targetSdk 35`, `minSdk 33` (`platforms\android-35`, `android-36`, `android-37.0`) |
| Build-Tools | `34.0.0`, `35.0.0`, `36.0.0` |
| Android NDK | `28.2.13676358` ([build.gradle](../../android/app/build.gradle#L310)) |
| CMake / Ninja | `3.22.1` (`<USER_HOME>\AppData\Local\Android\Sdk\cmake\3.22.1\bin\cmake.exe`, `ninja.exe`) |
| Python | `3.14.6` (`<USER_HOME>\AppData\Local\Programs\Python\Python314\python3.exe`) |
| Local SDK Config | [local.properties](../../android/app/local.properties) (`sdk.dir`, `ndk.dir`, `cmake.dir`, gitignored) |

### Toolchain Notes

- **No stale paths in active build scripts**: Audited all non-binary/non-`.pyc` files across `android/`, `dm/`, and `scripts/`. Zero runtime or Gradle/CMake files reference `peanuts-native-mali`. Only legacy docs ([PROJECT_CONTEXT.md](../archive/PROJECT_CONTEXT.md), [MALI_PLAN.md](../archive/MALI_PLAN.md)) and copied `__pycache__/*.pyc` bytecode carried old workspace paths.
- **Submodules & C++ dependencies**: Zero `.gitmodules` submodules. All vendored C/C++ dependencies (`bc_decoder`, `vulkan-headers`, `libvpx`, `dav1d`, `zstd`, `libadrenotools`, `peanuts/rt`) are in-tree. Optional `dm/third_party/pokopia-coop` is absent (`NX_COOP_VENDOR=0`, non-fatal).
- **Button icon font warning**: Python `fontTools` is not installed, so `:nxExtFont` logs a non-fatal warning (`nintendo_ext.ttf not made`); Switch button glyphs render as `'?'` in game text without failing the build.
- **Gradle cache & sandbox**: `gradlew.bat` reads/locks `<USER_HOME>\.gradle` (`wrapper/dists` and `caches/8.14.3`). Outside-workspace cache access is required for `--offline` builds.

## 2. Reproducible Build Commands

### Option A — PowerShell Wrapper (Recommended)

From `<REPO_ROOT>`:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\mali_build.ps1
```

Defaults: `-Games 0100C49025D3E000 -PackEngine fake -Variant debug` (offline). The wrapper builds, verifies `local.properties`, hashes the APK, inspects `aapt2` / `apksigner`, and archives the APK + `.sha256` + `.info.txt` into `.mali-dev\artifacts\`.

### Option B — Direct Gradle Command

```powershell
$env:JAVA_HOME = "<USER_HOME>\.jdks\ms-17.0.21.0.2"
$env:PATH = "$env:JAVA_HOME\bin;$env:PATH"
Set-Location <REPO_ROOT>\android\app
.\gradlew.bat -PnxGames=0100C49025D3E000 -PnxPackEngine=fake assembleDebug --offline --console=plain
```

Note on `-PnxGames`: EA SPORTS FC 27 (`0100C49025D3E000`) lacks `readiness.tsv`, so it is not included in `gradle.properties` `nxGames` and must always be passed explicitly with `-PnxGames=0100C49025D3E000`.

### Option C — Standalone Native Host (`libnxhost.so` only)

For quick C/C++ compile verification outside Gradle:

```powershell
& "<USER_HOME>\AppData\Local\Android\Sdk\cmake\3.22.1\bin\cmake.exe" `
  -S <REPO_ROOT>\android\host `
  -B <REPO_ROOT>\.mali-dev\build-host `
  -G Ninja `
  -DCMAKE_TOOLCHAIN_FILE="<USER_HOME>\AppData\Local\Android\Sdk\ndk\28.2.13676358\build\cmake\android.toolchain.cmake" `
  -DANDROID_ABI=arm64-v8a `
  -DANDROID_PLATFORM=33 `
  -DGAME=0100C49025D3E000
& "<USER_HOME>\AppData\Local\Android\Sdk\cmake\3.22.1\bin\cmake.exe" --build <REPO_ROOT>\.mali-dev\build-host
```

## 3. Baseline Build Output & Signing Details (Phase 02)

- **Gradle APK Output**: `<REPO_ROOT>\android\app\build\outputs\apk\debug\nxnative-debug.apk`
- **Archived Artifact**: `.mali-dev\artifacts\peanut-mali-gpt-0100C49025D3E000-baseline-3d42b0e-dirty-debug.apk` (with `.sha256` and `.info.txt` metadata files)
- **Source Commit**: `3d42b0ef5983` (`mali-port-dev`, `+dirty` during build before Phase 02 commit)
- **Package ID (`applicationId`)**: `dev.nxnative.peanutmali.gpt` (`Peanut Mali GPT`)
- **Version**: `versionCode=1`, `versionName=0.1-bringup`, `minSdk=33`, `targetSdk=35`, `compileSdk=36`
- **Size**: `17,063,894` bytes
- **APK SHA-256**: `8847425A410D2E1B2B37FD74858124EBB63FF71F498AA3A143E98E5CFCBD7F7A`
- **Signing Configuration**: Android Debug Keystore (`debug` build type in `build.gradle`):
  - Subject DN: `C=US, O=Android, CN=Android Debug`
  - Certificate SHA-256: `af3f1f346201c66db8c5fe7b22115a6707e8f3926a7f1a870ee8b0b0b8aceb4e`
  - Certificate SHA-1: `12aa3f7cf40cbbaf6d3f999011afda18bebce79f`
- **Packaged Native Libraries (`lib/arm64-v8a/`)**:
  - `libnxhost_0100C49025D3E000.so` (`13,331,352` B)
  - `libnxlaunch_0100C49025D3E000.so` (`50,808` B)
  - `libnxadreno.so` (`339,480` B)
  - `libhook_impl.so` (`277,016` B)
  - `libmain_hook.so` (`4,480` B)

## 4. Pre-Install Safety Checklist (Xiaomi 15T Pro)

Before installing any build over ADB:

1. **Check installed packages**:
   ```powershell
   adb shell pm list packages -f | Select-String -Pattern "nxnative|peanut|banana"
   ```
   `dev.nxnative.peanutmali.gpt` uses a distinct package ID from `dev.nxnative.peanutmali`, `dev.nxnative.android`, and `dev.bananative.android`, so it installs **side-by-side** without touching other apps' saves or packs.
2. **Check signing compatibility** (if `dev.nxnative.peanutmali.gpt` is already installed):
   ```powershell
   adb shell dumpsys package dev.nxnative.peanutmali.gpt | Select-String -Pattern "signatures|signing|versionCode"
   ```
   Only use `adb install -r` if the installed `dev.nxnative.peanutmali.gpt` was signed with the same debug certificate (`af3f1f34...`). Never uninstall or `pm clear` without explicit user approval.
3. **Preserve saves and prepared packs**:
   - External app data for `dev.nxnative.peanutmali.gpt` lives under `/sdcard/Android/data/dev.nxnative.peanutmali.gpt/files/`.
   - Shared game dumps/packs/saves outside app storage (e.g. `/sdcard/Switch2/` or `/sdcard/SW2/`) remain untouched as long as we never overwrite or delete them.
4. **Mandatory Full Game Profile & Package Identity Rule (Permanent Rule)**:
   - Every diagnostic/unified/production APK build MUST pass:
     - `"-PnxFullPackageId=dev.nxnative.peanutmali.m9b4.test"` (never rely on Gradle's default `dev.nxnative.peanutmali.gpt`!)
     - `"-PnxGenericHost=true"` without `-PnxDevSingleGame=true` (`153/153` profiles from `peanuts/release-titles.txt`)
     - `"-PnxPackEngine=fake"` (or `native` for full pack builds)
   - Use `scripts\mali_diag_install.ps1` (or manually verify `aapt2 dump badging`, `apksigner verify --print-certs` against `.mali-dev/artifacts/MaliPeanutGPT-0.12-h2a-validated-debug.apk`, and `python dm/tools/verify_apk.py <apk_path> --pack-engine <fake|native>`).
   - Always install with `adb install -r` (never `adb uninstall` or `pm clear`) so `vk_pipelines-fp0.bin`, user-created profiles, saves, and preferences are preserved.
