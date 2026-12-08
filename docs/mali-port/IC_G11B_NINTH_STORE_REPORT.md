# IC-G11B — The Ninth Store

**CASE B — Meaningful nonzero store.** The ninth store writes a runtime FP32 clipping-plane distance to `gl_PerVertex.ClipDistance[0]`. It can produce negative, zero, or positive values. The current NOCLIP analyzer correctly refuses to remove it. The IC-G10 transform let the first pipeline compile and removed an observable shader output. The game still crashes on stock Mali.

## Session recovery

The checkout was `operation-hyrule-ii` at `a8969569` (`h2b-eclipse-validated`), following `0343c916` (`h2a-writeback-validated`) and `b828064b` (`fidelity-unified-checkpoint`). The index was clean. Diagnostic changes were already present in `vka.h`, `vka_ctl.c`, `vka_dev.c`, `vka_pso.c`, `vka_shader.c`, `dm/host/crash.c`, and `docs/env_switches.tsv`, with untracked breadcrumb source and IC reports. No IC-G10 NOCLIP source commit or tag was found in the inspected refs, reflogs, or stash. The current implementation is working-tree code. The historical implementation was located in the archived IC-G10 host binary. IC-G11B preserved the production changes and the existing index.

| Evidence | Verified outcome |
|---|---|
| Stock `172030.log`, lines 770–779 | Module dump and in-flight stage share the same handle. `vkCreateGraphicsPipelines` had one VS (`206f0c6f284f21e1`), no FS, zero color attachments, D24_UNORM_S8_UINT (`129`) depth and stencil, and a true null pipeline cache. SIGSEGV at `0x18`, `libGLES_mali.so+0x1f810f0` PC and `+0x1f810cc` LR. |
| Stock `172856.log`, lines 762–772 | NO-PAD removed 17 outputs (`6692 → 5576` bytes). The transformed handle was used and the same crash persisted. |
| Faux123 `172400.log`, lines 714–719 | The byte-identical original compiled with no FS via the PanVK graphics pipeline library path (0.8 ms). Different driver and pipeline path from stock. |
| Stock `175648.log`, lines 829–846 | IC-G10 created the NOCLIP module (`6692 → 6264` bytes, two members and nine stores removed, `res=0`) and logged pipeline creation in 6.2 ms. The subsequent in-flight two-stage pipeline faulted at the same driver offsets. |
| Other historical controls | IC-E and IC-G9 reports document ASTC, RAM Saver, compute lane, async PSO, prewarm, encoder, replay worker and feedback controls. IC-G9B records static vertex input (`vin=1`, `dyn=20`). None resolved the crash in those reports. The raw `173537.log` and `175104.log` and several earlier test logs were unavailable, so those runs could not be independently audited here. |
| IC-G11 and IC-G11A | The handover and IC-G11 report cite `180321.log` (`read_or_escape`). The handover quotes `181110.log` lines 1166–1168 with the 6692-byte module, `nonzero_write`, and the same SIGSEGV address. The standalone raw logs and a hash of the IC-G11A on-device dump were unavailable. IC-G11B independently reproduced `nonzero_write` with current C and the verified stock specimen. |

## Artifacts and validation

Paths in the first table are relative to `.mali-dev/diagnostics/`. The reference tools were under Android NDK `28.2.13676358/shader-tools/windows-x86_64`. `spirv-val.exe --version` reported `SPIRV-Tools v2022.4 ndk-r27-beta1`. Each row passed `spirv-val.exe --target-env vulkan1.3` with exit 0 and no diagnostic. No module was repaired or reconstructed.

| Artifact | Bytes | SHA-256 |
|---|---:|---|
| `ic-g6/stock-r49p1/206f0c6f284f21e1_v0_6692.spv`, stock runtime dump | 6692 | `220901541DE62A6F0654088EAB99B76A969260AF5D2967F4B744083A9F8D83BF` |
| `ic-g6/faux123/206f0c6f284f21e1_v0_6692.spv`, Faux123 runtime dump | 6692 | `220901541DE62A6F0654088EAB99B76A969260AF5D2967F4B744083A9F8D83BF` |
| `ic-g10/206f0c6f284f21e1_noclip.spv`, archived IC-G10 offline specimen | 6264 | `9B8AE5836057D6A5169D49277A2B95FC1338FB2312FD3F399007A190065D69FD` |

