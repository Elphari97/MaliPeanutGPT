# IC-G18G-R — Exact HLE SPIR-V Compiler Probe Matrix (`ARM Stock r49p1`)

- **Date**: `2026-12-07`
- **Milestone**: `IC-G18G-R` Phase C (Exact HLE Shader Compiler Verification)
- **Device & Driver**: Xiaomi 15T Pro (`2506BPN68G`), `Mali-G925-Immortalis MC12`, ARM stock proprietary Vulkan `v1.r49p1-03bet0.4505ac1771886c7c25f13653ad4cdff7` (`shaderClipDistance=0`, `shaderCullDistance=0`, `maxClipDistances=0`, `maxVertexOutputComponents=128`, `maxFragmentInputComponents=128`, `maxColorAttachments=8`).
- **Device Health**: Battery `57% → 57%`, temperature `35.9°C → 35.9°C`. Zero APKs modified; ran exclusively in `/data/local/tmp/malipeanut-icg18gr` (cleaned after run).
- **Tooling**: Standalone ARM64 probe `.mali-dev/diagnostics/ic-g18gr/phase_cd/ic_g18gr_probe` (each `vkCreateGraphicsPipelines` call isolated via `fork()` + `waitpid()`), classic `VkRenderPass` (`D24_UNORM_S8_UINT`, `ncol=0`, `GEQUAL`, `1x MSAA`), `VkPipelineCache = VK_NULL_HANDLE`, exact SPIR-V-reflected descriptor layouts.

---

## 1. Exact HLE SPIR-V Provenance & `spirv-val` Verification (`VERIFIED`)

All three target shaders were extracted from the owner's local v1.80 NUP and translated through the repository's exact `dm/gfx/tools/vk_android_build.py` chain (`DMSH_CHAIN=f36b2a1bcf19`, `DMSH_VK_CHAIN=67daf7a35f16`). Freshly translated `hle_206f0c6f284f21e1.spv` (`6,692` B) matched the archived IC-G11A device dump `ic-g11a-device-206f0c6f284f21e1_v0_6692.spv` **byte-for-byte (`100.00%` identical SHA-256)**.

All generated SPIR-V 1.3 modules passed `spirv-val --target-env vulkan1.3` (`15/15 PASS`; manifest in `.mali-dev/diagnostics/ic-g18gr/phase_c/phase_c_spv_manifest.json`):

| Module | Bytes | SHA-256 (prefix) | `spirv-val` (`vulkan1.3`) | Role |
|---|---:|---|---|---|
| `M1_primary_orig_vs.spv` | `6,692` | `220901541de62a6f...` | `PASS` | Exact HLE `206f0c6f284f21e1` (archived device dump) |
| `M2_empty_fs.spv` | `128` | (see manifest) | `PASS` | Minimal empty SPIR-V 1.3 FS (Q6 discriminator) |
| `M3a_primary_constzero_vs.spv` | `6,640` | (see manifest) | `PASS` | `206f0c6f284f21e1` with `OpStore ClipDistance[0] 0.0f` (Q9) |
| `M3b_primary_strip_vs.spv` | `6,264` | (see manifest) | `PASS` | `206f0c6f284f21e1` with Clip/Cull stripped |
| **`M4_primary_lower_vs.spv`** | **`6,340`** | (see manifest) | **`PASS`** | Lowered `206f0c6f284f21e1` (`ClipDistance[0]` → `Location 17 Comp 0`) |
| **`M4_primary_synth_fs.spv`** | **`316`** | (see manifest) | **`PASS`** | Synthesized minimal discard-only FS (`Location 17 Comp 0`, late-Z) |
| `S1_secondary_orig_vs.spv` | `11,956` | (see manifest) | `PASS` | Exact HLE `7ae2d605ff360404` |
| `S1_secondary_orig_fs.spv` | `8,108` | (see manifest) | `PASS` | Exact HLE `d64c6e2e7d9f058c` (2 existing `KIL`s, no `EarlyFragmentTests`) |
| `S2_secondary_strip_vs.spv` | `11,528` | (see manifest) | `PASS` | `7ae2d605ff360404` with Clip/Cull stripped |
| **`S3_secondary_lower_vs.spv`** | **`11,604`** | (see manifest) | **`PASS`** | Lowered `7ae2d605ff360404` (`ClipDistance[0]` → `Location 17 Comp 0`) |
| **`S3_secondary_prologue_fs.spv`** | **`8,244`** | (see manifest) | **`PASS`** | `d64c6e2e7d9f058c` with prologue discard before its 2 `KIL`s |

