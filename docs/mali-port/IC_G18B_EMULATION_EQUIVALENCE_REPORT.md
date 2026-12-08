# IC-G18B — Beyond the False Blade

**B, C, and E PASS for standalone coverage, D24 depth, and reproducibility. A and D FAIL native vertex-only coverage.** All determinations use the unchanged CPU reference. The PanVK G925 results below cover the same eight fixtures, with each repetition launched in a separate process. Runtime validation-layer status remains **UNKNOWN** for all five configurations.

| Configuration | Driver and path | Decision | All-negative writes / CPU | Largest error on mutually covered samples | Reproducibility |
|---|---|---|---:|---:|---|
| A | Faux123 v1.1.9, native VS-only `ClipDistance` | **FAIL** coverage | 4315 / 0 | 0 D24 codes | 8/8 identical canonical pairs |
| B | Faux123 v1.1.9, varying + fragment discard | **PASS** | 0 / 0 | 0 D24 codes | 8/8 identical canonical pairs |
| C | ARM stock r49p1, varying + fragment discard | **PASS** | 0 / 0 | 0 D24 codes | 8/8 identical canonical pairs |
| D | PanVK G925 `58f2c55854`, native VS-only `ClipDistance` | **FAIL** coverage | 4315 / 0 | 0 D24 codes | 8/8 identical canonical pairs |
| E | PanVK G925 `58f2c55854`, varying + fragment discard | **PASS** | 0 / 0 | 0 D24 codes | 8/8 identical canonical pairs |

In the original B/C session, the four SPIR-V modules passed offline validation, all six graphics pipelines returned `VK_SUCCESS`, and both processes exited with status 0. Process-filtered logcat and harness output reported no Vulkan errors or driver crashes. The executable did not enable `VK_LAYER_KHRONOS_validation`, and no matching layer was found in the inspected SDK or device locations.

## Reference review

- **Sign and interpolation.** The fragment modules use ordered `< 0.0` rejection and `OpKill` for any enabled plane. Zero is retained. The VS and FS match at location 17, components 0 and 1, with smooth FP32 interpolation. The reference evaluates the sign of `sum(barycentric[i] * distance[i] / w[i])`. The perspective denominator is positive inside the triangle. Fixture `w` values are `1`, `2`, or `4`, so the CPU oracle's `4 // w` is exact for this data. [Vulkan triangle rasterization](https://docs.vulkan.org/spec/latest/chapters/primsrast.html#primsrast-polygons)
- **Viewport and coverage.** Every position decoded from the staged `cases.bin` mapped back to its manifest coordinate under the positive `128 × 128` viewport. The oracle evaluates sample centers and classifies points within one pixel of a viable raster or clip edge using the existing geometry-derived band. Full-frame comparisons count boundary and interior discrepancies. Clear depth is zero, and every fixture's written depth is strictly positive.
- **Depth.** The viewport range is `[0,1]` and each triangle uses constant `z/w`. `GEQUAL` selects the greatest surviving depth. The depth-aspect copy uses one 32-bit word per sample. The lower 24 bits are compared to the oracle's `round(depth * 0xFFFFFF)` using the existing one-code tolerance. Raw hashes also include the high padding bits. [Vulkan buffer and image copies](https://docs.vulkan.org/spec/latest/chapters/copies.html#copies-buffers-images)

No reference defect was found for these fixtures. The oracle, tolerance, fixture binaries, and standalone executable were reused unchanged.

## Device and execution

The Xiaomi 15T Pro (`2506BPN68G`, Android SDK 37) ran the two modes separately. They used identical fixture data, VS/FS binaries, viewport and scissor, depth-only `D24_UNORM_S8_UINT` attachment, one sample, depth clear zero, `GEQUAL` depth test and writes, and stencil disabled. The FS did not write color or `FragDepth` and did not request early tests. Pipeline cache was null. Neither mode enabled clip/cull features or GPL.

