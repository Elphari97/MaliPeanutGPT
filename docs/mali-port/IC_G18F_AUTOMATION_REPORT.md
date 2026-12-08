# IC-G18F host automation report

The autonomous trial completed without manual gameplay. The runner verified the APK signature against the already-installed research app, compared the relevant package/UID inventory before and after update, and confirmed the installed APK digest. Android's standard keyguard dismissal succeeded, and the runner launched the existing game library. It validated the foreground activity, screenshot dimensions and the Demon Slayer tile bounds in the hierarchy before tapping. The renderer reached both exact target shaders during startup progression without in-game input. [Launch hierarchy](../../.mali-dev/diagnostics/ic-g18f/closure-20261206-215433-281016/library.xml) · [Session](../../.mali-dev/diagnostics/ic-g18f/closure-20261206-215433-281016/session.json)

The runner requires an authorized Xiaomi 15T Pro and scopes package mutations and force-stop to `dev.eden.icg18f.research`. It bounds ADB calls and experimental duration, checks the expected NSO IDs, and archives a previous research trace into a distinct app-local directory before another run. The timer starts from the emulation view or target loader marker. The measured battery level was 65%, temperature 32.6–32.8 °C, and Android thermal status 0 throughout. The safety guard shuts down the experiment at severe thermal status, 45 °C battery temperature, charge below 15%, or an unhealthy battery. [Thermal samples](../../.mali-dev/diagnostics/ic-g18f/closure-20261206-215433-281016/thermal.jsonl)

The optional in-game navigation plan matches a captured PNG digest and its landscape dimensions before supplying an ADB controller key or calibrated touch. The runner withholds input when the observed screen differs from the plan. This path and the draw-counter stall guard were added for bounded retries and were not exercised in the successful capture. The successful route needed only the library selection and the progress monitor. Loss of ADB transport prevents a subsequent host force-stop until connectivity returns.

## Reproduction in PowerShell

The build helper applies the closure edits only when called with `-ApplyInstrumentation` against the original worktree and creates a backup before writing. The command below builds incrementally from the already instrumented worktree. The first build invocation omitted Gemini's extra Gradle arguments and stopped in a new CMake variant during module scanning. Restoring the arguments from the previous metadata returned Gradle to `6n282o5m`; it completed in 3m39s with 30 tasks up to date.

```powershell
rtk proxy -- powershell.exe -NoProfile -File .mali-dev/diagnostics/ic-g18f/build-closure.ps1
$ownerPython = 'C:/Users/lydan/AppData/Local/Programs/Python/Python314/python.exe'
$researchApk = 'D:/eden-ic-g18f-android/src/src/android/app/build/outputs/apk/mainline/relWithDebInfo/app-mainline-relWithDebInfo.apk'
rtk proxy -- $ownerPython -B .mali-dev/diagnostics/ic-g18f/run-closure.py --apk $researchApk
```

Use `--repeats 2` for a two-run batch when a second capture is required. Each run gets its own archive and manifest. Use the validator with the new run directory, the earlier correlated Android capture directory, and Eden's pinned `src/shader_recompiler/frontend/maxwell/maxwell.inc`. It rehashes both archives, checks unique draw ordinals and compares each emitted shader span byte-for-byte. [Incremental build helper](../../.mali-dev/diagnostics/ic-g18f/build-closure.ps1) · [Instrumentation edits](../../.mali-dev/diagnostics/ic-g18f/closure-edits.json) · [ADB runner](../../.mali-dev/diagnostics/ic-g18f/run-closure.py) · [Validator](../../.mali-dev/diagnostics/ic-g18f/validate-closure.py)
