# Next Task

**M7A Clean Restart** is integrated on `m7a-upstream-019-fullstack`. Gate A (source integration, 177 automated tests, native `libnxhost.so` + debug APK build) has passed with one environment limitation (`.NET 10` missing on host).

## Immediate Next Steps

1. **Install .NET 10.0.114 SDK** (on Windows for desktop `peanuts_build.py` / `dmsh_xlate_bin`, and/or in WSL `Ubuntu-24.04` to run `android/ondevice/build.sh` and produce `nxPackStage` for `-PnxPackEngine=native`).
2. **Rebuild native-packer APK** (once `nxPackStage` is built):
   ```powershell
   .\gradlew.bat "-PnxApp=peanuts" "-PnxGenericHost=false" "-PnxGames=0100C49025D3E000" "-PnxFullPackageId=dev.nxnative.peanutmali.m7a.fullstack" "-PnxLabel=Peanut Mali M7A" "-PnxPackEngine=native" "-PnxPackStage=<stage>" assembleDebug --offline --console=plain
   ```
3. **Run Physical Device Verification (Gates B–H)** on Xiaomi 15T Pro (stock Mali-G925 driver):
   - Freshly prepare FC27 (`0100C49025D3E000`) using the 0.1.9 pipeline.
   - Verify launch, rendering, 30 FPS & 60 FPS (`v589824` unlock), 2 consecutive Kick Off matches, Manager Mode, and thermal/power baseline.
4. **Commit & Tag**: Once reviewed, create logical Git commits and a local verification tag on `m7a-upstream-019-fullstack`. Do not merge to `main` until device Gates B–H pass.
