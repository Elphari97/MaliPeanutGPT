# IC-G18C — Native controls and guest semantics

**Device experiments complete.** N1, N1c, U1 and Uc **PASS** on both drivers. N2 **PASS** on Faux123 and **FAIL** on PanVK G925. The result depends on the tested pipeline configuration. Guest enable and CLIP/CULL operation, production equivalence, crash causality and Vulkan runtime validation remain **UNKNOWN**.

## Workstream 1 — Native clipping controls

### Historical A/D audit

Both A (Faux123 v1.1.9 `609e653f61`) and D (PanVK G925 `58f2c55854`) used one vertex stage and no fragment stage for pipeline masks `0`, `1`, `3`. Both advertised `shaderClipDistance=1`, `shaderCullDistance=1` and limits `8/8/8`. The logged successful device creation used clip `1`, cull `0`, GPL `0`. The source value-initializes raster state, leaving rasterizer discard, depth clamp, cull mode and depth bias off. The pipelines use triangle lists, fill, a 128 × 128 viewport/scissor, one sample, no color, D24S8, depth clear 0, GEQUAL and depth writes on, stencil off. The source explicitly submits each triangle and copies the depth aspect after a transfer barrier and fence. Prior observations remain A/D **FAIL**, B/C/E **PASS** under their standalone criteria. [A log](../../.mali-dev/diagnostics/ic-g18/run-20261205-203249-354/A-driver.log#L2) · [D log](../../.mali-dev/diagnostics/ic-g18/run-g18de-20261206-025753-500698/direct/D/0/driver.log#L4) · [Raster and depth setup](../../dm/tools/diagnostics/ic_g18_depth.cpp#L317) · [A–E results](IC_G18B_EMULATION_EQUIVALENCE_REPORT.md)

The synthetic mask-0 VS has no `ClipDistance` declaration. Native mask-1 and mask-3 VS modules include `OpCapability ClipDistance`, output member 1 decorated `BuiltIn ClipDistance`, and output block `%13` in the entry-point interface. They declare an array of one and two FP32 elements respectively. Each entry point has one block with unconditional stores at index 0, or indices 0 and 1, from the matching distance attribute components before `OpReturn`. No `CullDistance` output is present. The existing offline validation and the new Vulkan 1.3 validation agree. The source and logs show the prerequisites reviewed here, with full runtime valid-use status **UNKNOWN**. Vulkan defines user clipping from the last pre-raster stage and its declared clip-distance array. A fragment shader may consume that built-in. A/D pipeline success alone did not establish clip coverage. [Mask 1 disassembly](../../.mali-dev/diagnostics/ic-g18/inputs/native1.vs.dis.spvasm#L6) · [Mask 3 disassembly](../../.mali-dev/diagnostics/ic-g18/inputs/native3.vs.dis.spvasm#L52) · [Vulkan ClipDistance](https://docs.vulkan.org/refpages/latest/refpages/source/ClipDistance.html) · [Primitive clipping](https://docs.vulkan.org/spec/latest/chapters/vertexpostproc.html#vertexpostproc-clipping)

### New controls and analytical expectations

The isolated harness derives from the IC-G18B direct-ICD build. It preserves the depth state, position and distance streams, triangle commands, viewport, readback packing and original CPU oracle. Faux uses its previously working hook and PanVK G925 uses its previously verified direct standalone ICD. The runner checks exact filenames, host and device hashes, actual mapped library path, Vulkan driver ID/revision, G925 device and advertised/created features. All variants keep `shaderClipDistance` enabled on capable devices, including the unclipped controls, so removing the VS clipping interface is the only clipping-state difference in those controls. The Vulkan 1.3 build and seven shader modules passed offline validation. [Harness diff](../../.mali-dev/diagnostics/ic-g18c/harness.diff) · [Exact compile and SPIR-V commands](../../.mali-dev/diagnostics/ic-g18c/offline.log) · [Runner](../../.mali-dev/diagnostics/ic-g18c/run.py) · [Comparator](../../.mali-dev/diagnostics/ic-g18c/compare.py)

| Variant | Vertex path | Fragment path | Attachments and expectation |
|---|---|---|---|
| N1 | Original mask-specific native VS | Empty FS | Original D24S8 and original clipped reference |
| N1c | Same native VS | Constant diagnostic FS `(11, 22)` | D24S8 plus `R32G32_SFLOAT` color, matched to N2 except for the FS input and output value |
| N2 | Same native VS | Explicitly sized `ClipDistance` input read into RG32F output, or constant FS for mask 0 | Same attachments and state as N1c. D24 still checked against the unchanged clipped reference. Color clear `(-99, -99)` distinguishes untouched pixels. The positive control expects `(1, 0)` on covered samples, and the zero control expects `(0, 0)`. |
| U1 | Original mask-0 VS for all cases | Empty FS | D24S8. Use the geometry-only CPU reference by passing mask 0 for the same vertices. |
| Uc | Original mask-0 VS for all cases | Constant diagnostic FS | Same color/depth state as N1c/N2. Use the geometry-only reference. |

The color pair uses no blending, no shader depth writes, no forced early tests and no discard. The only color reads are the post-render copies. The color attachment is diagnostic. Its setup can affect driver pipeline selection, so N2 is interpreted against N1c and Uc. N1 preserves the original depth-only attachment configuration. D24 expected values for both color variants remain independent of their color outputs. [N2 one-plane SPIR-V](../../.mali-dev/diagnostics/ic-g18c/inputs/consume1.fs.spvasm#L7) · [N2 two-plane SPIR-V](../../.mali-dev/diagnostics/ic-g18c/inputs/consume3.fs.spvasm#L37)

| Case | Expected clipped samples | Expected unclipped samples |
|---|---:|---:|
| Disabled plane with negative distances | 4315 | 4315 |
| All positive | 4315 | 4315 |
| All negative | 0 | 4315 |
| All zero | 4315 | 4315 |
| Crossing | 2371 | 4315 |
| Crossing with unequal positive `w` | 1145 | 4315 |
| Two planes | 1050 | 4315 |
| Overlap | 5125 | 5125 |

[Computed CPU control matrix](../../.mali-dev/diagnostics/ic-g18c/cpu-controls.json)

### Device execution and results

The first preflight found no authorized device and staged nothing. After the Xiaomi 15T Pro (`2506BPN68G`, SDK 37) reconnected, the existing harness, shader binaries and oracle were reused. All 20 independent processes exited 0, all 44 pipeline creations returned `VK_SUCCESS`, and 160 D24 plus 96 RG32F files were pulled. The driver logs identify both staged libraries on disk and in `/proc/self/maps`. Both drivers reported ID `20`, vendor `0x13b5`, Vulkan 1.4.363, advertised clip/cull `1/1` and limits `8/8/8`, and created the device with clip `1`, cull `0`, GPL `0`. Faux123 reported Mesa revision `609e653f61`, device `0xd8300015` and driver version `0x6802063`. Direct ICD PanVK G925 reported Mesa revision `58f2c55854`, device `0xd8300010` and driver version `0x6863063`. Faux enumerated zero instance layers. The direct path has no layer chain. Runtime validation remains **UNKNOWN**. No driver crash or Vulkan error was observed during these runs. [Original blocked preflight](../../.mali-dev/diagnostics/ic-g18c/native-20261206-031107-591987/adb-preflight.json) · [Command and exit manifest](../../.mali-dev/diagnostics/ic-g18c/native-20261206-032526-776088/execution.json) · [ADB command log](../../.mali-dev/diagnostics/ic-g18c/native-20261206-032526-776088/adb-commands.log) · [Staged SHA-256 hashes](../../.mali-dev/diagnostics/ic-g18c/native-20261206-032526-776088/staged.sha256)

| Variant | Faux123 | PanVK G925 | Expected reference |
|---|---|---|---|
| N1 | **PASS**, 8/8 exact | **PASS**, 8/8 exact | Clipped D24 |
| N1c | **PASS**, 8/8 exact | **PASS**, 8/8 exact | Clipped D24 |
| N2 | **PASS**, 8/8 exact | **FAIL**, 4/8 cases with excess coverage | Clipped D24 |
| U1 | **PASS**, 8/8 exact | **PASS**, 8/8 exact | Unclipped D24 |
| Uc | **PASS**, 8/8 exact | **PASS**, 8/8 exact | Unclipped D24 |

The per-case counts below apply to **each** of the two repetitions. The final column gives PanVK N2 false positives as interior / boundary. Every other configuration had zero false positives. All configurations had zero false negatives and a maximum D24 error of **zero codes** on mutually covered samples. There are no mutually covered samples for the clipped all-negative case. All D24 pairs and RG32F pairs were byte-identical across repetitions.

| Case | Clipped reference | Unclipped reference | N1/N1c both drivers and Faux N2 | U1/Uc both drivers | PanVK N2 observed | PanVK N2 FP interior / boundary |
|---|---:|---:|---:|---:|---:|---:|
| Disabled plane with negative distances | 4315 | 4315 | 4315 | 4315 | 4315 | 0 / 0 |
| All positive | 4315 | 4315 | 4315 | 4315 | 4315 | 0 / 0 |
| All negative | 0 | 4315 | 0 | 4315 | 4315 | 4315 / 0 |
| All zero | 4315 | 4315 | 4315 | 4315 | 4315 | 0 / 0 |
| Crossing | 2371 | 4315 | 2371 | 4315 | 4315 | 1880 / 64 |
| Crossing with unequal positive `w` | 1145 | 4315 | 1145 | 4315 | 4315 | 3081 / 89 |
| Two planes | 1050 | 4315 | 1050 | 4315 | 4315 | 3160 / 105 |
| Overlap | 5125 | 5125 | 5125 | 5125 | 5125 | 0 / 0 |

The RG32F write masks agreed with the observed depth write masks at every sample. N2 produced `(1, 0)` and `(0, 0)` in the positive and zero controls on both drivers. At pixel `(30,30)` in the all-negative case, PanVK N2 wrote RG32F `(-1, 0)` and D24 code `8388608` in both repetitions. The matched N1c case left both attachments clear, as did Faux123 N2. This confirms that the tested PanVK fragment stage consumed a negative `ClipDistance` on a sample where clipping should have removed the primitive. The contrast between N1 and the historical VS-only A/D runs shows that a trivial fragment stage changes the observed behavior on both tested stacks. The matched N1c/N2 result on PanVK shows that attaching color or merely adding a fragment stage is insufficient to preserve clipping when the fragment shader reads the built-in. These experiments do not identify the driver mechanism or establish app-path behavior. [Per-case and per-run JSON with readback hashes](../../.mali-dev/diagnostics/ic-g18c/native-20261206-032526-776088/comparison.json) · [Exact failing coordinates and codes](../../.mali-dev/diagnostics/ic-g18c/native-20261206-032526-776088/mismatches.csv) · [PanVK N2 driver log](../../.mali-dev/diagnostics/ic-g18c/native-20261206-032526-776088/P/N2/0/driver.log)

Raw readbacks and driver logs are under `.mali-dev/diagnostics/ic-g18c/native-20261206-032526-776088/<F|P>/<variant>/<0|1>/`. The resumed session ran `python -B .mali-dev/diagnostics/ic-g18c/run.py`, then `python -B .mali-dev/diagnostics/ic-g18c/compare.py .mali-dev/diagnostics/ic-g18c/native-20261206-032526-776088`.

## Workstream 2 — Guest provenance

| Finding | Decision and evidence |
|---|---|
| Build and failing draw | **VERIFIED** for the HLE capture on `a8969569`. IC-G17 tied update 1.80 (`917504`) to the profile build IDs and SDK 16.2.3 / NVN 55.15. Stock IC-G15 capture `195234`, lines 832–846, identifies frame 503, draw 1, queue 1, VS `206f0c6f284f21e1`, no FS or color, D24S8, one sample, GEQUAL depth test/write, stencil and discard off. The full pipeline call faulted at `libGLES_mali.so+0x1f810f0`, address `0x18`, before a draw. Faux123 capture `195435`, lines 783–787, reports the matching signature at frame 598 and full pipeline `VK_SUCCESS`. This second log supplies no native clip state or depth readback. The host shader map links the key to `vs_engine.bin` entry 42, `WorldGridMaterial`. That asset association alone cannot identify a unique native draw. [Build provenance](IC_G17_HLE_CLIP_PROVENANCE_REPORT.md#build-and-semantic-source-audit) · [Stock capture](../../.mali-dev/diagnostics/ic-g15/0100AD80208A8000-20261205-195234.log#L832) · [Faux123 capture](../../.mali-dev/diagnostics/ic-g15/0100AD80208A8000-20261205-195435.log#L783) · [Shader map](../../dm/games/0100AD80208A8000/shader_map.tsv#L235) |
| Guest instruction to IR contract | **VERIFIED** for the checked translator. `AST` / `AAst` attribute stores flow through `EmitAst` and `GenerateAttributeStore`; `0x2c0 + 4*i` maps to `IoVariable.ClipDistance[i]`. The decoder tracks written indices, and vertex initialization uses that metadata. `IoMap` selects per-vertex member 2, and SPIR-V lowering forms the member/element access chain. The exact guest instruction PC/word, control-plus-code payload and native program bind for this draw remain **UNKNOWN**. The retained SPIR-V cannot reconstruct a unique native instruction stream. [EmitAst](../../dm/third_party/ryujinx/src/Ryujinx.Graphics.Shader/Instructions/InstEmitAttribute.cs#L117) · [Attribute map](../../dm/third_party/ryujinx/src/Ryujinx.Graphics.Shader/Instructions/AttributeMap.cs#L73) · [Written-index decoder](../../dm/third_party/ryujinx/src/Ryujinx.Graphics.Shader/Decoders/Decoder.cs#L479) · [Initializer](../../dm/third_party/ryujinx/src/Ryujinx.Graphics.Shader/Translation/Translator.cs#L304) · [IR-to-SPIR-V store path](IC_G11B_NINTH_STORE_REPORT.md#translator-provenance-and-semantic-safety) |
| Actual translated output | **VERIFIED.** The 6692-byte original module, SHA-256 `220901541de62a6f0654088eab99b76a969260af5d2967f4b744083a9f8d83bf`, places block `%31` in the vertex entry interface. Member 2 is `BuiltIn ClipDistance`. Word 1621 (`0x1954`) stores runtime FP32 `%359 = OpFAdd %345 %358` via `%362` into `%31[2][0]`. Indices 1–7 receive synthetic neutral initializers. The original contains no `OpCapability ClipDistance`, and stock advertised and enabled clip/cull `0/0` with limits `0/0/0`. The legal synthetic native programs have different declarations and device features. **CONTRADICTED** are claims that the ninth store was a zero or was a `CullDistance` store. [Original capabilities and interface](../../.mali-dev/diagnostics/ic-g11b/original.spvasm#L6) · [Live store](../../.mali-dev/diagnostics/ic-g11b/original.spvasm#L337) · [Stock feature evidence](../../.mali-dev/diagnostics/ic-g15/0100AD80208A8000-20261205-195234.log#L182) |
| HLE state and effective enable mask | **VERIFIED** that the examined HLE hashes guest control and code, binds stage programs, and captures host replay records. The bootstrap dispatch, program bind, queue submit, replay and capture do not retain the native user-plane words. The stock event explicitly logs `guest_channel=unknown clip_enable=unknown clip_op=unknown`. The draw's effective enable mask, enabled indices and plane-0 enable are **UNKNOWN**. The shader's static plane-0 export identifies a writable output, not a register setting. [Bootstrap](../../dm/gfx/nvn/hle_nvn.c#L106) · [Shader keys](../../dm/gfx/nvn/hle_nvn.c#L1159) · [Program bind](../../dm/gfx/nvn/hle_nvn.c#L1678) · [Capture boundary](../../dm/gfx/nvn/nvn_capture.inc#L422) · [Replay state](../../dm/gfx/vk_android/vka_draw.c#L93) |
| CLIP, CULL, or disabled | **UNKNOWN** for the draw. The archived Maxwell definitions identify `SET_USER_CLIP_ENABLE` byte `0x1510` / word `0x544`, bits 0–7, and `SET_USER_CLIP_OP` byte `0x1940` / word `0x650`, operation at bit `4*i` (`0` CLIP, `1` CULL) for enabled plane `i`. Actual class/subchannel and effective words are absent. With an enabled mixed-sign triangle and no other rejecting test, CLIP trims the primitive and CULL retains the whole primitive. All-negative input alone cannot distinguish them. The translated module's unused `CullDistance` template member does not identify the guest mode. [Local decoder contract and provenance](IC_G17_HLE_CLIP_PROVENANCE_REPORT.md#native-reference-feasibility) · [Guest register evidence](IC_G13_GUEST_CLIP_STATE_REPORT.md#guest-clipping-state) · [Vulkan CullDistance](https://docs.vulkan.org/refpages/latest/refpages/source/CullDistance.html) |

### Minimal missing guest evidence

Obtain one authorized native/reference capture for the exact update and NSO builds. At the matching draw, capture bound class/subchannel, native channel and context generation, shader stage enable and code addresses/ranges, guest shader control plus code digest, topology/index/count signature, target view and depth/stencil state. Pull only the necessary preceding packet and macro history for `0x544` and `0x650`, including payload, effective value, packet cursor, and any reset or shadow restore. Match the reference draw to the HLE capture by shader bytes and joint draw signature. Use the original guest VS bytes to identify the instruction PC, raw opcode and address for the write to `0x2c0` if that mapping is recoverable. A clear enable bit establishes disabled for that plane. A set bit plus a proven effective operation establishes CLIP or CULL. A mixed-sign primitive with captured per-vertex distances and depth coverage can corroborate the distinction. A missing context history or ambiguous shader mapping keeps the corresponding state UNKNOWN. No capture or instrumentation was added. [IC-G17 bounded capture proposal](IC_G17_HLE_CLIP_PROVENANCE_REPORT.md#correlation-plan-for-a-later-approved-capture)

## Production risk register

| Priority and risk | Evidence required for the actual draw |
|---|---|
| P0 — Enable and CLIP/CULL | The plane state is UNKNOWN. Fragment rejection based on interpolated sign cannot preserve whole-primitive CULL on mixed-sign input. Resolve the native register evidence before treating this path as applicable. |
| P0 — Depth-only/no-FS and depth lifetime | The primary attempted pipeline is verified depth-only without a fragment stage. Adding one can change which samples update depth and how the driver schedules depth. The observed host depth image serial is run-local. Later consumers, aliasing and required persistence remain UNKNOWN. |
| P0 — Early tests and depth/stencil effects | The primary shader has no FS. The observed state is depth test/write enabled and stencil test off. A replacement FS with forced early tests can permit updates before fragment termination. Preserve depth writes for kept samples, establish ordering for rejected samples, and evaluate stencil separately before extending to stencil-enabled draws. |
| P1 — Perspective and multiple planes | The synthetic oracle covers unequal positive `w` and two planes. Actual guest distances, enabled plane set, behavior near boundaries and relevant topology are UNKNOWN. |
| P1 — MSAA and sample frequency | The matched host attempt is single-sample. MSAA behavior and any per-sample shading requirements for other draws are unproven. |
| P1 — Derivatives, helpers, shader side effects and atomics | The primary has no fragment shader and the checked VS contains no storage image writes or atomic instructions. Do not extrapolate to the later two-stage pipeline. A fragment-stage substitution on other draws could alter invocation participation, derivatives and side effects. |
| P1 — Occlusion queries | The captured draw signature does not establish an active query or its result. Coverage-based depth tests and query counts require separate evidence when queries are active. |
| P2 — Mali tile performance | The synthetic comparison records correctness, not production pressure. Extra fragment work, changed early-depth eligibility and tile memory/bandwidth cost remain unmeasured. |

[Vulkan primitive clipping](https://docs.vulkan.org/spec/latest/chapters/vertexpostproc.html#vertexpostproc-clipping) · [Vulkan fragment operations](https://docs.vulkan.org/spec/latest/chapters/fragops.html)

## Preservation and stop condition

Git began on `operation-hyrule-ii` at `a8969569` with a dirty worktree. A–E were not rerun. All 80 prior readbacks, the original CPU reference, its inputs, original harness and Qwen handoff were snapshotted by SHA-256. The new harness and scripts are isolated in the ignored diagnostics directory. No production renderer, translator, APK, profile, package identity, cache or user data changed. No commit or tag was created. IC-G19 has not started. [Starting Git status and diff stat](../../.mali-dev/diagnostics/ic-g18c/git-start.txt) · [Preservation manifest](../../.mali-dev/diagnostics/ic-g18c/preserved.json)