IC-G10 identifies the 6264-byte file as its pre-build validation specimen. The runtime log corroborates size and removal counts, and the APK machine code corroborates the transformation. The runtime log records no digest of the transformed bytes.

| Archived diagnostic APK under `.mali-dev/artifacts/` | SHA-256 of APK | SHA-256 of packaged arm64 `libnxhost.so` |
|---|---|---|
| `MaliPeanutGPT-0.18-icg10-diagnostic-debug.apk` | `55369E4F9C1F98DD47578BED33E9F892D339282AF746C29FFF14EB1DA2387263` | `B1934253BA0F7F1BB739F7A2FF5C02989324B4E001F1949EA542B12C839FEBF9` |
| `MaliPeanutGPT-0.19-icg11-diagnostic-debug.apk` | `E34B9486888C9DA0EC8BFC7CEE20B13116312F4A842B767A31D22F06D9352E74` | `03B5EEC0C15FEB0BC16D926840E6981399AF02C54C06CC74B5E7E7999E4BEC8F` |
| `MaliPeanutGPT-0.19.1-icg11a-diagnostic-debug.apk` | `B49FC4225FCD7D4E1AD1318C25FDD170582D9079446DFD8360DFA99FF590F64F` | `00168711B4232DAB2C61795B362011B0A10B0CCBC1F31F04C4D8037555474CA2` |

Both newer hosts contain the rejection format and both reason strings. Their hashes distinguish the builds. The IC-G11A host was inspected as a packaged binary. Full source-to-APK correspondence and installed device identity were unavailable.

`.mali-dev/diagnostics/ic-g11b/` contains fresh `spirv-dis --raw-id --offsets` output (`original.spvasm` and `ic-g10-archived.spvasm`), the raw-word comparison (`instruction-diff.txt`), host excerpts, and the offline replay. The instruction comparison ignored offsets and matched full instruction words in order. Both five-word headers were identical. Of 349 original instructions, 22 were removed (two names, two member decorations, nine access chains, nine stores). The sole replacement shortened `%28 = OpTypeStruct %5 %4 %25 %27` to `%28 = OpTypeStruct %5 %4`. The remaining instruction words are identical and in the same order, including the entry interface, dead array types, ninth-store arithmetic, and position/padding stores. The delta is 107 words, or 428 bytes.

### Historical implementation

The IC-G10 host is stripped. Its unique transform log string at ELF virtual address `0xc102d` is referenced at `0x790348–0x79034c`. The routine around that reference handles BuiltIn decorations `3` and `4` (`0x78feb4–0x78fedc`), resolves the Output struct pointer and variable (`0x78ff68–0x78ffe4`), and builds the drop list from direct `OpAccessChain` IDs with constant member indices (`0x790044–0x790100`). It drops names/decorations and shrinks the struct (`0x7901c4–0x790248`). Its `OpStore` branch (`0x790294–0x7902d0`) loads only the pointer operand at instruction byte `+4`, checks it against the drop list, increments the count on a match, and skips the instruction. It never fetches the value operand at byte `+8` in that branch. This recovers the relevant shipped behavior from the APK. The historical C text remains unavailable. The archived module directly corroborates the machine-code behavior.

## Removed stores

Store index is 1-based within the removals, with ordinal among all original `OpStore` instructions in parentheses. Offsets are zero-based from the module start, including the five-word header. `%132` is `OpTypePointer Output %4`, where `%4 = OpTypeFloat 32`. Base `%31` is `OpVariable %29 Output`, `%29` points to `%28`, and member `2` is `%25`, an array of eight FP32s. Every path below is one `OpAccessChain`, with both signed 32-bit constant index IDs shown.