| Mode | Driver | Vulkan API | Advertised clip / cull | Run |
|---|---|---|---|---|
| B | Faux123 PanVK v1.1.9, Mesa 26.3.0-devel `609e653f61`, `driverID=20`, version `0x6802063` | 1.4.363 | `1 / 1`, limits `8 / 8 / 8` | Exit 0, 16 readbacks |
| C | ARM proprietary stock `v1.r49p1-03bet0.4505ac1771886c7c25f13653ad4cdff7`, `driverID=9`, version `0xc401000` | 1.3.278 | `0 / 0`, limits `0 / 0 / 0` | Exit 0, 16 readbacks |

Files were staged and SHA-256 verified on both host and device in a new `/data/local/tmp/malipeanut-icg18/` run directory. B used the already-built loader and Faux123 libraries. C used the system Vulkan loader. B emitted PanVK's conformance warning. C logged an unavailable `large_page_conf` parameter file and continued through every draw and readback. The individual device commands and exit statuses are saved in `execution.json`.

## Results

`FP/FN` counts coverage false positives and false negatives. Each pair of `interior` and `boundary` columns gives the result for both B and C separately, with the same counts in both repetitions. The D24 column gives the number of mutually covered samples and their maximum absolute error for each driver.

| Case | CPU covered | B covered | C covered | Boundary band samples | Interior FP/FN (B and C) | Boundary FP/FN (B and C) | D24 mutual / max error (B and C) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Disabled plane with negative distance | 4315 | 4315 | 4315 | 601 | 0/0 | 0/0 | 4315 / 0 |
| All positive | 4315 | 4315 | 4315 | 601 | 0/0 | 0/0 | 4315 / 0 |
| All negative | 0 | 0 | 0 | 0 | 0/0 | 0/0 | 0 / — |
| All zero | 4315 | 4315 | 4315 | 601 | 0/0 | 0/0 | 4315 / 0 |
| Crossing | 2371 | 2371 | 2371 | 462 | 0/0 | 0/0 | 2371 / 0 |
| Crossing with unequal `w` | 1145 | 1145 | 1145 | 441 | 0/0 | 0/0 | 1145 / 0 |
| Two planes | 1050 | 1050 | 1050 | 413 | 0/0 | 0/0 | 1050 / 0 |
| Overlap | 5125 | 5125 | 5125 | 977 | 0/0 | 0/0 | 5125 / 0 |

Each repetition on each driver had 22,636 mutually covered samples, all with zero D24 error. Each case's two readbacks were byte-for-byte identical on each driver, both raw and after masking to D24. The corresponding cases also matched byte-for-byte across B and C. The overlap case exercises competing depth values and gives the same analytical result with clipping disabled.

## Input hashes and evidence

| Input | SHA-256 |
|---|---|
| `emu.vs.spv` | `4f55cf4ec5f144cef372e375daf81d8ac61c75541b2bb023de8f6e79bc7e8995` |
| `emu0.fs.spv` | `42712f30c7ee0475570866b36cb2e9a5405e34975422013fc6cb5347aa3c3edb` |
| `emu1.fs.spv` | `d66458b6e6e31374858a9cc2145b1e0c3d2165eb622bf1c4483846d922e9c704` |
| `emu3.fs.spv` | `47bddbf7df7f2ee6742aef9a1969d43c94e86ef7a058d663f00ff5992a9de342` |
| `cases.bin` | `0a00d0ffe353715dd937cf429025592d880d4e90a8f9cd8a415c4e5acefce43a` |
| `ic_g18_depth` | `40ee8c3d39ee748c51ed8830fda213ac03643259b7308a45ba5ec27efc8a677e` |

The run directory `.mali-dev/diagnostics/ic-g18/run-g18b-20261206-024800-567460/` contains 32 raw `.d24` files, both driver logs, process-filtered logcat, the hash manifest, and the per-case comparison. The per-coordinate mismatch CSV contains only its header. [Numerical summary](../../.mali-dev/diagnostics/ic-g18/run-g18b-20261206-024800-567460/summary-emulation.json) · [Mismatch CSV](../../.mali-dev/diagnostics/ic-g18/run-g18b-20261206-024800-567460/emulation-mismatches.csv) · [B log](../../.mali-dev/diagnostics/ic-g18/run-g18b-20261206-024800-567460/B-driver.log) · [C log](../../.mali-dev/diagnostics/ic-g18/run-g18b-20261206-024800-567460/C-driver.log) · [Input hashes](../../.mali-dev/diagnostics/ic-g18/run-g18b-20261206-024800-567460/inputs.sha256)

