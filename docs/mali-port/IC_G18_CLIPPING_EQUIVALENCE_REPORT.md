# IC-G18 — Standalone Vulkan clipping equivalence

**Offline PASS. Native Faux123 baseline A failed the GPU coverage gate.** Faux123 exposed and enabled `shaderClipDistance`, created the legal VS-only pipelines, and returned the same depth map for disabled, positive, negative, zero and mixed-distance cases. The all-negative case wrote 4315 samples where the independent oracle expected zero. This is an interior coverage discrepancy. B and C were skipped at the predeclared gate. Guest clipping remains UNKNOWN and real-game correctness remains unproven.

## Test design and predeclared gates

| Mode | Driver | Stages and requested Vulkan features |
|---|---|---|
| A | Faux123 v1.1.9, `609e653f61`, `driverID=20` | Native VS only. For enabled masks, legal `ClipDistance` declaration and capability. Mask 0 uses a VS without the distance built-in. Require reported support and capacity for two planes before enabling `shaderClipDistance`. |
| B | Same Faux123 build | Ordinary smooth FP32 output and matched FS inputs at location 17, components 0/1. Ordered negative tests with `OpKill`, no color output, `FragDepth` or forced early tests. Request clip/cull features off. |
| C | ARM stock r49p1, `driverID=9` | Same binary fixture data and VS/FS as B. Request clip/cull features off. No custom-loader hook on this path. |

