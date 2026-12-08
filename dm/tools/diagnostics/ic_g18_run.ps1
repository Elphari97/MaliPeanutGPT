# Run only the standalone diagnostic in numbered scratch directories.
$ErrorActionPreference = 'Stop'
$root = (Resolve-Path (Join-Path $PSScriptRoot '../../..')).Path
$work = Join-Path $root '.mali-dev/diagnostics/ic-g18'
$adb = Join-Path $env:LOCALAPPDATA 'Android/Sdk/platform-tools/adb.exe'
$tag = 'run-' + (Get-Date -Format 'yyyyMMdd-HHmmss-fff')
$remote = "/data/local/tmp/malipeanut-icg18/$tag"
$results = Join-Path $work $tag
$libs = Join-Path $root 'android/app/build/intermediates/stripped_native_libs/debug/stripDebugDebugSymbols/out/lib/arm64-v8a'
$libcpp = Join-Path $libs 'libc++_shared.so'
if (!(Test-Path -LiteralPath $libcpp)) {
    $libcpp = Join-Path $env:LOCALAPPDATA 'Android/Sdk/ndk/28.2.13676358/toolchains/llvm/prebuilt/windows-x86_64/sysroot/usr/lib/aarch64-linux-android/libc++_shared.so'
}

function Assert-NativeExit([string]$step) {
    if ($LASTEXITCODE -ne 0) { throw "$step failed, exit $LASTEXITCODE" }
}

$online = @(& $adb devices | Where-Object { $_ -match '^\S+\s+device\s*$' })
Assert-NativeExit 'ADB inventory'
if ($online.Count -ne 1) { throw 'Expected one authorized Android device' }
$model = & $adb shell getprop ro.product.model
Assert-NativeExit 'ADB device model query'
if ($model.Trim() -ne '2506BPN68G') { throw "Expected Xiaomi 15T Pro (2506BPN68G), found $model" }

$inputs = @(Get-ChildItem (Join-Path $work 'inputs') -File | Where-Object { $_.Extension -eq '.spv' -or $_.Name -eq 'cases.bin' })
if ($inputs.Count -ne 8) { throw 'Prepare all seven SPIR-V binaries and cases.bin first' }
$hooks = @('libnxadreno.so', 'libmain_hook.so', 'libhook_impl.so' | ForEach-Object { Join-Path $libs $_ })
$exe = Join-Path $work 'ic_g18_depth'
$icd = Join-Path $work 'driver/libvulkan_panfrost.so'
$hooks + @($libcpp, $exe, $icd) | ForEach-Object {
    if (!(Test-Path -LiteralPath $_ -PathType Leaf)) { throw "Missing standalone test input: $_" }
}
New-Item -ItemType Directory -Path $results | Out-Null
Copy-Item -LiteralPath (Join-Path $work 'inputs/cases.json') -Destination (Join-Path $results 'cases.json')
$hashPaths = @($exe, $icd, $libcpp) + $hooks + @($inputs.FullName)
Get-FileHash -LiteralPath $hashPaths | ForEach-Object {
    '{0}  {1}' -f $_.Hash, (Split-Path -Leaf $_.Path)
} | Set-Content -LiteralPath (Join-Path $results 'inputs.sha256')

& $adb shell "mkdir -p $remote/hooks $remote/driver $remote/inputs"
Assert-NativeExit 'ADB scratch setup'
& $adb push $exe "$remote/ic_g18_depth"
Assert-NativeExit 'Executable staging'
& $adb push @hooks $libcpp "$remote/hooks/"
Assert-NativeExit 'Loader staging'
& $adb push $icd "$remote/driver/"
Assert-NativeExit 'Faux123 staging'
& $adb push @($inputs.FullName) "$remote/inputs/"
Assert-NativeExit 'Fixture staging'
& $adb shell "chmod 700 $remote/ic_g18_depth"
Assert-NativeExit 'Harness permission'

function Invoke-DepthMode([string]$mode, [string]$comparison) {
    & $adb shell "mkdir -p $remote/$mode"
    Assert-NativeExit "ADB $mode output directory"
    $cmd = "MESA_SHADER_CACHE_DISABLE=true $remote/ic_g18_depth $mode $remote/inputs $remote/$mode"
    if ($mode -ne 'C') { $cmd = "LD_LIBRARY_PATH=$remote/hooks $cmd $remote/hooks/ $remote/driver/" }
    & $adb shell "$cmd 2>&1" | Tee-Object (Join-Path $results "$mode-driver.log")
    $deviceExit = $LASTEXITCODE
    & $adb pull "$remote/$mode/." "$results/"
    if ($deviceExit -ne 0) { throw "Device mode $mode failed, exit $deviceExit; see $results" }
    Assert-NativeExit "Mode $mode readback pull"
    python -B (Join-Path $PSScriptRoot 'ic_g18_fixtures.py') $results --compare $comparison | Tee-Object (Join-Path $results "$mode-comparison.log")
    Assert-NativeExit "Comparison gate $comparison (see $results)"
}

Invoke-DepthMode A A
Invoke-DepthMode B AB
Invoke-DepthMode C ABC