| Index | Store word (byte) | Opcode | Pointer and type | Base | Full path (IDs → indices) | Member / element | ID, type, defining instruction and provenance | Zero proof | Pointer / value uses | Origin | Effect of removing this store |
|---:|---|---|---|---|---|---|---|---|---|---|---|
| 1 (23) | 754 (`0x0bc8`) | `OpStore` (62) | `%143 : %132` | `%31` | `%31[%139][%135] → [2][0]` | ClipDistance / 0 | `%137 : %4 = OpConstant %4 0` (`0x00000000`) | Proven FP32 +0.0 | Pointer only this store. Shared zero has other uses. | Translator initialization | Individually redundant. Store 9 overwrites element 0 in the same block before return. |
| 2 (24) | 763 (`0x0bec`) | `OpStore` (62) | `%144 : %132` | `%31` | `%31[%139][%131] → [2][1]` | ClipDistance / 1 | `%137 : %4 = OpConstant %4 0` (`0x00000000`) | Proven FP32 +0.0 | Pointer only this store. Shared zero has other uses. | Translator initialization | Final neutral distance. Deleting just the store would leave a declared output element unwritten. |
| 3 (25) | 772 (`0x0c10`) | `OpStore` (62) | `%145 : %132` | `%31` | `%31[%139][%139] → [2][2]` | ClipDistance / 2 | `%137 : %4 = OpConstant %4 0` (`0x00000000`) | Proven FP32 +0.0 | Pointer only this store. Shared zero has other uses. | Translator initialization | Same final neutral distance behavior as store 2. |
| 4 (26) | 781 (`0x0c34`) | `OpStore` (62) | `%146 : %132` | `%31` | `%31[%139][%141] → [2][3]` | ClipDistance / 3 | `%137 : %4 = OpConstant %4 0` (`0x00000000`) | Proven FP32 +0.0 | Pointer only this store. Shared zero has other uses. | Translator initialization | Same final neutral distance behavior as store 2. |
| 5 (27) | 790 (`0x0c58`) | `OpStore` (62) | `%148 : %132` | `%31` | `%31[%139][%147] → [2][4]` | ClipDistance / 4 | `%137 : %4 = OpConstant %4 0` (`0x00000000`) | Proven FP32 +0.0 | Pointer only this store. Shared zero has other uses. | Translator initialization | Same final neutral distance behavior as store 2. |
| 6 (28) | 799 (`0x0c7c`) | `OpStore` (62) | `%150 : %132` | `%31` | `%31[%139][%149] → [2][5]` | ClipDistance / 5 | `%137 : %4 = OpConstant %4 0` (`0x00000000`) | Proven FP32 +0.0 | Pointer only this store. Shared zero has other uses. | Translator initialization | Same final neutral distance behavior as store 2. |
| 7 (29) | 808 (`0x0ca0`) | `OpStore` (62) | `%152 : %132` | `%31` | `%31[%139][%151] → [2][6]` | ClipDistance / 6 | `%137 : %4 = OpConstant %4 0` (`0x00000000`) | Proven FP32 +0.0 | Pointer only this store. Shared zero has other uses. | Translator initialization | Same final neutral distance behavior as store 2. |
| 8 (30) | 817 (`0x0cc4`) | `OpStore` (62) | `%154 : %132` | `%31` | `%31[%139][%153] → [2][7]` | ClipDistance / 7 | `%137 : %4 = OpConstant %4 0` (`0x00000000`) | Proven FP32 +0.0 | Pointer only this store. Shared zero has other uses. | Translator initialization | Same final neutral distance behavior as store 2. |
| 9 (36) | 1621 (`0x1954`) | `OpStore` (62) | `%362 : %132` | `%31` | `%31[%139][%135] → [2][0]` | ClipDistance / 0 | `%359 : %4 = OpFAdd %4 %345 %358`. Complete dependencies below. | Runtime value unknown for recorded draw. Can be nonzero of either sign. | Pointer and value each used only by this store. Output carries the value to clipping. | Guest attribute semantics | Removes the final computed distance. Can change primitive clipping and downstream coverage. |

No access reaches CullDistance member 3. The shared `%137` constant also supplies three Position initializers and three components of `%364 = OpConstantComposite %5 %137 %137 %137 %134`, the padding vector `(0,0,0,1)`. The fourth component is `%134 = OpConstant %4 1`. No removed pointer is loaded, copied, passed, stored as a value, or used as an access-chain base. Integer zero `%135` is an index. The stored zero is scalar FP32 `%137`. The padding composite is outside the removed set.

### Complete value provenance for store 9

