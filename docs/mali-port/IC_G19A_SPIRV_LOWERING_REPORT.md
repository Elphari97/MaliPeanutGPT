# IC-G19A — Production SPIR-V `ClipDistance` Lowering Engine Report

- **Date**: `2026-12-07`
- **Branch**: `operation-hyrule-ii`
- **Pre-Implementation Closure Checkpoint**: `a6ec4d7d` (tag `ic-g18gr-closed`)
- **G19A Checkpoint**: `4a470462` (tag `ic-g19a-spv-lowering`)
- **Status**: **`PASS` (`VERIFIED`)**

---

## 1. Implementation Scope & Files

Implemented as plain C11, Vulkan-free SPIR-V binary rewriters inside the existing `vka_spvpatch` subsystem:

- [vka_spvpatch.h](../../dm/gfx/vk_android/vka_spvpatch.h): Public API (`VKA_SPV_CLIP_SUPPORTED_PLANES`, `vka_spv_clip_status`, `vka_spv_clip_info`, `vka_spv_clip_inspect()`, `vka_spv_clip_alloc_loc()`, `vka_spv_clip_lower_vs()`, `vka_spv_clip_synth_fs()`, `vka_spv_clip_inject_fs()`).
- [vka_spvpatch.c](../../dm/gfx/vk_android/vka_spvpatch.c): Complete inspection, dynamic collision-free location allocator, vertex lowering, discard-only FS synthesis, and existing FS prologue injection.
- [t_vk_clip_emu.c](../../dm/gfx/tests/t_vk_clip_emu.c) & [Makefile](../../dm/gfx/tests/Makefile): Deterministic host unit test suite with `spirv-val --target-env vulkan1.3` validation.

---

## 2. Architecture & Semantic Guarantees

1. **Inspection (`vka_spv_clip_inspect`)**:
   - Explicitly separates `VKA_SPV_CLIP_NONE`, `VKA_SPV_CLIP_SUPPORTED`, `VKA_SPV_CLIP_UNSUPPORTED`, and `VKA_SPV_CLIP_ERROR` (malformed/truncated SPIR-V is never misclassified as `NONE`).
   - Computes function reachability from `OpEntryPoint` via `OpFunctionCall` fixed-point traversal; rejects unreachable `ClipDistance` accesses fail-closed.
   - Correctly distinguishes unreferenced GLSL `gl_PerVertex` members (`ClipDistance`/`CullDistance` with 0 capabilities and 0 accesses, as present in `SPV_TRI_VERT`, `SPV_PASS_GEOM`, and standard non-clipping titles like FC27) as `VKA_SPV_CLIP_NONE`, while catching both runtime stores and constant-`0.0f`-only stores (`M3a`-style, proven to crash ARM stock `r49p1`).
   - Recursively computes Vulkan varying location and component occupancy across scalars (incl. 64-bit), vectors (incl. `dvec3`/`dvec4`), matrices (`mat4`), constant-length arrays (`vec4[3]`), and structs / interface blocks with explicit or sequential `Location` / `Component` decorations.
   - Audits fragment shader execution modes and side effects: `EarlyFragmentTests`, fragment shader interlocks (`PixelInterlock*`, `SampleInterlock*`, `ShadingRateInterlock*`, `OpBeginInvocationInterlockEXT`), `OpControlBarrier`, `FragDepth`/`DepthReplacing`, implicit/explicit derivatives, storage/atomic writes, and `GroupNonUniform*` subgroup ops.
2. **Dynamic Location Allocation (`vka_spv_clip_alloc_loc`)**:
   - Computes `occ = vs_info->out_loc_mask | fs_info->in_loc_mask` and selects the lowest free whole `Location` within `min(maxVertexOutputComponents, maxFragmentInputComponents) / 4` (never hardcodes `Location 17`). Whole-location allocation prevents interpolation-qualifier and numeric-type packing conflicts.
3. **Vertex Shader Lowering (`vka_spv_clip_lower_vs`)**:
   - Bounded to static plane 0 (`VKA_SPV_CLIP_SUPPORTED_PLANES = 0x01u`); data structures and loops carry `plane_mask` for future validated multi-plane expansion.
   - Preserves original `ClipDistance` arithmetic, `gl_Position`, `Invariant` decorations, existing varyings, and control flow.
   - Handles both `gl_PerVertex` block member and standalone `BuiltIn ClipDistance` variables.
   - Removes `OpCapability ClipDistance` and `ClipDistance` member only when provably safe (trailing member, non-shared struct, no initializer, no reads/escapes). Never strips `OpCapability CullDistance`, standalone `CullDistance` variables, or accessed `CullDistance` members; rejects any active or capability-declared `CullDistance` fail-closed.
   - Redirects all stores to active plane 0 (including prologue `0.0f` init stores) to `Output Location L Component 0` so conditional writes remain well-defined.
4. **Synthesized Fragment Shader (`vka_spv_clip_synth_fs`)**:
   - Emits minimal valid SPIR-V 1.3 Fragment Shader (`OriginUpperLeft`, no color outputs, no `FragDepth`, no `EarlyFragmentTests`, no descriptors) executing `OpKill` on `OpFUnordLessThan(d, 0.0f)`.