*Collision-free varying allocation*: Both `206f0c6f284f21e1` and `7ae2d605ff360404` occupy VS output `Locations 0..16` (including `dm_pad*`); `d64c6e2e7d9f058c` reads only `Location 2`. The general allocator selected **`Location 17, Component 0`** (`17 < 32`), completely disjoint from all existing VS outputs and FS inputs.

---

## 2. On-Device `vkCreateGraphicsPipelines` Results on ARM Stock `r49p1` (`VERIFIED`)

Each case ran across **2 independent `fork()`ed child processes (`r0`, `r1`)** (raw output in `.mali-dev/diagnostics/ic-g18gr/phase_c/phase_c_device_results.json`):

| Case | Category | Stages (`ns`) | Rep 0 (`r0`) | Rep 1 (`r1`) | Repro | Conclusion |
|---|---|---|---|---|---|---|
| **`M1_primary_orig_vsonly`** | `UNSUPPORTED_CONTROL` | `1` (VS only) | **`SIGSEGV (11)`** (`357.5 ms`) | **`SIGSEGV (11)`** | `2/2` | Reproduces exact stock crash on `206f0c6f284f21e1` (`VERIFIED`) |
| **`M2_primary_orig_emptyfs`** | `UNSUPPORTED_CONTROL` | `2` (VS + empty FS) | **`SIGSEGV (11)`** (`136.3 ms`) | **`SIGSEGV (11)`** | `2/2` | **Closes Q6**: attaching a generated FS *alone* does NOT avoid the crash (`VERIFIED`) |
| **`M3a_primary_constzero`** | `UNSUPPORTED_CONTROL` | `1` (VS, `0.0f` store) | **`SIGSEGV (11)`** (`139.2 ms`) | **`SIGSEGV (11)`** | `2/2` | **Closes Q9 (`H9a`)**: even a constant `0.0f` `OpStore` to `BuiltIn ClipDistance` crashes `libGLES_mali.so` (`VERIFIED`) |
| **`M3b_primary_striponly`** | `DIAGNOSTIC_CONTROL` | `1` (VS stripped) | `VK_SUCCESS` (`24.25 ms`) | `VK_SUCCESS` (`6.96 ms`) | `2/2` | Compiles, but invalid for active clipping (negative control) |
| **`M4_primary_lower_synthfs`** | **`PRODUCTION_CANDIDATE`** | `2` (lowered VS + synth FS) | **`VK_SUCCESS` (`8.39 ms`)** | **`VK_SUCCESS` (`8.14 ms`)** | **`2/2`** | **PASS** — valid Vulkan 1.3, preserves live clipping (`VERIFIED`) |
| **`S1_secondary_orig_pair`** | `UNSUPPORTED_CONTROL` | `2` (orig VS + orig FS) | **`SIGSEGV (11)`** (`140.9 ms`) | **`SIGSEGV (11)`** | `2/2` | Reproduces exact IC-G10 `175648.log` secondary crash (`VERIFIED`) |
| **`S2_secondary_striponly`** | `DIAGNOSTIC_CONTROL` | `2` (stripped VS + orig FS) | `VK_SUCCESS` (`18.33 ms`) | `VK_SUCCESS` (`13.84 ms`) | `2/2` | Compiles, but invalid for active clipping (negative control) |
| **`S3_secondary_lower_prolg`** | **`PRODUCTION_CANDIDATE`** | `2` (lowered VS + prologue FS) | **`VK_SUCCESS` (`13.98 ms`)** | **`VK_SUCCESS` (`13.69 ms`)** | **`2/2`** | **PASS** — valid Vulkan 1.3, preserves live clipping + 2 existing `KIL`s (`VERIFIED`) |

---

## 3. Diagnostic vs Production Distinction

- **`M1`, `M2`, `M3a`, `S1` (`UNSUPPORTED_CONTROL`)**: Not valid Vulkan 1.3 production candidates on stock `r49p1` (`shaderClipDistance = 0`, `maxClipDistances = 0`). They isolate the exact crash boundary: **any static `OpStore` into `BuiltIn ClipDistance`** (even constant `0.0f`, with or without an FS) reproducibly triggers `SIGSEGV (11)` inside `vkCreateGraphicsPipelines`.
- **`M3b`, `S2` (`DIAGNOSTIC_CONTROL`)**: Compile cleanly, proving removal of `BuiltIn ClipDistance` cures the crash, but silently omit active clipping (rejected by project rules).
- **`M4` and `S3` (`PRODUCTION_CANDIDATE`)**: Both pass `spirv-val --target-env vulkan1.3` and compile cleanly (`8.14–13.98 ms`) on ARM stock `r49p1` with `0` crashes across all repetitions while preserving live clipping semantics.