`%362 = OpAccessChain %132 %31 %139 %135` is at word 1615 (`0x193c`). `%359` is defined at word 1601 (`0x1904`). Its complete backward slice is below. `A` is Location 0 input `%24`. `B` and `C` are Uniform descriptor set 0 bindings 1 (`%19`) and 2 (`%21`). `B[n].c` and `C[n].c` abbreviate the full access path `[0][n][c]` through `%16` (one array of 4096 `vec4`s). Indices are ordinary integer `OpConstant`s, including `%162=60`, `%173=72` and `%290=122`. Parenthesized IDs in the load table are the defining access chains.

| Source | FP32 load IDs and pointer IDs |
|---|---|
| `A` | `A.y=%157(%156)`, `A.x=%159(%158)`, `A.z=%161(%160)` |
| `B` | `B[60].x/y/z=%165(%164)/%183(%182)/%217(%216)`, `B[72].x/y/z=%175(%174)/%209(%208)/%236(%235)`, `B[122].x/y/z/w=%292(%291)/%316(%315)/%343(%342)/%358(%357)` |
| `C` | `C[1].x/y/z=%168(%167)/%186(%185)/%220(%219)`, `C[2].x/y/z=%203(%202)/%213(%212)/%230(%229)`, `C[3].x/y/z=%191(%190)/%195(%194)/%199(%198)`, `C[4].x/y/z=%225(%224)/%243(%242)/%251(%250)`, `C[5].x/y/z=%172(%171)/%207(%206)/%234(%233)` |

All arithmetic is scalar FP32. `fma` denotes the actual `OpExtInst %4 %180 Fma` (`%180 = GLSL.std.450`). `+`, `*` and unary `-` denote distinct `OpFAdd`, `OpFMul` and `OpFNegate` instructions. `%178` is a literal FP32 `2097152.0`.

```text
%166 = -%165        %184 = -%183        %218 = -%217
%170 = %168 + %166  %188 = %186 + %184  %222 = %220 + %218
%176 = %172 + %175  %210 = %207 + %209  %237 = %234 + %236
%181 = fma(%170, %178, %176)
%240 = fma(%188, %178, %210)
%256 = fma(%222, %178, %237)
%246 = load %50 (Function FP32 local, sole preceding store writes %181)

%192 = %157 * %191  %196 = %157 * %195  %200 = %157 * %199
%205 = fma(%159, %203, %192)
%215 = fma(%159, %213, %196)
%232 = fma(%159, %230, %200)
%227 = fma(%161, %225, %205)
%245 = fma(%161, %243, %215)
%253 = fma(%161, %251, %232)
%248 = %246 + %227  %259 = %240 + %245  %270 = %256 + %253

%293 = %248 * %292
%318 = fma(%259, %316, %293)
%345 = fma(%270, %343, %318)
%359 = %345 + %358
```

Each input and uniform is a runtime load. As a mathematical witness, zero the listed FP32 input/uniform leaves except `B[122].w = -1.0`. The dependency chain through `%345` is zero and `%359` is `-1.0`. Using `+1.0` yields `+1.0`. Neither witness claims to represent the live draw. The compiler artifact provides no fixed sign or value. `OpCopyObject`, `OpPhi`, `OpCompositeConstruct`, `OpInBoundsAccessChain`, `OpPtrAccessChain` and `OpConstantNull` are absent. The only `OpCompositeExtract` and `OpSelect` instructions are in the subsequent Position.z epilogue and do not contribute to the clip distance.

## Current production rejection

