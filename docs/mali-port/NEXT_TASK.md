# Next Task

**M7A Operation Native Preparation** build verification (Gate A) is complete on `m7a-upstream-019-fullstack` (tag `m7a-019-nativepack-build`). Gates B–H require physical device testing on Xiaomi 15T Pro (stock Mali-G925 driver).

## Immediate Next Steps (Physical Device — Gates B–H)

1. Install the genuine native-pack APK:
   ```powershell
   adb install -r "D:\malipeanutgpt\.mali-dev\artifacts\m7a-upstream-019-fullstack\MaliPeanutGPT-M7A-019-NativePack-debug.apk"
   ```
2. On Xiaomi 15T Pro, freshly prepare FC27 (`0100C49025D3E000`) directly on-device using the 0.1.9 **Prepare** pipeline (verifies Gate B, C, D).
3. Launch FC27 on stock Mali-G925 driver and capture logs:
   ```powershell
   adb logcat -s nxhost:V > "0100C49025D3E000-m7a-nativepack.log"
   ```
4. Verify Gate E (rendering), Gate F (30 FPS & 60 FPS regression), Gate G (2 Kick Off matches + Manager Mode), and Gate H (power & thermal baseline).
5. Do not merge to `main` or begin M8 until Gates B–H pass on device.