The initial Git status recorded `operation-hyrule-ii` at `a8969569`, with existing tracked modifications and untracked artifacts including the Qwen handoff. The original 16 A readbacks matched their archived raw hashes before B/C and retained those hashes after both runs. A remains **FAIL** and was not rerun. Work stayed within the standalone experiment and its documentation. [Original A report](IC_G18_CLIPPING_EQUIVALENCE_REPORT.md)

The result covers single-sample depth-only clipping emulation on these fixtures. Guest clip enable mask and CLIP/CULL operation remain **UNKNOWN**. General equivalence, including MSAA, stencil, shader side effects and real-game behavior, remains **UNKNOWN**. IC-G19 has not started.

## PanVK G925 D/E continuation

The read-only package `mali-panvk-v1.6.0.zip` was selected because its metadata name and embedded Mesa revision match the historical G925 custom-driver entry. The archive SHA-256 is `7e97db4d79d81ec9461d1e0676b62a865561cb56e21c151693aa25ffbe749f1c`. The extracted ICD SHA-256 is `80acd461bdf07f5fb99af5c7f516e272103340b6775c22dcd347a6d418c7ac0d`. The historical run carries no binary hash. All four completed processes verified the staged path in `/proc/self/maps` and reported `driverID=20`, `panvk`, `Mesa 27.0.0-devel (git-58f2c55854)`, Vulkan 1.4.363, driver version `0x6863063`, and `PanVK-G925-Immortalis MC12` (vendor `0x13b5`, device `0xd8300010`). No ARM or Faux123 fallback occurred. The device advertised `shaderClipDistance=1`, `shaderCullDistance=1`, and limits `8/8/8`. D legally enabled clip only. E enabled neither feature. The staged file hashes were checked on device. [Historical driver log analysis](IC_G14_FOUR_DRIVERS_REPORT.md) · [Package hashes](../../.mali-dev/diagnostics/ic-g18/run-g18de-20261206-025753-500698/package.sha256) · [Device input hashes](../../.mali-dev/diagnostics/ic-g18/run-g18de-20261206-025753-500698/inputs-device.sha256)

An isolated copy of `ic_g18_depth.cpp` added a strict identity check and split the two repetitions into two independent process launches. The initial AdrenoTools load path selected the staged library, then all four processes exited 139 before the first physical-device property report. Crash stacks show `SIGSEGV` / `SEGV_ACCERR`, with `libnxadreno.so` at the top, followed by `libvndksupport`, `libhardware`, and the staged PanVK ICD. This is a failure of that standalone initialization path. The underlying loader fault mechanism remains unverified. [Initial commands](../../.mali-dev/diagnostics/ic-g18/run-g18de-20261206-025753-500698/adb-commands.log) · [Exit statuses](../../.mali-dev/diagnostics/ic-g18/run-g18de-20261206-025753-500698/execution.json) · [Crash records](../../.mali-dev/diagnostics/ic-g18/run-g18de-20261206-025753-500698/crash-targets.log) · [Harness diff](../../.mali-dev/diagnostics/ic-g18/run-g18de-20261206-025753-500698/harness.diff)

