# Next Task — Milestone 1 (Reproduce APK Build & Device Baseline)

Do not modify the Vulkan renderer until Milestone 1 baseline evidence is captured and verified.

## Goal

Reproduce a clean APK build of `Peanut Mali GPT` (`dev.nxnative.peanutmali.gpt`) from `mali-port-dev`, record its SHA-256 checksum, deploy it to Xiaomi 15T Pro (no root), and capture actual device logs, Readiness facts, and visual symptoms for EA SPORTS FC 27 (`0100C49025D3E000`).

## Checklist

1. **Build `Peanut Mali GPT` APK** from `D:\malipeanutgpt\android\app`:
   - Target game: `-PnxGames=0100C49025D3E000` (with `-PnxPackEngine=fake` if packs are built on PC, or `-PnxPackStage=...` if on-device packing is needed).
   - Handle Gradle/Android user-home paths cleanly (use local `.gradle-local` / `.android-local` or approved unsandboxed Gradle build).
   - Record output APK path and SHA-256 checksum in [BASELINE.md](BASELINE.md).
2. **Preserve Existing Device State**:
   - Do not overwrite or delete existing saves or working packs on the phone.
   - `dev.nxnative.peanutmali.gpt` uses its own `applicationId`, separate from `dev.nxnative.peanutmali` and `dev.nxnative.android`.
3. **Collect Device Baseline**:
   - Check Readiness report from Xiaomi 15T Pro stock Mali-G925 driver.
   - Configure `env.txt` with `DM_VK_MALI_STAGING=1` (and baseline diagnostic flags if needed).
   - Run EA SPORTS FC 27 (`0100C49025D3E000`) to menus and match; pull game log + `logcat`.
4. **Update Documentation**:
   - Record verified `HEAD` behavior vs the previously reported symptoms in [STATE.md](STATE.md) and [CURRENT_STATUS.md](CURRENT_STATUS.md).
   - Wait for user approval before proceeding to Milestone 2 (Mali-G925 capability probe & zero-copy analysis).