`pstate_fill()` in [vka_pso.c](../../dm/gfx/vk_android/vka_pso.c#L479) selects NOCLIP for an ARM proprietary driver, a non-mesh vertex stage, no integer vertex-input variant and opt-in `DM_VK_VS_NOCLIP=1`. The current gate does not require a vertex-only pipeline. [`vka_shader_noclip_module()`](../../dm/gfx/vk_android/vka_shader.c#L703) checks its per-shader cache, obtains the base words through `lib_words()` and calls `prep_words()` (lines 719–725). The base-module creation/dump path runs those same word-preparation calls for this vertex variant (lines 547–570).

1. Lines 728–740 read `OpCapability` and `OpMemberDecorate`. The preconditions are satisfied on the specimen. `st_id=28`, `clip_m=2` and `cull_m=3`.
2. Lines 741–747 resolve `%29` as the Output pointer to `%28`, then `%31` as its Output variable. Lines 748–767 check `OpAccessChain` opcode 65, compare `w[i+3]` to base 31 and resolve `w[i+4]` (here `%139`) through integer `OpConstant` to member 2. Nine pointer result IDs enter `drop_ac`.
3. Lines 768–792 encounter the eight FP32 zero stores first and accept their direct `OpConstant` representation. The first failed check is word 1621, `OpStore %362 %359`. `w[i+1]=362` matches the drop list. `w[i+2]=359` refers to `OpFAdd` (opcode 129), so neither recognized constant form applies.

```c
uint32_t val_id = w[i + 2]; int is_zero = 0;
/* Inside the defining-instruction scan, lines 778–779 */
if (kop == 46 && klen >= 3 && w[k + 2] == val_id) { is_zero = 1; break; }
if (kop == 43 && klen >= 4 && w[k + 2] == val_id && w[k + 3] == 0u) { is_zero = 1; break; }
/* After the scan, line 782 */
if (!is_zero) { rej = "nonzero_write"; break; }
```

4. Lines 793–800 log the rejection, cache the fallback, and return `vka_shader_module(s, DMSH_VK_MOD_BASE)`. `nonzero_write` means the analyzer failed to prove zero. In this case it is a conservative rejection of real runtime arithmetic with possible nonzero results, with correct pointer, member, type and operand indices.

`replay.py` compiled the exact current C function body in isolation, supplying archived words at the post-preparation boundary and stubbing only the surrounding module/cache dependencies. It returned the base variant with `nonzero_write` and zero calls to the mock shader-module creator. The already transformed control returned `no_builtins`. This confirms the current analyzer on the archived input without a driver or APK run.

## Translator provenance and semantic safety

- [Program.cs](../../dm/gfx/tools/dmsh_xlate/Program.cs#L253) selects SPIR-V/Vulkan translation. Vendored Ryujinx [`DeclarePerVertexBlock()` and `CreatePerVertexStructType()`](../../dm/third_party/ryujinx/src/Ryujinx.Graphics.Shader/CodeGen/Spirv/Declarations.cs#L471) emit a per-vertex block for VTG and declare both the eight-element ClipDistance and one-element CullDistance as part of the struct, regardless of individual member use.
- [`InitializeVertexOutputs()`](../../dm/third_party/ryujinx/src/Ryujinx.Graphics.Shader/Translation/Translator.cs#L304) emits all eight `0f` distance stores only if `context.Program.ClipDistancesWritten != 0`. The mask is set by [`Decoder.SetUserAttributeUses()`](../../dm/third_party/ryujinx/src/Ryujinx.Graphics.Shader/Decoders/Decoder.cs#L479) on tracked stores, including the Ampere dispatch in [DecoderAmpere.cs](../../dm/third_party/ryujinx/src/Ryujinx.Graphics.Shader/Decoders/DecoderAmpere.cs#L253). The eight observed initializers match that emitted pattern.
- Guest attribute stores follow [`AAst()`](../../dm/third_party/ryujinx/src/Ryujinx.Graphics.Shader/Instructions/InstEmitAmpereMem.cs#L308) through [`EmitAst()`](../../dm/third_party/ryujinx/src/Ryujinx.Graphics.Shader/Instructions/InstEmitAttribute.cs#L117) to [`AttributeMap.GenerateAttributeStore()`](../../dm/third_party/ryujinx/src/Ryujinx.Graphics.Shader/Instructions/AttributeMap.cs#L195). The static map [at line 73](../../dm/third_party/ryujinx/src/Ryujinx.Graphics.Shader/Instructions/AttributeMap.cs#L73) maps guest output attribute `0x2c0` to `ClipDistance[0]`. [`IoMap.GetPerVertexStructFieldIndex()`](../../dm/third_party/ryujinx/src/Ryujinx.Graphics.Shader/CodeGen/Spirv/IoMap.cs#L117) selects field 2. [SPIR-V lowering](../../dm/third_party/ryujinx/src/Ryujinx.Graphics.Shader/CodeGen/Spirv/Instructions.cs#L2327) prepends the field index when building the access chain. This is consistent with the live register-derived output in store 9. No exact guest opcode PC or register binding was recovered from the archived module.
- [`spvn.c:init_outputs()`](../../dm/gfx/tools/vk_android_spv_native/spvn.c#L918), called by [vk_android_build.py](../../dm/gfx/tools/vk_android_build.py#L737), initializes location-based vec4 outputs and creates `dm_pad*` variables. Those are the 17 separate padding stores. [`strip_unused_caps()`](../../dm/gfx/tools/vk_android_spv_native/spvn.c#L532) covers Float64, interlock, and subgroup capabilities. It does not remove ClipDistance or CullDistance. The vendored [SPIR-V generator](../../dm/third_party/ryujinx/src/Ryujinx.Graphics.Shader/CodeGen/Spirv/SpirvGenerator.cs#L46) emits the general capabilities, with no ClipDistance/CullDistance capability emission found in the inspected backend.
- The original entry point is `OpEntryPoint Vertex %34 "main" %24 %31 %366 … %382`, with all 17 IDs from `%366` to `%382` enumerated. Its capabilities are Shader, ImageBuffer, ImageGatherExtended, ImageQuery, SampledBuffer and DrawParameters. Despite the absent ClipDistance and CullDistance capabilities, the original interface explicitly includes the decorated output block and executes the live store. A module validation pass cannot certify actual stock driver feature/limit support or draw equivalence.

The first pipeline has no subsequent shader stage. Its vertex stage is still consumed by fixed-function primitive clipping. Negative clip distances can exclude vertices or parts of primitives, including in a depth-only pipeline. Zeros in elements 1–7 are neutral, and CullDistance has no direct store in this specimen. IC-G10 removes the active plane along with the other declarations and writes. Rendering equivalence therefore cannot be claimed. Actual draw values, guest clip-plane enable state and stock driver behavior on a working pipeline are unrecorded. [Vulkan ClipDistance](https://docs.vulkan.org/refpages/latest/refpages/source/ClipDistance.html) · [Vulkan primitive clipping](https://docs.vulkan.org/spec/latest/chapters/vertexpostproc.html#vertexpostproc-clipping).

## Secondary pipeline

Stock `175648.log` lines 839–846 tie the faulting two-stage pipeline to VS `7ae2d605ff360404` (11956 bytes) and FS `d64c6e2e7d9f058c` (8108 bytes). Both module creations returned success. The crash occurs during graphics pipeline creation. Faux123 `172400.log` line 719 reports the same hash pair linked in 12.0 ms. Neither shader binary was found in the checked archives. The log evidence does not establish a shared ClipDistance/CullDistance pattern, the stock module contents, or the cause of the secondary crash.

## Decision and IC-G12 boundary

**CASE B.** IC-G10 removed eight synthetic zero initializers plus one guest-derived, possibly negative ClipDistance write. Historical claims of a CullDistance store or nine zero stores are contradicted by the binary diff. The IC-G11A refusal preserves the live output. The two-member transform remains evidence of a driver-sensitive change, with its individual crash trigger and rendering consequences still unresolved.

**Proposed IC-G12, pending explicit authorization.** First recover the existing raw `181110.log` and, if saved, its shader dump for hash comparison. For technical triage, use the project’s existing Vulkan feature reporting path in `vka_dev.c` and a read-only stock-device capability record to establish `shaderClipDistance`, `shaderCullDistance`, `maxClipDistances`, `maxCullDistances` and `maxCombinedClipAndCullDistances`. Compare those to the guest clip-plane state and the translated interface before deciding whether a translator capability/interface correction is warranted. Preserve the live store and the current NOCLIP eligibility rules. Obtain existing secondary modules if they surface. No new instrumentation, device changes or APK build was performed in IC-G11B.

Remaining evidence gaps are the raw IC-G11/IC-G11A logs, transformed runtime hash, precise build-source identity, exact guest opcode PC, actual draw values and clip-enable state, queried stock feature/limit values, and both secondary modules. The offline evidence is sufficient for the store classification. It leaves driver root cause and playability open.

The four IC-G11B documents passed targeted link checks. The repository-wide documentation suite passed 9 of 11 tests with UTF-8 and workspace-local temporary files. The two failures are the credits link in `peanuts/docs/CONTRIBUTORS.md` and the generated `docs/agents/game-patches.md` index.