The successful build used ordinary `dlopen` on the same staged ICD, negotiated interface version 5, and resolved Vulkan entry points through `vk_icdGetInstanceProcAddr`. Render pass, pipeline state, fixtures, shader modules, readback commands and CPU oracle stayed the same. The comparison is for headless draws and does not establish compatibility through the Android hooked loader. Each direct ICD process exited 0 and returned eight readbacks. All 12 pipeline creation calls succeeded, three masks in each of four processes. All seven original modules passed `spirv-val --target-env vulkan1.3`. The initial loader enumerated zero instance layers. Direct ICD calls had no validation layer chain, so runtime layer validation is **UNKNOWN**. No separate validation run was performed. [Khronos loader–driver interface](https://github.com/KhronosGroup/Vulkan-Loader/blob/main/docs/LoaderDriverInterface.md#loader-and-driver-interface-negotiation) · [Direct loader diff](../../.mali-dev/diagnostics/ic-g18/run-g18de-20261206-025753-500698/direct-loader.diff) · [NDK build command](../../.mali-dev/diagnostics/ic-g18/run-g18de-20261206-025753-500698/direct-build.log) · [SPIR-V validation](../../.mali-dev/diagnostics/ic-g18/run-g18de-20261206-025753-500698/spirv-validation.log)

### D/E analytical comparisons

Values separated by `/` in the coverage columns are the two independent process runs. The FP columns give counts **per run**, which were identical across the repetitions. D had zero false negatives and E had zero false positives or negatives at both interior and boundary samples. Every mutually covered sample had exactly zero D24 error. The all-negative case had no mutually covered samples. In D at `(30,30)`, both all-negative runs wrote D24 code `8388608` against the expected clear code `0`.

| Case | CPU covered | Boundary band samples | D covered | D FP interior / boundary | E covered |
|---|---:|---:|---:|---:|---:|
| Disabled plane with negative distance | 4315 | 601 | 4315 / 4315 | 0 / 0 | 4315 / 4315 |
| All positive | 4315 | 601 | 4315 / 4315 | 0 / 0 | 4315 / 4315 |
| All negative | 0 | 0 | 4315 / 4315 | 4315 / 0 | 0 / 0 |
| All zero | 4315 | 601 | 4315 / 4315 | 0 / 0 | 4315 / 4315 |
| Crossing | 2371 | 462 | 4315 / 4315 | 1880 / 64 | 2371 / 2371 |
| Crossing with unequal `w` | 1145 | 441 | 4315 / 4315 | 3081 / 89 | 1145 / 1145 |
| Two planes | 1050 | 413 | 4315 / 4315 | 3160 / 105 | 1050 / 1050 |
| Overlap | 5125 | 977 | 5125 / 5125 | 0 / 0 | 5125 / 5125 |

Within D and within E, the two files for each case were byte-identical both before and after masking to canonical depth. The readback directories are `direct/D/0`, `direct/D/1`, `direct/E/0`, and `direct/E/1` under `.mali-dev/diagnostics/ic-g18/run-g18de-20261206-025753-500698/`. Every unequal pixel is recorded with its coordinate, boundary classification and both depth codes. [Per-case and per-run JSON](../../.mali-dev/diagnostics/ic-g18/run-g18de-20261206-025753-500698/direct-summary.json) · [Exact mismatch CSV](../../.mali-dev/diagnostics/ic-g18/run-g18de-20261206-025753-500698/direct-mismatches.csv) · [Commands and results by process](../../.mali-dev/diagnostics/ic-g18/run-g18de-20261206-025753-500698/direct-execution.json) · [ADB command log](../../.mali-dev/diagnostics/ic-g18/run-g18de-20261206-025753-500698/direct-adb-commands.log)

Git remained on `operation-hyrule-ii` at `a8969569`. The start snapshot records the dirty tree. SHA-256 verification confirmed the original 48 A/B/C readbacks, CPU oracle, fixture inputs, original harness source and Qwen handoff were unchanged. A, B, and C were not rerun. Only the four checkpoint documents were edited in the working tree. The D/E harness builds and run evidence are in the ignored diagnostics directory. No APK was built or installed. [Starting Git status](../../.mali-dev/diagnostics/ic-g18/run-g18de-20261206-025753-500698/git-start.txt) · [Preservation manifest](../../.mali-dev/diagnostics/ic-g18/run-g18de-20261206-025753-500698/preserved.sha256.json)

Guest enable mask, guest CLIP/CULL operation, production equivalence and causality for the Demon Slayer crash remain **UNKNOWN**. The D failure is bounded to the tested native vertex-only pipeline. The E pass covers the tested single-sample depth-only fixtures. IC-G19 has not started.
