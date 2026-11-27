# Host-side ADB watcher for GROUP_ERROR_FATAL and bounded fault-trace capture
param(
    [string]$OutDir = "D:\malipeanutgpt\.mali-dev\logs\m6df",
    [string]$Adb = "C:\Users\lydan\AppData\Local\Android\Sdk\platform-tools\adb.exe"
)
$ErrorActionPreference = "Continue"
New-Item -ItemType Directory -Force -Path $OutDir | Out-Null
$ts = Get-Date -Format "yyyyMMdd-HHmmss"
Write-Host "[mali_fault_watch] Watching logcat for GROUP_ERROR_FATAL (out: $OutDir)..."
& $Adb logcat -c
& $Adb logcat -v time | ForEach-Object {
    if ($_ -match "GROUP_ERROR_FATAL|VK_ERROR_DEVICE_LOST|fence-stall") {
        Write-Host "[mali_fault_watch] DETECTED: $_"
        & $Adb logcat -d -v time | Out-File -FilePath (Join-Path $OutDir "logcat-$ts.txt") -Encoding utf8
        $latest = (& $Adb shell "ls -t /sdcard/Android/data/dev.nxnative.peanutmali.gpt/files/logs/*.log 2>/dev/null | head -n 1").Trim()
        if ($latest) {
            & $Adb pull $latest (Join-Path $OutDir "game-$ts.log") | Out-Null
        }
        Write-Host "[mali_fault_watch] Captured snapshot at $ts"
        break
    }
}