Use a classic offscreen depth-only render pass, null pipeline cache, zero enabled device extensions, full graphics pipelines, triangle list, 128×128 viewport/scissor, D24S8 optimal tiling, one sample, depth clear 0, GEQUAL test/write, no stencil test, depth bias, face culling or rasterizer discard. All depths differ from clear. Mode selection refuses unexpected driver identity or missing D24S8 attachment-plus-transfer support. Depth writes and the image layout transition are synchronized to the transfer, then a buffer barrier and fence wait make the coherent mapped buffer available to the host. Copy the depth aspect only, which is `X8_D24_UNORM_PACK32`, preserve all four bytes per sample in raw files, and compare the low 24 depth bits. The X bits are padding. No stencil equivalence is asserted. [Vulkan depth-aspect packing](https://docs.vulkan.org/spec/latest/chapters/copies.html#copies-buffers-images) · [Vulkan fragment operations](https://docs.vulkan.org/spec/latest/chapters/fragops.html)

The independent CPU model evaluates triangle edges at sample centers and evaluates each enabled clip plane using the affine numerator of perspective interpolation, `sum(barycentric[i] * distance[i] / w[i])`, with positive `w`. Depth is constant per triangle, and overlapping geometry selects the greatest covered depth. A sample within one pixel of a viable triangle or clip edge is reported as boundary. The band is defined from fixture geometry only. Accept at most **one D24 quantization code** on matching covered samples. An interior GPU/oracle coverage mismatch, beyond-tolerance depth mismatch, or change in canonical depth codes between the two repetitions stops the sequence. A/B pair coverage or beyond-tolerance differences at any sample, including boundaries, stop before C. Every unequal code is saved with case, coordinate, values, absolute difference and boundary classification. Raw and canonical depth hashes are computed separately; undefined X bits do not count against determinism. The tolerance and band were set before GPU runs.

| Synthetic case | Mask | CPU covered | A covered | A coverage mismatches, full / interior | A depth-code mismatches on equally covered samples |
|---|---:|---:|---:|---:|---:|
| Disabled, negative distance | `0x00` | 4315 | 4315 | 0 / 0 | 0 |
| All positive | `0x01` | 4315 | 4315 | 0 / 0 | 0 |
| All negative | `0x01` | 0 | 4315 | 4315 / 4315 | 0 |
| All zero | `0x01` | 4315 | 4315 | 0 / 0 | 0 |
| Crossing triangle | `0x01` | 2371 | 4315 | 1944 / 1880 | 0 |
| Crossing with unequal positive `w` | `0x01` | 1145 | 4315 | 3170 / 3081 | 0 |
| Two enabled planes | `0x03` | 1050 | 4315 | 3265 / 3160 | 0 |
| Overlap, higher depth submitted first | `0x01` | 5125 | 5125 | 0 / 0 | 0 |

Each of A's eight cases has two byte-for-byte identical canonical depth repetitions. The first seven share canonical SHA-256 `F335C3933C0ABFA87508DA243BD8815304087369472179040F388B2AFA58B26E`, including disabled and all-negative. Overlap has canonical SHA-256 `161F68A6C8644FAEDA53F611AFA4AAFEAA87DCAD122944D1E67A97D8F4A8A806`. At sample `(30,30)`, all-negative, crossing, unequal-`w` and two-plane modes each wrote `8388608` where the CPU model predicted clear `0`. That point is outside the ambiguity band in each case. The overlap oracle has distinct low/high written depths and produces identical expected depth codes with clipping disabled. It checks overlapping depth behavior but provides no additional clipping discrimination.

**B and C did not execute.** The evidence establishes that native clipping did not suppress coverage for these depth-only VS-only fixtures on this Faux123 build. It does not identify the driver mechanism or generalize to pipelines with a fragment stage. B/C emulation behavior, and depth differences between the respective GPU paths, remain unmeasured.

## Recovery verification (2026-12-06)

The Codex conversation `01a2460d-cc3e-7c40-be20-48430345f957` last completed IC-G17. Its interrupted IC-G18 turn recorded the failed A gate after ADB reconnected and both repetitions were pulled. A read-only check reopened all sixteen archived D24 files, recomputed the CPU comparisons, and matched the counts and both the raw and canonical hashes in the original summary. All seven archived modules again passed `spirv-val --target-env vulkan1.3`. The all-negative fixture uses positive clip-space `w` and a strictly negative distance at every vertex, so zero samples are expected independently of triangle edge or D24 rounding rules.

The local OpenCode session records for this workspace showed no file edits or GPU execution in the IC-G18 review. The Qwen handoff file was already present and was preserved. Recovery involved no new device run. The recorded stop gate remains in effect, with B and C both UNKNOWN.

## Reviewed source and offline validation

- [`ic_g18_depth.cpp`](../../dm/tools/diagnostics/ic_g18_depth.cpp) is a standalone Android NDK executable. It loads Vulkan entry points, submits only synthetic work, logs advertised features/limits and the feature request after successful device creation, and writes raw reads under caller-selected scratch output. It does not include or link the production renderer.
- [`ic_g18_fixtures.py`](../../dm/tools/diagnostics/ic_g18_fixtures.py) generates the input geometry and shaders, reuses the IC-G16 fragment assembly generator, validates the modules and stage interface, and produces CPU/oracle/pair comparisons and exact per-coordinate mismatch CSVs. Two repetitions are expected for each mode.
- [`ic_g18_run.ps1`](../../dm/tools/diagnostics/ic_g18_run.ps1) verifies an authorized Xiaomi device, uses a unique `/data/local/tmp/malipeanut-icg18/` subdirectory and gates A → B → C. It uses the existing prebuilt `libnxadreno.so`, `libmain_hook.so`, `libhook_impl.so` and libc++ for custom loading. No APK is necessary. The preflight [`loader_probe.c`](../../.mali-dev/diagnostics/ic-g18/loader_probe.c) only creates a Vulkan instance and identifies the ICD. It reuses the custom driver loader API rather than altering the game loader.
- Reviewed pipeline feature gating, stage counts, exact fixture inputs, image/layout/transfer barriers, and execution gates. The NDK C++ build passed with `-Wall -Wextra -Werror`. A separate CPU-generated comparator self-test confirmed that X bits are ignored and an injected interior coverage mismatch is reported at its exact coordinate and fails the gate. The runner parsed successfully in PowerShell. Repository whitespace checks passed. No edits were made to the prior production diff, package, profiles, settings or caches.

NDK `28.2.13676358` compiled the synthetic VS modules for SPIR-V 1.3 and Vulkan 1.3. The FS assembler used `--target-env spv1.3` and each module passed `spirv-val --target-env vulkan1.3`. The headers, capability use, entry-point membership, scalar type, location/component, default interpolation and FS mask/draw-stage contracts were checked. The disabled and plane-0 FS binaries match their IC-G16 counterparts. Archived hashes:

| Artifact | SHA-256 |
|---|---|
| `cases.bin` | `0A00D0FFE353715DD937CF429025592D880D4E90A8F9CD8A415C4E5ACEFCE43A` |
| `native0.vs.spv` | `536B0ED9C8CE86A1855E6CA0BB6EC5CDADE5C300C2AC31000C80190F1CA0A0AA` |
| `native1.vs.spv` | `172F185DFF0C3FAA40B8F6B34F3EC008E55A4FF01229E3A5437F65E5CF880F0A` |
| `native3.vs.spv` | `964A2CACBDC2827232A8C26393A7F659CDEEB51297021882B267B801E49208D2` |
| `emu.vs.spv` | `4F55CF4EC5F144CEF372E375DAF81D8AC61C75541B2BB023DE8F6E79BC7E8995` |
| `emu0.fs.spv` | `42712F30C7EE0475570866B36CB2E9A5405E34975422013FC6CB5347AA3C3EDB` |
| `emu1.fs.spv` | `D66458B6E6E31374858A9CC2145B1E0C3D2165EB622BF1C4483846D922E9C704` |
| `emu3.fs.spv` | `47BDDBF7DF7F2EE6742AEF9A1969D43C94E86EF7A058D663F00FF5992A9DE342` |
| ARM64 harness executable | `40EE8C3D39EE748C51ED8830FDA213AC03643259B7308A45BA5EC27EFC8A677E` |
| Staged Faux123 `libvulkan_panfrost.so` | `A9AC19B87640757FA17EB045A65A13326C9039FE2CC5A55E901B324FC2D75E61` |

## Execution evidence and commands

The device identified as `2506BPN68G`, Android SDK 37. The standalone scratch probe printed `vkCreateInstance=0`, `vkEnumeratePhysicalDevices=0 count=1`, and `driverID=20 name=panvk info=panvk_faux123 v1.1.9 (Mesa 26.3.0-devel (git-609e653f61)) device=Mali-G925-Immortalis MC12`. ADB temporarily returned `no devices/emulators found`, then the device reappeared and A ran. The A draw log reports device API `0x40416b` (1.4.363), driver version `0x6802063`, advertised clip/cull `1/1`, limits `8/8/8`, vertex/fragment components `128/128`, subpixel bits 8, and `vkCreateDevice=0 enabled clip=1 cull=0 GPL=0 queueFamily=0`. All three A pipeline creations returned `VK_SUCCESS` with one stage and a null pipeline cache. `MESA_SHADER_CACHE_DISABLE=true` applied only to the standalone process.

[A driver log](../../.mali-dev/diagnostics/ic-g18/run-20261205-203249-354/A-driver.log), [per-case counts and SHA-256](../../.mali-dev/diagnostics/ic-g18/run-20261205-203249-354/summary-A.json), [exact mismatches](../../.mali-dev/diagnostics/ic-g18/run-20261205-203249-354/mismatches-A.csv) and sixteen 65,536-byte `A_<case>_<repeat>.d24` artifacts are under `.mali-dev/diagnostics/ic-g18/run-20261205-203249-354/`. Windows PowerShell rejected pipeline input to `Get-FileHash` during the run. The files still staged, and A ran and pulled successfully. The corrected runner passes an explicit `-LiteralPath` array. The files as subsequently present locally were hashed into `inputs.local-postrun.sha256`. This is a post-run local manifest. No draw was rerun after the A gate stopped. The initial loader probe, source shaders, validator/disassembly log and CPU comparator self-test are preserved in the parent diagnostics directory.

Nếu được phê duyệt chạy lại, dùng PowerShell tại thư mục gốc repository với đúng Xiaomi đã cấp quyền USB debugging. Giữ bản Faux123 và các thư viện loader có sẵn. Script tự dừng nếu A sai so với oracle, nếu B lệch A vượt tiêu chí, hoặc nếu driver xác minh không đúng. Không mở game, không cài APK và không đổi driver của ứng dụng.

```powershell
& .\dm\tools\diagnostics\ic_g18_run.ps1
```

Lệnh tạo lại executable và shader test offline, khi cần:

```powershell
$out = '.mali-dev/diagnostics/ic-g18'
$ndk = "$env:LOCALAPPDATA/Android/Sdk/ndk/28.2.13676358"
python -B dm/tools/diagnostics/ic_g18_fixtures.py "$out/inputs" --tools "$ndk/shader-tools/windows-x86_64"
& "$ndk/toolchains/llvm/prebuilt/windows-x86_64/bin/aarch64-linux-android31-clang++.cmd" -std=c++17 -O2 -Wall -Wextra -Werror -static-libstdc++ -I dm/third_party/vulkan-headers/include -I dm/third_party/libadrenotools/include dm/tools/diagnostics/ic_g18_depth.cpp -ldl -o "$out/ic_g18_depth"
```

Next review should select a trusted native reference with demonstrated clipping on this geometry, or authorize an isolated no-op-FS control on Faux123 to test whether stage presence changes native clipping. Keep the CPU expectations and quantization tolerance fixed. No such control ran in IC-G18. Even an eventual single-sample synthetic PASS cannot establish MSAA, stencil, depth bias, general geometric equivalence or side-effect ordering. It would not determine the game's enable mask or CLIP/CULL operation.