5. **Existing Fragment Shader Prologue Injection (`vka_spv_clip_inject_fs`)**:
   - Injects prologue discard at the start of `main()` strictly after all Function-scope `OpVariable` declarations and before the first executable instruction.
   - Rewrites any `OpPhi` predecessor referencing `%entry_lbl` inside `main()` to `%keep_lbl` so SSA/CFG validity is preserved across arbitrary control flow.
   - Reuses existing `f32`/`bool`/`Input f32*`/`0.0f` declarations (synthesizing missing ones for integer-only shaders) and preserves all existing `OpKill`s, descriptors, outputs, and entry-point names.
   - Fail-closed rejection of `EarlyFragmentTests`, interlocks, `OpControlBarrier`, `ClipDistance`/`CullDistance` reads, and colliding input locations.

---

## 3. Host Verification & Offline `spirv-val` Results (`VERIFIED`)

Executed in WSL2 Linux with `gcc -std=c11 -O1 -g -Wall -Wno-unused-function -fsanitize=address,undefined` and `DM_CLIP_REQUIRE_VAL=1` (`spirv-val --target-env vulkan1.3`):

| Test Suite | Result | Details |
|---|---|---|
| `dm/gfx/tests/t_vk_clip_emu.c` | **`PASS` (`0` failures)** | `19/19` `spirv-val --target-env vulkan1.3` checks PASS; `0` ASan/UBSan/leak errors |
| `dm/host/tests/t_android_spvpatch.c` | **`PASS` (`ok`)** | Zero regression in existing `vin`/`fout`/`narrow`/`gs_claim`/`gs_link`/`pool_fb`/`table_pool`/`quad_shfl` rewriters |
| NDK `aarch64-linux-android33-clang -O2 -Wall` | **`PASS`** | `0` errors, `0` warnings on `vka_spvpatch.c` |

Covered test cases in `t_vk_clip_emu.c`:
- Unreferenced `gl_PerVertex` non-clipping shaders (`SPV_TRI_VERT`, `SPV_TRI_FRAG`, `SPV_PASS_GEOM`) → `VKA_SPV_CLIP_NONE`.
- Synthetic static plane-0 VS (with and without `OpCapability ClipDistance`), standalone `BuiltIn ClipDistance` VS, and `M3a`-style const-zero-only VS → lowered, validated, deterministic byte-for-byte.
- Real HLE target specimens from `.mali-dev/diagnostics/ic-g18gr/phase_c/spv`:
  - Primary VS `206f0c6f284f21e1`: inspected `SUPPORTED` (`out_loc_mask` `0..16`, dynamically allocated `Location 17`), lowered VS + synthesized FS passed `spirv-val` and determinism checks.
  - Secondary VS `7ae2d605ff360404` + FS `d64c6e2e7d9f058c`: dynamically allocated `Location 17`, lowered VS + prologue-injected FS preserved all 3 existing `OpKill`s (`3 -> 4`), passed `spirv-val` and determinism checks.
- Synthesized FS across locations `0`, `4`, `17`, `31` + rejection of invalid mask/location.
- Existing FS injection with Function-scope `OpVariable` + `OpPhi` referencing `%entry_lbl` + existing `OpKill`, integer-only FS (no `f32`/`bool` types), and `SPV_TRI_FRAG`.
- Multi-location occupancy (`mat4` at `0..3`, `vec4[3]` at `4..6`, struct block at `8..9`, FS input at `7` → dynamically allocated `10`; `max_locs=10` → `-1`; colliding locations rejected).
- Fail-closed rejection suite: active plane 1, OOB plane 8, dynamic indexing, `OpCapability CullDistance`, `CullDistance` store, standalone `CullDistance` variable, `ClipDistance` read/escape, non-trailing `ClipDistance` member, Geometry stage clip, `EarlyFragmentTests`, `PixelInterlockOrderedEXT`, `OpControlBarrier`, FS `ClipDistance` read.
- Malformed/truncated inputs (`NULL`, short len, bad magic, huge bound `0x7fffffff`, zero-length inst, truncated inst, missing entry point) → all `VKA_SPV_CLIP_ERROR`.

*Note*: Offline `spirv-val` validation is reported separately from runtime Vulkan validation (which remains unexecuted on device until G19C/G19D).

---

## 4. Documented Limitations

- **Nonfinite `NaN` ClipDistance (`VERIFIED` IC-G18G-R Phase D limitation)**: Retained honestly without speculative NaN sanitization; ARM stock Mali `r49p1` does not discard `NaN` smooth varyings even with `OpFUnordLessThan`.
- **Guest Semantics (`SUPPORTED INFERENCE`)**: Effective `0x650 = 0` (`CLIP`) on Horizon OS remains supported inference grounded in NVIDIA `GM20B` `sw_method_init.bin` (`idx=1176`), `deko3d`, and IC-G18F `subsdk0` capture.
- **Scope**: Static plane 0, single-sample, no intermediate GS/TCS/TES, no `CullDistance`, no `EarlyFragmentTests`, no FS interlocks or control barriers.
