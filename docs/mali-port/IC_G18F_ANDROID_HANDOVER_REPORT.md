# IC-G18F Android handover report

On 2026-12-06, the existing Gemini Android build passed static APK verification, installed as a separate package, and opened its main activity on a Xiaomi 15T Pro. IC-G19 remains locked under [ADR-008 and ADR-010](DECISIONS.md).

## Recovered build

- Isolated Eden source `D:\eden-ic-g18f-android\src` is pinned at `4ddefde5e1735304c7143d27d87f715709b88aa7`. The working tree contains ten existing Android build and instrumentation changes.
- `android_build.log` records `assembleMainlineRelWithDebInfo` succeeding at 19:05:36 +07:00 in 2m 33s, with 23 of 47 tasks up to date. The newer `gradle-home/daemon/8.13/daemon-25476.out.log` records success at 19:12:40 +07:00 in 45s, with 30 of 47 tasks up to date. The APK was written at 19:12:39 +07:00.
- No active Gradle, Ninja, CMake, Clang, or Java build process was observed. Gradle 8.13 caches, the CPM cache, and the active ARM64 CMake/Ninja directory `app/.cxx/RelWithDebInfo/6n282o5m/arm64-v8a` were present. The active Ninja log was updated at 19:12:25 +07:00 and its dependency database was 6,976,308 bytes. Verification required no rebuild.
- The filesystem logs identify the completed Gradle runs and the latest output. They do not associate either daemon with Gemini's task label `task-824`.

## APK verification

| Check | Result |
|---|---|
| Artifact relative to the isolated source root | `src/android/app/build/outputs/apk/mainline/relWithDebInfo/app-mainline-relWithDebInfo.apk` |
| Size | 52,013,287 bytes |
| APK SHA-256 | `9B1C26C82C1620BFA69998BB069FE633203A3F6389A69124A91F059978356B50` |
| Application label | Eden IC-G18F Research |
| Package | `dev.eden.icg18f.research` |
| Version name and code | `4ddefde-relWithDebInfo`, `34495273` |
| SDK and ABI | Minimum 33, target 36, `arm64-v8a` |
| APK signature | v2 valid, one Android Debug signer |
| ZIP alignment | `zipalign -c -P 16 4` passed |
| Manifest authorities | `dev.eden.icg18f.research.user`, `dev.eden.icg18f.research.provider`, `dev.eden.icg18f.research.androidx-startup` |
| Packaged engine | `lib/arm64-v8a/libyuzu-android.so` matched the staged Gradle library, SHA-256 `C38C900BE99603691AEF374689A073B8752669ABF9B9B40AC11572DB77F91FC2` |

The packaged engine contains the full pinned Git revision and the `IC_G18F_TRACE_DIR`, `ic_g18f_trace`, `trace.jsonl`, `reg_0x544`, and `reg_0x650` strings. The Ninja log records builds of `arm_nce.cpp.o` and `arm_nce.s.o`. Eden defaults to NCE on a build with `HAS_NCE` and requires Fastmem and a 39-bit guest address space to enable it at runtime.

## Isolated installation

ADB detected the authorized Xiaomi 15T Pro, model `2506BPN68G`, device `klimt`. The first install returned `INSTALL_FAILED_USER_RESTRICTED`. After the Project Owner enabled USB installation, a fresh install for Android user 0 succeeded. The APK package was absent before installation and its authority names were available. The installed `base.apk` matched the verified SHA-256. Android reported `arm64-v8a`, version code `34495273`, and the three research authorities.

| Package | UID before | UID after |
|---|---:|---:|
| `dev.eden.eden_emulator.nightly` | 10562 | 10562 |
| `dev.nxnative.peanutmali.m7a.fullstack` | 10553 | 10553 |
| `dev.nxnative.peanutmali.m9b4.test` | 10564 | 10564 |
| `dev.eden.icg18f.research` | Absent | 10567 |

The research app opened `org.yuzu.yuzu_emu.ui.main.MainActivity` and wrote app-local `log/eden_log.txt`. The app launched without replacing an existing package. Existing app data and the MaliPeanutGPT game profiles were outside the installation operation.

## Trace export

The Android source resolves the default trace directory at `/sdcard/Android/data/dev.eden.icg18f.research/files/ic_g18f_trace`. It stops emitting new trace records when the combined candidate threshold or the JSONL byte limit sets the capture-done flag. The Android frontend has no automatic gameplay timeout or consumer that stops emulation at that flag. A host-side ADB monitor enforces the session limits and checks startup Build IDs. See the [capture report](IC_G18F_ANDROID_CAPTURE_REPORT.md) and [evidence matrix](IC_G18F_EVIDENCE_MATRIX.md).
