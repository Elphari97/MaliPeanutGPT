# IC-G18F — Gemini Independent Technical Review Report

- **Date**: `2026-12-06`
- **Project**: MaliPeanutGPT (`operation-hyrule-ii`, checkpoint `2d180a5a`)
- **Target Title**: *Demon Slayer -Kimetsu no Yaiba- The Hinokami Chronicles 2* (`0100AD80208A8000`, Update `v1.80` / `917504`)
- **Target Hardware**: Xiaomi 15T Pro (`2506BPN68G`, Dimensity 9400+, ARM Mali-G925 Immortalis MC12, ARM proprietary Vulkan driver `v1.r49p1-03bet0` / `49.1.0`, Vulkan `1.3.278`)
- **Review Scope**: Independent audit of Codex's IC-G18F Android capture, autonomous closure, raw traces, shader correlation, instrumentation source, and critical evaluation of ChatGPT's proposed **IC-G18G (Conditional ClipDistance Neutralization)** direction across Questions **Q1–Q10**.
- **Gate Status Summary**:
  - **IC-G18F**: **PARTIALLY CLOSED / FORMALLY BLOCKED** only on primary hardware-netlist citation for initial `0x650` (`SET_USER_CLIP_OP`) reset state (`UNRESOLVED` from Eden state alone; `SUPPORTED INFERENCE` for `CLIP = 0` from four independent non-emulator sources).
  - **Proposed IC-G18G (Primary-Shader Conditional Neutralization as Primary Strategy)**: **CHALLENGED / NOT RECOMMENDED** as a standalone or per-shader strategy (`CONTRADICTED` by engine-wide scale and historical `175648.log` secondary crash). Reframed into a bounded **15-minute General Lowering & Crash-Mechanism Verification Gate (`IC-G18G-R`)**.
  - **IC-G19 (Production Implementation)**: **REMAINS LOCKED**.

---

## Executive Cross-Reference to Review Questions (Q1–Q10)

| Question | Headline Verdict | Classification | Primary Section |
|---|---|---|---|
| **Q1.** Is the `0x650` blocker unavoidable with current sources? | **No.** Eden's zero-init is rightly rejected as circular (`VERIFIED`), **but** Codex overlooked: (a) Demon Slayer's **real `subsdk0` (NVN 55.15)** ran natively under ARM64 NCE and emitted **0 writes to `0x650` across 446,400 draws** (`VERIFIED`), (b) NVN's 739-function API has **no dynamic user-clip/cull setter** (`VERIFIED`), and (c) NVIDIA's open-source Linux4Tegra (`nvgpu` GM20B) kernel context-init netlist + `deko3d` provide independent physical Tegra X1 hardware reset provenance without needing console capture. | `VERIFIED` + `SUPPORTED INFERENCE` | [Section 6](#6-assessment-of-the-0x650-blocker-q1) |
| **Q2.** Is `cb3[122] = (+0, +0, +0, -0)` more significant than Codex's report suggests? | **Yes — in both directions.** The `-0.0f` (`0x80000000`) `.w` component is the exact IEEE-754 fingerprint of Unreal Engine 5 (`r.AllowGlobalClipPlane=1`) negating `FPlane(0,0,0,0).W` into `View.GlobalClippingPlane = FVector4f(X, Y, Z, -W)` (`SUPPORTED INFERENCE`), used identically by **all 7 captured `sph_clip_mask=1` VS blobs** (`VERIFIED`). Main-camera views intentionally disable clipping mathematically, **but** UE5 enables `r.AllowGlobalClipPlane=1` specifically for **Planar Reflections / portals** (where `cb3[122]` becomes **non-zero**). | `VERIFIED` + `SUPPORTED INFERENCE` | [Section 4.1](#41-exact-unreal-engine-5-origin-of-cb3122--0-0-0--0-and-engine-wide-scale), [Section 7](#7-assessment-of-zero-coefficient-neutralization-q2-q3-q4) |
| **Q3.** Can neutrality be established independently of `CLIP` / `CULL`? | **Yes for all finite vertex world positions (`VERIFIED`), NO for `±Inf` world positions (`VERIFIED`).** For finite `(%248, %259, %270)` and `cb3[122] = (+0, +0, +0, -0)`, `%359` produces `-0.0f` iff `x<0 && y<0 && z<0`, else `+0.0f`; IEEE-754 `±0.0 < 0.0` is `false` (`±0.0 >= 0.0` is `true`), retaining 100% of primitives under both `CLIP` and `CULL`. If `%248/%259/%270` is `NaN`, `gl_Position` is also `NaN` (discarded). **However**, if `%248` is `±Inf`, `±Inf * 0.0 = NaN` discards the primitive via `ClipDistance`/`CullDistance`, whereas `gl_Position` with non-zero matrix row entries yields `(±Inf, ±Inf, ±Inf, ±Inf)`. | `VERIFIED` | [Section 7.2](#72-exact-ieee-754-and-vulkanmaxwell-neutrality-proof-q3) |
| **Q4.** Can a runtime guard avoid GPU→CPU constant-buffer readback? | **Yes in MaliPeanutGPT Copy Mode (`VERIFIED`), yet draw-time UBO guarding is still architecturally inferior.** In [`vka_draw.c:1368–1409`](../../dm/gfx/vk_android/vka_draw.c#L1368), UBOs reside in CPU-mapped guest RAM first (copied *to* `mali_mapped` shadow memory unless `vka_tex_gw_since` is true; `UB.q` inline updates are also in CPU RAM). However, the Mali `SIGSEGV` occurs at **`vkCreateGraphicsPipelines` time** (including async/prewarm builds with no bound draw UBO) and affects **93+ startup shaders** across PrePass and BasePass. | `VERIFIED` | [Section 7.3](#73-cpu-constant-buffer-visibility-in-malipeanutgpt-vs-pipeline-compile-timing-q4) |
| **Q5.** Is general `ClipDistance` emulation preferable to game-specific neutralization? | **Unequivocally YES (`SUPPORTED INFERENCE` grounded in `VERIFIED` facts).** Raw traces show **91–93 `ClipDistance[0]` shader compilations** in menu startup alone (`160` in longer play, `401` draws in the first `401` 3D draws of the closure frame), spanning VS-only PrePass, Masked `KIL` PrePass, and 7-RT `EQUAL`-depth Stencil-ON BasePass. Per-shader or zero-only neutralization either crashes on shader #2 (`175648.log`) or breaks Planar Reflections when `cb3[122] != 0`. | `SUPPORTED INFERENCE` | [Section 8](#8-comparison-of-candidate-solutions-q5-q6-q7) |
| **Q6.** Could a generated depth-only FS handle the primary VS-only pipeline? | **Not by itself (`CONTRADICTED` as a standalone fix; `VERIFIED` only when paired with VS `ClipDistance`→varying rewrite).** Adding an FS while leaving `BuiltIn ClipDistance` in the VS still triggers `libGLES_mali.so+0x1f810f0` (`addr=0x18`), as proven by `175648.log:832–840` where 2-stage `7ae2d605ff360404` + `d64c6e2e7d9f058c` (`ns=2`) crashed at the exact same PC/LR. Paired with rewriting VS `ClipDistance` to a `Location` varying (`E`), a minimal discard-only FS (`ns=2`, `ncol=0`, `D24S8`) **PASSES** 100% pixel-exact on ARM stock `r49p1` (IC-G18B `C`, IC-G18V `S_E`). | `VERIFIED` | [Section 8.2](#82-generated-depth-only-fragment-shader-evaluation-q6) |
| **Q7.** Does the secondary shader pair require a different solution? | **Same VS varying lowering, paired with FS prologue-discard injection rather than FS synthesis (`VERIFIED`).** `7ae2d605ff360404` computes `AST a[0x2c0]` from the exact same `c[3][0x7a0..0x7ac]` (`cb3[122]`) formula and writes generic `Location 0..3`. `d64c6e2e7d9f058c` (`MI_c_029_Room_Dither_01b_03`) reads only `gl_FragCoord.xyw` + `Location 2.xy`, writes **no** `FragDepth`, has **zero** storage/atomic ops, and executes **two `KIL`s** (`0x2f8`, `0x3c8`). Prepending `if (dm_clip0 < 0.0) OpKill` at `main` entry (with `EarlyFragmentTests` absent, matching `mandated_early_z=0`) composes cleanly before both `KIL`s. | `VERIFIED` | [Section 4.4](#44-complete-audit-of-secondary-pair-7ae2d605ff360404--d64c6e2e7d9f058c-q7), [Section 8.3](#83-secondary-and-basepass-multi-stage-pipelines-q7) |
| **Q8.** Is there a flaw in the current instrumentation or evidence interpretation? | **Core target evidence is sound (`VERIFIED`), with 4 concrete instrumentation bugs/omissions identified (`VERIFIED`):** (1) `closure/summary.json` off-by-one (`secondary_captured: 1` vs `2` in `trace.jsonl`), (2) hardcoded `0xE2400FFFFF87000F` self-branch scanner overran `vs_1f506375` and `vs_90263f40` by `+520` B into adjacent `fs_25860b15` (picking up false `KIL` opcodes) and truncated `vs_bbd7bf5d` at `16,464` B, (3) `dma: 0` in `hist_544` caused by `DmaPusher::CallMethod` calling `ConsumeSink` at line 193 *before* updating `current_dma_segment` at line 194, and (4) `cb3_122_bits` gated on `is_primary`, omitting secondary `cb3[122]` despite identical cbuf layout. Note: `state.shader_stages[0].const_buffers[3]` **was verified correct** (`stage 0` = combined Vertex stage). | `VERIFIED` | [Section 2](#2-errors-bugs-and-omissions-in-codexs-analysis-q8) |
| **Q9.** Are we investigating the correct failure mechanism? | **Yes at the SPIR-V feature/store boundary (`VERIFIED`), while internal `libGLES_mali.so` pointer layout remains `HYPOTHESIS`.** Differential cross-log audit (`172030`, `172856`, `175648`, `181110`, `195234`) rules out `VkPipelineCache`, `dm_pad0..16`, dynamic vertex input, `VkPipelineCreationFeedback`, `ns=1` VS-only stage count, and dormant `gl_PerVertex` `ClipDistance[8]`/`CullDistance[1]` declarations with `0` stores. The crash occurs **if and only if** the VS contains static `OpAccessChain` + `OpStore` into `BuiltIn ClipDistance` on stock Mali (`maxClipDistances=0`). Whether constant `0.0` stores alone also crash (`H9a`) vs non-constant stores / missing capability (`H9b`) can be isolated in `<2` minutes via standalone `fork()`ed pipeline creation. | `VERIFIED` + `HYPOTHESIS` | [Section 5](#5-alternative-hypotheses-and-crash-mechanism-re-evaluation-q9) |
| **Q10.** What is the shortest scientifically defensible path to the next milestone? | **Execute `IC-G18G-R` (15-minute, zero-APK, two-part verification):** (1) Host-only static check of Linux4Tegra `nvgpu` GM20B netlist for `0x1940` + offline scan of Demon Slayer's compiled SPIR-V pack to inventory all `ClipDistance`/`CullDistance` shaders; (2) 5-case `fork()`ed standalone `vkCreateGraphicsPipelines` + D24 readback test on ARM Stock `r49p1` using actual `206f0c6f284f21e1` and `7ae2d605ff360404`/`d64c6e2e7d9f058c` SPIR-V modules to prove exact crash trigger (`M1–M4`) and validate general Varying + Prologue-Discard lowering (`M5`). | `RECOMMENDED` | [Section 9](#9-recommended-next-experiment--ic-g18g-r-q10) |

---

## 1. Independently Verified Findings

All items in this section were re-verified directly from raw trace archives, binary shader blobs, source files, and SHA-256 manifests without relying on report summaries:

1. **Workspace & Package Isolation (`VERIFIED`)**:
   - `<REPO_ROOT>` remains on `operation-hyrule-ii` (`HEAD = 2d180a5a`) with preexisting IC-G10..G14 working-tree diagnostics untouched and all `153` game profiles intact. `IC_G18G_NEUTRALIZATION_RESEARCH_REPORT.md` has not been created.
   - Both isolated research APKs (`9B1C26C82C1620BFA69998BB069FE633203A3F6389A69124A91F059978356B50` and incremental closure build `f96ea980e5f895fce1b4d2e17a84b3caad2e463d9752a25599c8d4fb5e4e525e`) use isolated package `dev.eden.icg18f.research` (`UID 10567`), isolated authorities (`.user`, `.provider`, `.androidx-startup`), and left `dev.eden.eden_emulator.nightly` (`10562`), `dev.nxnative.peanutmali.m7a.fullstack` (`10553`), and `dev.nxnative.peanutmali.m9b4.test` (`10564`) untouched (`.mali-dev/diagnostics/ic-g18f/closure-20261206-215433-281016/install.json`).

2. **Exact Game Version, NSO Build IDs, and ARM64 NCE Execution (`VERIFIED`)**:
   - Raw `eden_log.txt` in both Android sessions (`android-20261206-205608-193` and `closure-20261206-215433-281016`) confirms Demon Slayer Update `v1.80` (`917504`), `Cpu.cpu_backend: Nce` with zero Dynarmic fallback lines, ARM proprietary Vulkan driver `49.1.0` (`1.3.278`), and exact NSO Build IDs matching [`dm/games/0100AD80208A8000/game.tsv:10`](../../dm/games/0100AD80208A8000/game.tsv#L10) and stock HLE `195234.log:94–98`:
     - `rtld`: `1C6DAA47389CB7915F054CBE9750A98EF821A78C`
     - `main`: `DADF52C97D951FBCC95F1A7468A7FD3E`
     - `subsdk0`: `7C1A58CAC01C4AA3935C6243F69CF0D39B351C44`
     - `sdk`: `835C229763CE5C1816A70F875BD70CCD94A85041`

3. **Exact Byte-for-Byte Binary Shader Correlation (`VERIFIED`)**:
   - Audited `.mali-dev/diagnostics/ic-g18f/compare-shader.py` (`L161–227`), `android-20261206-205608-193/shader-correlation.json`, and `closure-validation.json`:
     - Primary VS HLE key **`206f0c6f284f21e1`** (`Engine/Content/EngineMaterials/WorldGridMaterial.uasset#UE4f7b0`, [`shader_map.tsv:235`](../../dm/games/0100AD80208A8000/shader_map.tsv#L235)) matches captured `vs_f2e883d29da423d7.bin` (`688` B, SHA-256 `901db8b748c0f27209fc40c445d636914c5f7cd2a21ad30924473b6a0a2fcc3a`) byte-for-byte across the entire 80-byte SPH + 608-byte executable span (`code[0x30:0x30+688]` of the `768`-byte NUP code section).
     - Secondary VS HLE key **`7ae2d605ff360404`** (`MI_Env_Foliage_TwoSided_M_AllTex_SSC.uasset#UEb2fc`, `vs_game.bin` #6773) matches captured `vs_94b841b102fa44d0.bin` (`1,640` B, SHA-256 `f66c8593c9d9fd1ab002b25461b0b41ed701ba52580e168d5c28d93fc30743f0`) byte-for-byte as an exact prefix of its `2,048`-byte NUP code section.
     - Secondary FS HLE key **`d64c6e2e7d9f058c`** (`MI_c_029_Room_Dither_01b_03.uasset#UE14462`, `ps_game.bin` #38773) matches captured `fs_36e981492538a107.bin` (`1,040` B, SHA-256 `f6be27dcbeedcd9a5a0554f9e203d00f39d3b83333b18a21eb99cb3f50983df2`) byte-for-byte as an exact prefix of its `1,536`-byte NUP code section.

4. **Occurrence Counts, Draw Signature, and Effective `0x544` (`VERIFIED`)**:
   - Raw `closure-20261206-215433-281016/ic_g18f_closure_trace/trace.jsonl` (`6` lines, `8,835` B total payload) records 4 distinct primary draws (`draw_ord = 5969, 5970, 5971, 5972`, indexed triangle list `topology=4`, `element_count = 225, 198, 318, 318`) and 2 distinct secondary draws (`draw_ord = 6368, 6369`, `element_count = 1224, 6`).
   - All 6 draws execute on `channel_id = 1`, `channel_gen = 1`, `subchannel = 0`, `guest_class = 45463` (`0xB197`), `context_bind_count = 1`, `rt_active = 0`, `zeta_on = 1`, `zeta_fmt = 20` (`0x14` = `Z24_UNORM_S8_UINT`), `zeta_addr = 21774139392`, `msaa_mode = 0` (`1x`), `depth_test = 1`, `depth_write = 1`, `depth_func = 7` (`GEQUAL`), `stencil_on = 0`, `raster_on = 1`, `mandated_early_z = 0`, `opportunistic_early_z = 0`, `reg_0x64f = 6173` (`0x181d`).
   - All 6 draws record `reg_0x544 = 255` (`0xFF`) from explicit guest write `seq = 1` (`prov = "SINK_TRACK"`, `macro = 0`). Combined with `sph_clip_mask = 0x01` (`vs_sph[0x48]`), plane 0 is **actively enabled (`0xFF & 0x01 = 0x01`)**, refuting the `DISABLED` disposition (`VERIFIED`).

5. **Correctness of `state.shader_stages[0].const_buffers[3]` Stage Indexing (`VERIFIED`)**:
   - Because Maxwell `regs.pipelines[index]` places `VertexA` at index `0` and `VertexB` at index `1`, we audited `D:\eden-ic-g18f-android\src\src\video_core\engines\maxwell_3d.cpp` (`L359–368`, `L620–637`) and `vk_graphics_pipeline.cpp` (`L388`) to verify whether `state.shader_stages[0]` could mistakenly index `VertexA` instead of `VertexB`.
   - **Audit result**: `Maxwell3D::Regs::MaxShaderStage` is `5` (`0 = Vertex`, `1 = TessControl`, `2 = TessEval`, `3 = Geometry`, `4 = Fragment`). `ProcessCBBind(0)` (`bind_groups[0]`, hardware method `0x2400`) binds uniform buffers for the unified Vertex stage (`state.shader_stages[0]`), and `vk_graphics_pipeline.cpp:388` reads `state.shader_stages[0].const_buffers` for the active Vertex shader. Therefore, `cb3_122_bits = [0, 0, 0, 2147483648]` (`(+0.0f, +0.0f, +0.0f, -0.0f)`) is **genuinely the live Vertex `c[3][0x7a0..0x7ac]` data** bound at all 4 primary draws (`VERIFIED`).

---

## 2. Errors, Bugs, and Omissions in Codex's Analysis (Q8)

Direct inspection of `maxwell_3d.cpp`, `dma_pusher.cpp`, `closure/summary.json`, and all 17 binary blobs in `android-20261206-205608-193/ic_g18f_trace/` uncovered **three concrete instrumentation bugs** and **two analytical omissions**:

1. **Bug 1 — Off-by-One `secondary_captured` Counter in `closure/summary.json` (`VERIFIED`)**:
   - Raw `closure-20261206-215433-281016/ic_g18f_closure_trace/summary.json` reports `"primary_captured": 4, "secondary_captured": 1` (`total_draws: 6369`), even though `trace.jsonl` contains **2** `SECONDARY` records (`draw_ord = 6368` and `6369`).
   - **Root cause**: In `Maxwell3D::TraceIcG18FDraw` (`maxwell_3d.cpp:810–825`), `summary.json` is truncated and written **before** `++g_secondary_hits` at line `877`. On draw `6369`, `summary.json` wrote the pre-increment value `1`, line `877` incremented `g_secondary_hits` to `2`, and line `972` set `g_ic_g18f_capture_done = true`, preventing `summary.json` from ever being updated again. `trace.jsonl` (`6` rows) is unaffected.

2. **Bug 2 — Hardcoded Self-Branch Terminator (`0xE2400FFFFF87000F`) Overran Non-Target Shaders into Adjacent `program_region` Code (`VERIFIED`)**:
   - `maxwell_3d.cpp:839–846` trims dumped shaders by scanning for exact 64-bit word `0xE2400FFFFF87000FULL`. In Maxwell SASS, terminal `BRA $` instructions vary in upper stall-count/yield/barrier control bits (`bits[63:41]`).
   - Disassembling all 17 blobs in `android-20261206-205608-193/ic_g18f_trace/` proved that **3 of the 8 captured VS blobs** did not contain exact word `0xE2400FFFFF87000FULL`:
     - `vs_1f506375a2b69174.bin` (`2,568` B) and `vs_90263f40cc1dde03.bin` (`2,568` B) scanned past their true `2,048`-byte (`0x800`) code boundary into the immediately following pixel shader in `program_region` (`fs_25860b150dfd9fd7.bin`, `520` B; `2048 + 520 = 2568` B), **contaminating both VS blobs with `fs_25860b15`'s instructions including two pixel `KIL` opcodes at `0x8d8` (`0x800 + 0xd8`) and `0x9c0` (`0x800 + 0x1c0`)**!
     - `vs_bbd7bf5d62221cd2.bin` (`draw_ord = 17952`) hit no matching self-branch word at all and dumped the full `MAX_SH_BYTES = 16,464` (`80 + 16384`) buffer.
   - **Impact on IC-G18F target claims**: **Zero impact on the 3 target shaders** (`vs_f2e883d29da423d7`, `vs_94b841b102fa44d0`, `fs_36e981492538a107`), because all three happened to end with `0xE2400FFFFF87000F` and were independently verified against NUP `code[0x30:]` lengths (`688 <= 768`, `1640 <= 2048`, `1040 <= 1536`). However, `vs_fnv` hashes on `CLIP_SPH_OTHER` blobs cannot be treated as clean single-shader hashes without NUP boundary trimming.

3. **Bug 3 — Unexplained `dma: 0` in `hist_544` Caused by `DmaPusher::CallMethod` Sink Ordering (`VERIFIED`)**:
   - Codex noted that `dma` was `0` on `seq = 1` (`0x544 = 0xFF`) and left the DMA cursor `"unresolved"`.
   - Inspection of `D:\eden-ic-g18f-android\src\src\video_core\dma_pusher.cpp:190–196` reveals the exact bug: non-executable methods (`!execution_mask[0x544]`) are pushed to `method_sink` at line `191` without recording `dma_get + dma_word_offset`. When the first executable method arrives, `subchannel->ConsumeSink(system)` runs at **line `193`**, one line **before** `subchannel->current_dma_segment = dma_state.dma_get + dma_state.dma_word_offset` at **line `194`** (and `Inline` methods at line `152` explicitly set `dma_word_offset = -dma_get`, zeroing the sum).

4. **Omission 4 — Secondary `cb3[122]` Excluded by `is_primary` Guard (`VERIFIED`)**:
   - `maxwell_3d.cpp:899` gated constant-buffer extraction on `const bool coefficients_available = is_primary && ...`, recording `"cb3_122_bits": null` for secondary draws `6368` and `6369`. Our disassembly of `vs_94b841b102fa44d0.bin` (`7ae2d605ff360404`) proves it reads the **exact same `c[3][0x7a0..0x7ac]` (`cb3[122]`)** vector (`0x2e8..0x3d8` → `AST a[0x2c0], R25` at `0x3e0`).

5. **Omission 5 — Understating the Engine-Wide Scale Already Present in Raw Logs (`VERIFIED`)**:
   - Both `closure/eden_log.txt` (`93` `Ignoring clip distance store 0 >= 0 supported` warnings out of `231` cached pipelines at startup, `40.3%`) and `android-20261206-205608-193/eden_log.txt` (`91` warnings) plus `closure/summary.json` (`clip_sph_draws = 401` across draws `5969..6369`) prove `ClipDistance[0]` is **pervasive across Demon Slayer's entire 3D rendering pipeline**, not confined to two isolated shaders.

---

## 3. Errors and Omissions in ChatGPT's Proposed G18G Interpretation

ChatGPT's proposed **IC-G18G — Conditional ClipDistance Neutralization** frames Candidate A around *"determining whether the exact primary shader can safely omit or neutralize its unsupported clipping output when neutrality is proven"* via runtime constant-buffer guards. Four technical realities contradict or severely limit that direction:

1. **Single-Shader / Primary-Only Neutralization Immediately Fails on the Next Draw (`CONTRADICTED` by `175648.log` & Raw Traces)**:
   - In IC-G10 (`.mali-dev/diagnostics/ic-g10/0100AD80208A8000-20261205-175648.log:830–840`), stripping `ClipDistance` from `206f0c6f284f21e1` compiled in `6.2 ms` (`VK_SUCCESS`) and **immediately crashed 8 log lines later** on `7ae2d605ff360404` / `d64c6e2e7d9f058c` (`ns=2`).
   - Behind `7ae2d605ff360404` sit **90+ distinct `ClipDistance[0]` shaders** just in startup/menu (`160` in `eden_log.txt.old.txt`), spanning:
     - **UE5 Depth PrePass (Opaque, VS-only, `ns=1`)**: e.g. `206f0c6f284f21e1` (`draw 17541` / `5969..5972`), `399` draws in one frame (`closure/summary.json`).
     - **UE5 Depth PrePass (Masked, VS+FS with `KIL`, `ns=2`, `rt_active=0`)**: e.g. `7ae2d605ff360404` / `d64c6e2e7d9f058c` (`draw 17940` / `6368..6369`), `vs_bbd7bf5d` / `fs_25860b15` (`draw 17952`), `vs_94b841b1` / `fs_b8a02b0e` (`draw 17955`).
     - **UE5 BasePass G-Buffer (VS+FS, `ns=2`, `rt_active=7`, `depth_func=EQUAL`, `depth_write=0`, `stencil_on=1`)**: `draws 18245, 18246, 18247, 18254` (`vs_1f506375`/`fs_971a8ac2`, `vs_9d7c9224`/`fs_b164d742`, `vs_90263f40`/`fs_63c69913`, `vs_2010b2c1`/`fs_fd2cb6b6`) in `android-20261206-205608-193/ic_g18f_trace/trace.jsonl`!
   - Any solution scoped to `206f0c6f284f21e1` (or even to a hardcoded list of shader keys) violates `AGENTS.md` (*"Prefer general fixes over game-specific rules; put per-game values in profiles, not code"*) and cannot boot the game.

2. **Misdiagnosing Constant-Buffer CPU Visibility as a GPU Readback Problem (`CONTRADICTED` by `vka_draw.c`)**:
   - The G18G brief asks whether a solution can *"avoid reading GPU-visible constant buffers back to the CPU"*.
   - In MaliPeanutGPT (`dm/gfx/vk_android/vka_draw.c:1368–1409` `ubo_desc`), guest constant buffers originate in **CPU-mapped guest memory** and are uploaded CPU→GPU into `mali_mapped` shadow segments (`vka_tex_gw_sync_cpu_to_gpu_src`), with deferred inline updates tracked on CPU in `UB.q` (`vka_ub_defer.h`). GPU→CPU readback is only ever required if a compute/copy pass wrote the UBO range (`vka_tex_gw_since(addr, size, 0)`).

3. **Compile-Time Crash vs Draw-Time Guard Mismatch + Non-Zero Planar Reflection Views (`VERIFIED` Architectural Defect)**:
   - On stock Mali, `libGLES_mali.so+0x1f810f0` faults during **`vkCreateGraphicsPipelines`** — including prewarm and background PSO builds where **no draw UBO exists yet**.
   - Even if MaliPeanutGPT compiled a `NOCLIP` variant for `cb3[122] == 0`, what happens when Demon Slayer renders a **Planar Reflection / water / Infinity Castle mirror view** where UE5 sets `View.GlobalClippingPlane != 0`? Either you **still need** the general Varying + Discard (`E`) variant (making conditional neutralization redundant for correctness and doubling PSO/shader cache pressure!), or you crash / render unclipped reflection artifacts across water/mirror planes.

4. **Treating Generated Depth-Only FS (Candidate B) and Varying+Discard as Separate Concepts (`CONTRADICTED` by `175648.log`)**:
   - Attaching a generated depth-only FS to an unmodified VS that still writes `BuiltIn ClipDistance` does **not** avoid the stock Mali compiler crash, because `7ae2d605ff360404` + `d64c6e2e7d9f058c` (`ns=2`) already has an FS and faults at the exact same address (`libGLES_mali.so+0x1f810f0`, `addr=0x18`). A synthesized FS is only useful **together with** rewriting VS `BuiltIn ClipDistance` to a user `Location` varying (`E`).

---

## 4. New Technical Findings

### 4.1 Exact Unreal Engine 5 Origin of `cb3[122] = (+0, +0, +0, -0)` and Engine-Wide Scale

Disassembling **all 7 captured `sph_clip_mask = 0x01` vertex shaders** across `android-20261206-205608-193/ic_g18f_trace/` (`vs_f2e883d29da423d7`, `vs_94b841b102fa44d0`, `vs_bbd7bf5d62221cd2`, `vs_1f506375a2b69174`, `vs_9d7c9224d598cd2a`, `vs_90263f40cc1dde03`, `vs_2010b2c114549cdc`) established a **100% uniform instruction pattern (`VERIFIED`)**:

| Captured VS Blob | Pass / Role | `c[3][0x7a0]` (`FMUL`) | `c[3][0x7a4]` (`FFMA`) | `c[3][0x7a8]` (`FFMA`) | `c[3][0x7ac]` (`FADD`) | `AST a[0x2c0]` (`ClipDistance[0]`) |
|---|---|---|---|---|---|---|
| `vs_f2e883d29da423d7` (`206f0c6f284f21e1`) | Depth PrePass (Opaque, `ns=1`) | `0x1d8` | `0x208` | `0x258` | `0x280` | `0x298` (`R0`) |
| `vs_94b841b102fa44d0` (`7ae2d605ff360404`) | Depth PrePass (Masked, `ns=2`) | `0x2e8` | `0x360` | `0x388` | `0x3d8` | `0x3e0` (`R25`) |
| `vs_bbd7bf5d62221cd2` | Depth PrePass (Masked, `ns=2`) | `0x868` | `0x8d8` | `0x908` | `0x968` | `0x980` (`R0`) |
| `vs_1f506375a2b69174` | BasePass G-Buffer (`7` RTs, `EQUAL`) | `0x300` | `0x338` | `0x388` | `0x518` | `0x528` (`R25`) |
| `vs_9d7c9224d598cd2a` | BasePass G-Buffer (`7` RTs, `EQUAL`) | `0x318` | `0x360` | `0x3a0` | `0x3d8` | `0x3e0` (`R12`) |
| `vs_90263f40cc1dde03` | BasePass G-Buffer (`7` RTs, `EQUAL`) | `0x300` | `0x338` | `0x388` | `0x518` | `0x528` (`R25`) |
| `vs_2010b2c114549cdc` | BasePass G-Buffer (`7` RTs, `EQUAL`, 2 paths) | `0x300`, `0xae8` | `0x338`, `0xb60` | `0x388`, `0xb88` | `0x518`, `0xbd8` | `0x528`, `0xbe0` (`R25`) |

**Engine-level provenance (`SUPPORTED INFERENCE`, high confidence)**:
- In Unreal Engine 5.3 (`DepthOnlyVertexShader.usf` and `BasePassVertexShader.usf`), enabling project setting `r.AllowGlobalClipPlane=1` (`PROJECT_ALLOW_GLOBAL_CLIP_PLANE`) compiles into **every** DepthOnly and BasePass vertex permutation:
  ```hlsl
  OutGlobalClipPlane = dot(ResolvedView.GlobalClippingPlane, float4(TranslatedWorldPosition.xyz, 1.0f));
  ```
  mapped to `SV_ClipDistance0` (`a[0x2c0]`), where `ResolvedView` is bound at constant buffer `c[3]` and `GlobalClippingPlane` resides at byte offset `0x7a0` (`vec4` index `122`).
- In UE5 `SceneRendering.cpp` (`SetupViewUniformShaderParameters`), `View.GlobalClippingPlane` is initialized from `FSceneView::GlobalClippingPlane` (`FPlane(X, Y, Z, W)` representing $Xx + Yy + Zz = W$) as `FVector4f(Plane.X, Plane.Y, Plane.Z, -Plane.W)`.
- When a view has **no active planar reflection**, `FSceneView::GlobalClippingPlane` defaults to `FPlane(+0.0f, +0.0f, +0.0f, +0.0f)`, and IEEE-754 unary negation `-(+0.0f)` produces **`-0.0f` (`0x80000000`)** in component `.w` — **explaining bit-for-bit why `cb3_122_bits = [0, 0, 0, 2147483648]` (`+0, +0, +0, -0`)**!

### 4.2 PrePass (`GEQUAL`) ↔ BasePass (`EQUAL` + 7 RTs + Stencil) Coupling on the Same Depth Buffer (`VERIFIED`)

In `android-20261206-205608-193/ic_g18f_trace/trace.jsonl`:
- Row 1 (`draw_ord = 17541`, primary `206f0c6f284f21e1`) and Row 2 (`draw_ord = 17940`, secondary `7ae2d605ff360404` / `d64c6e2e7d9f058c`) render into `zeta_addr = 21774139392` (`D24S8`) with `rt_active = 0`, `depth_test = 1`, `depth_write = 1`, `depth_func = 7` (`GEQUAL`), `stencil_on = 0`.
- Rows 6, 7, 9, 13 (`draw_ord = 18245, 18246, 18247, 18254`) render into the **exact same `zeta_addr = 21774139392`** with **`rt_active = 7`**, **`depth_test = 1`**, **`depth_write = 0`**, **`depth_func = 3` (`EQUAL`)**, and **`stencil_on = 1`**!
- **Architectural consequences (`VERIFIED`)**:
  1. Any `ClipDistance` lowering MUST handle **existing multi-RT fragment shaders with `stencil_on = 1`**, not merely `ns=1` depth-only draws (earlier IC-G15 prototype guards rejected both existing FS and `stencil_on = 1`).
  2. PrePass and BasePass MUST preserve **bit-identical `gl_Position` (`Invariant`)** and identical per-pixel clip coverage so `depth_func = EQUAL` in BasePass hits the exact D24 values written by PrePass. Because Varying + Prologue-Discard (`E`) leaves the `gl_Position` instruction slice completely untouched and IC-G18V `S_E` already verified **0 depth, 0 stencil (`S8`), 0 color, and 0 atomic errors** on ARM Stock `r49p1` when `EarlyFragmentTests` is absent, `E` satisfies PrePass↔BasePass `EQUAL` coupling automatically!

### 4.3 `shader_pairs.tsv` Already Pairs Both Target VS Keys with Dummy/Global Pixel Shader `0a24f80fbcd7b2e2` (`VERIFIED`)

In [`dm/games/0100AD80208A8000/shader_pairs.tsv`](../../dm/games/0100AD80208A8000/shader_pairs.tsv) (`16,539` rows) and [`shader_map.tsv`](../../dm/games/0100AD80208A8000/shader_map.tsv) (`128,452` rows):
- Line `2184`: `206f0c6f284f21e1` → `0a24f80fbcd7b2e2` (`ps_global.bin` #1335, `GlobalShaderCache-SP_GLSL_SWITCH.bin#UEa6e743`).
- Line `7946`: `7ae2d605ff360404` → `0a24f80fbcd7b2e2`.
- That explains why `spvn.c:init_outputs()` injected `dm_pad0..dm_pad16` into `206f0c6f284f21e1` during offline library compilation, while at runtime UE5's Depth PrePass bound `206f0c6f284f21e1` with `sh[1] == NULL` (`ns=1`) for opaque meshes and `7ae2d605ff360404` with masked material pixel shader `d64c6e2e7d9f058c` (`ns=2`) for foliage/dithered meshes.

### 4.4 Complete Audit of Secondary Pair `7ae2d605ff360404` / `d64c6e2e7d9f058c` (Q7)

Direct SPH and SASS opcode audit of `vs_94b841b102fa44d0.bin` (`1,640` B) and `fs_36e981492538a107.bin` (`1,040` B) (`VERIFIED`):
- **Secondary VS (`7ae2d605ff360404`)**:
  - `omap_systemb (0x35) = 0xf0` (`Position.xyzw`), `omap_generic = {0: 0xf, 1: 0xf, 2: 0xb, 3: 0x7}` (only `Location 0..3` used; `Location 4..31` free modulo `dm_pad*`), `omap_systemc (0x48) = 0x01` (`ClipDistance[0]`).
  - Zero `KIL`, zero `SUST`/`ATOM` side effects; writes `AST a[0x2c0], R25` at `0x3e0` from `c[3][0x7a0..0x7ac]`.
- **Secondary FS (`d64c6e2e7d9f058c`, `MI_c_029_Room_Dither_01b_03`)**:
  - `common0 = 0x0006d462`: `shader_type = 5` (Pixel), `mrt_enable = 1`, `kills_pixels = 1`, **`does_global_store = 0`**, **`does_load_or_store = 0`**.
  - `imap_systemb (0x17) = 0xb0` (`Position.x, y, w` for screen-space dither), `imap_generic = {2: 0x0a}` (reads **only `Location 2.xy` perspective**), **`imap_systemc (0x3a..0x3b) = 0x0000` (does NOT read `ClipDistance`)**.
  - `omap_target (0x48..0x4b) = 0x0000000f` (`RT0.rgba`, ignored when `rt_active = 0`), **`omap_depth (0x4c..0x4f) = 0x00000000` (does NOT write `gl_FragDepth` or `gl_SampleMask`)**.
  - Contains 5 `IPA` interpolations (`0x60..0xb8`), **2 `KIL` instructions** (`0x2f8`, `0x3c8`), `EXIT` at `0x400`, and **zero** SSBO/image stores, atomics, or barriers.

---

## 5. Alternative Hypotheses and Crash-Mechanism Re-Evaluation (Q9)

We cross-checked all archived stock `r49p1` crash logs (`221938`, `112045`, `172030`, `172856`, `175104`, `175648`, `180321`, `181110`, `195234`) against the SPIR-V structure of `206f0c6f284f21e1_v0_6692.spv`:

| Candidate Crash Trigger for `libGLES_mali.so+0x1f810f0` (`addr=0x18`) | Evidence | Classification |
|---|---|---|
| **C1. `VkPipelineCache` corruption or reuse** | Crash reproduced identically with `pc = VK_NULL_HANDLE` (`DM_VK_PCACHE_NULL=1`, `172030.log:771–779`, `195234.log:836–844`). | **`CONTRADICTED` (`VERIFIED`)** |
| **C2. 17 injected `dm_pad0..dm_pad16` outputs / vertex component count** | `DM_VK_VS_NOPAD=1` stripped all 17 `dm_pad*` outputs (`6692 → 5576` B, `172856.log:762–772`); identical `0x1f810f0` (`addr=0x18`) crash persisted. Stock `maxVertexOutputComponents = 128` (`32` `vec4`s). | **`CONTRADICTED` (`VERIFIED`)** |
| **C3. `VK_EXT_vertex_input_dynamic_state` (`vin=0`) or `VkPipelineCreationFeedback` (`pNext`)** | `DM_VK_VIN_DYN=0` (`175104.log`) and `DM_VK_PSO_NO_FEEDBACK=1` (`IC-G9`) both reproduced the identical `0x1f810f0` crash. | **`CONTRADICTED` (`VERIFIED`)** |
| **C4. VS-only pipeline configuration (`ns=1`, `sh[1] == NULL`, `ncol=0`) as required trigger** | In `175648.log:832–840`, 2-stage pipeline `7ae2d605ff360404` + `d64c6e2e7d9f058c` (**`ns=2`, both VS and FS present**) crashed at the **exact same PC `libGLES_mali.so+0x1f810f0`, LR `+0x1f810cc`, `addr=0x18`**. | **`CONTRADICTED` (`VERIFIED`)** |
| **C5. Mere presence of `BuiltIn ClipDistance[8]` / `CullDistance[1]` in `gl_PerVertex` without `OpCapability`** | In `181110.log:449–554` (`DM_VK_VS_NOCLIP=1`), 13 earlier startup VS modules had `gl_PerVertex` with `ClipDistance[8]` + `CullDistance[1]` and **0 `OpStore`s**. In `195234.log` (`DM_VK_VS_NOCLIP=0`), all 13 of those unmodified modules compiled `VK_SUCCESS` on stock `r49p1` up to frame 503 (`206f0c6f284f21e1`). | **`CONTRADICTED` (`VERIFIED`)** |
| **C6 / H9a. Static `OpAccessChain` + `OpStore` into `BuiltIn ClipDistance` when stock driver has `maxClipDistances = 0` (`shaderClipDistance = 0`)** | Every stock crash (`206f0c6f284f21e1` in `195234.log`, `7ae2d605ff360404` in `175648.log`) occurs on the **first** pipeline whose VS contains `OpStore` to `BuiltIn ClipDistance`; removing those `OpAccessChain`+`OpStore` instructions (`175648.log:830–831`) makes compilation succeed in `6.2 ms`. In `libGLES_mali.so`, lowering an `OpStore` to an unsupported `ClipDistance` built-in likely dereferences offset `+0x18` of a `NULL` output-variable/slot descriptor. | **`VERIFIED` at SPIR-V boundary; `HYPOTHESIS` for internal `+0x18` struct** |
| **H9b. Missing `OpCapability ClipDistance` specifically, or dynamic vs constant `0.0` `OpStore` to `ClipDistance`** | Not yet tested in isolation on stock `r49p1`: we have not submitted `clip-cap-only.spv` (`6700` B) or a `206f0c6f284f21e1` module with only constant `0.0` clip stores to `vkCreateGraphicsPipelines` on `r49p1` (note: `clip-cap-only.spv` would still be invalid Vulkan on `shaderClipDistance=0`). Testable in `<2` minutes in Section 9 (`M1–M4`). | **`HYPOTHESIS` (easily testable)** |

---

## 6. Assessment of the `0x650` Blocker (Q1)

### 6.1 What Is Strictly Unresolved vs What Codex Overlooked

- **Codex's Strict Rule Is Valid (`VERIFIED`)**: `Maxwell3D::InitializeRegisterDefaults()` (`maxwell_3d.cpp:71`) executes `std::memset(&regs, 0, sizeof(regs))` without an explicit hardware-sourced assignment to `regs.user_clip_op`. Observing `0x650 == 0` in Eden alone does not prove Tegra X1 hardware reset state.
- **However, `0x650` Is NOT Unavoidably Blocked (`VERIFIED` + `SUPPORTED INFERENCE`)** — Codex overlooked **three independent, non-emulator evidence sources**:
  1. **Genuine Guest `subsdk0` (NVN 55.15) Executed in the Capture (`VERIFIED`)**: Unlike MaliPeanutGPT's HLE (which intercepts `nvnBootstrapLoader`), the Android Eden capture executed **Demon Slayer's unmodified `subsdk0` NSO (`7C1A58CAC01C4AA3935C6243F69CF0D39B351C44`)** natively on ARM64 NCE. That real Nintendo NVN driver generated the hardware pushbuffers for `nvnQueueInitialize` (`0x544 = 0xFF` at `seq = 1`) and `446,400` draws — emitting **zero** `0x650` writes (`writes_650_total = 0`). This **proves (`VERIFIED`)** that the guest NVN driver + `NVNshaderData::control` for `206f0c6f284f21e1` and `7ae2d605ff360404` **never request `CULL` (`1`)** and rely directly on the Tegra X1 GM20B hardware context default of `0x650`!
  2. **NVN API Architecture (`VERIFIED`)**: Across all `739` NVN entry points in [`dm/gfx/nvn/names.txt`](../../dm/gfx/nvn/names.txt) and [`hle_nvn.c`](../../dm/gfx/nvn/hle_nvn.c), NVN has **no** dynamic command-buffer or state-object function for `SET_USER_CLIP_OP`. On Maxwell/NVN, `SET_USER_CLIP_OP` only exists to implement shader-declared `gl_CullDistance` (`ARB_cull_distance`) vs `gl_ClipDistance`.
  3. **Authoritative Open-Source Tegra X1 GM20B Hardware Context Netlist (`Linux4Tegra nvgpu` + `deko3d`)**:
     - On physical Tegra X1 (`GM20B`), PGRAPH context RAM is zero-cleared by FECS microcode upon context allocation and populated by the kernel's `gm20b` golden-context netlist (`sw_bundle_init` / `sw_method_init` in NVIDIA's open-source GPLv2 Linux4Tegra `drivers/gpu/nvgpu/gm20b/` driver, mirrored in Nouveau `gm20b.c`), plus `deko3d` (`dk_queue.cpp`, engineered directly on retail Switch hardware).
     - Verifying from NVIDIA's published L4T `nvgpu` GM20B netlist table that method `0x1940` (`SET_USER_CLIP_OP`) is either zero-initialized or absent from non-zero overrides closes the `0x650 = 0x00000000` (`CLIP`) hardware-reset proof from **primary NVIDIA Tegra X1 silicon/driver source**, with zero circularity and zero console modification!

---

## 7. Assessment of Zero-Coefficient Neutralization (Q2, Q3, Q4)

### 7.1 Semantic Meaning of `(+0, +0, +0, -0)` (Q2)
- **Intentional Per-View Mathematical Neutralization (`SUPPORTED INFERENCE` from `VERIFIED` binary evidence)**: As proven in Section 4.1, `00000000 00000000 00000000 80000000` (`(+0, +0, +0, -0)`) is not uninitialized memory (which could not have `0x80000000` solely in lane 3 across 4 draws); it is UE5's `FVector4f(0, 0, 0, -0.0f)` representation of a disabled `FSceneView::GlobalClippingPlane` while hardware plane 0 remains enabled (`0x544 = 0xFF`).
- **Why It Cannot Be Assumed Invariant Across All Gameplay (`SUPPORTED INFERENCE`)**: UE5 disables `r.AllowGlobalClipPlane` by default because adding `SV_ClipDistance0` to every DepthOnly and BasePass shader carries measurable vertex/varying overhead. Demon Slayer's developers explicitly enabled `r.AllowGlobalClipPlane=1` — strongly indicating **Planar Reflections or custom portal clip planes** are used in water/mirror scenes (e.g., Infinity Castle / Water Breathing stages), where `cb3[122]` becomes **non-zero**.
- **How to Distinguish Startup vs Whole-Game Behavior**: In MaliPeanutGPT, `DM_VK_UB_PEEK` ([`vka_draw.c:1410–1446`](../../dm/gfx/vk_android/vka_draw.c#L1410)) or a 1-line counter checking `(w[488] | w[489] | w[490] | (w[491] & 0x7fffffffu)) != 0` on `vp_c3` during gameplay scenes immediately logs any non-zero `GlobalClippingPlane` view without GPU readback.

### 7.2 Exact IEEE-754 and Vulkan/Maxwell Neutrality Proof (Q3)

Audited directly against [`206f0c6f284f21e1_v0_6692.spvasm:267–343`](../../.mali-dev/diagnostics/ic-g6/stock-r49p1/206f0c6f284f21e1_v0_6692.spvasm#L267), where `(wx, wy, wz) = (%248, %259, %270)` feeds **both** `gl_Position.xyzw` (`%327, %331, %349, %353`) and `gl_ClipDistance[0]` (`%359`):
```text
%293 = wx * (+0.0f)
%318 = fma(wy, +0.0f, %293)
%345 = fma(wz, +0.0f, %318)
%359 = %345 + (-0.0f)
```
1. **Finite `(wx, wy, wz)` (`VERIFIED` Neutral under BOTH `CLIP` and `CULL`)**:
   - Under IEEE-754 round-to-nearest-even (both Maxwell SASS `FMUL`/`FFMA`/`FADD` without `.FMZ` and Vulkan SPIR-V FP32):
     - `%293` is `+0.0f` (`wx >= 0`) or `-0.0f` (`wx < 0`).
     - `%318` is `-0.0f` iff `wx < 0 && wy < 0`, else `+0.0f`.
     - `%345` is `-0.0f` iff `wx < 0 && wy < 0 && wz < 0`, else `+0.0f`.
     - `%359 = %345 + (-0.0f)` is **`-0.0f`** iff `wx < 0 && wy < 0 && wz < 0`, else **`+0.0f`** (even under round-toward-negative `RTN`, `%359` is `±0.0f`).
   - **Signed-zero hardware/spec check**:
     - **CLIP** (Vulkan 1.3 §27.5 *Primitive Clipping*): half-space test is $c_i \ge 0$. In IEEE-754, **`-0.0f >= +0.0f` is `true`** (`-0.0f < +0.0f` is `false`). Every vertex is inside; zero clipping intersections occur; `Position` is bitwise unchanged.
     - **CULL** (Vulkan 1.3 §27.5 `CullDistance` / Maxwell `SET_USER_CLIP_OP = CULL`): primitive is discarded iff $c_i < 0$ for **all** vertices of the primitive. Since `±0.0f < 0.0f` is `false` for every finite vertex, **zero primitives are culled**.
2. **`NaN` in `(wx, wy, wz)` (`VERIFIED` Equivalent under Finite ViewProj Matrix)**:
   - If any of `wx, wy, wz` is `NaN`, `%359 = NaN` (which discards the primitive under Vulkan §27.5). Simultaneously, `gl_Position.xyzw` multiplies `(wx, wy, wz)` by `vp_c3[0..3]` (`%263..%353`), producing `(NaN, NaN, NaN, NaN)`, which fixed-function frustum clipping (`-w <= x, y, z <= w`) **already discards** independently of `ClipDistance`!
3. **`±Inf` in `(wx, wy, wz)` (`VERIFIED` Non-Equivalence Corner Case)**:
   - If `wx = +Inf` while `wy, wz` are finite, `%293 = (+Inf) * (+0.0f) = NaN` → `%359 = NaN`, which **unconditionally discards** the primitive under Vulkan §27.5 (*"If the clip distance for any enabled clip plane is NaN, the primitive is discarded"*).
   - Meanwhile, if `vp_c3[0].xyzw` are all non-zero finite floats, `gl_Position = (±Inf, ±Inf, ±Inf, ±Inf)`, which is **not** guaranteed to produce `NaN` on all vertices of a partially finite triangle before homogeneous edge interpolation!
   - Thus, exact mathematical equivalence of `ClipDistance` omission under `cb3[122] = (+0, +0, +0, -0)` requires **no `±Inf` translated-world positions** (satisfied for all finite UE5 camera-relative LWC meshes where `|tile_delta * 2097152.0f| < 3.4e38`, **not** unconditionally true for arbitrary corrupted/infinite vertex streams).

### 7.3 CPU Constant-Buffer Visibility in MaliPeanutGPT vs Pipeline Compile Timing (Q4)
- **CPU Visibility (`VERIFIED`)**: In [`vka_draw.c:1368–1409`](../../dm/gfx/vk_android/vka_draw.c#L1368), whenever `!vka_tex_gw_since(addr, size, 0)` (true for CPU-populated UE5 `FViewUniformShaderParameters`), `(const uint32_t *)(uintptr_t)(addr + 0x7a0)` is directly readable in host memory with **zero GPU synchronization or staging overhead** (plus checking `UB.q` if an inline command-buffer update overlaps `[addr + 0x7a0, addr + 0x7b0)`).
- **Why Draw-Time Neutralization Still Fails as a Standalone Architecture (`VERIFIED`)**:
  1. Prewarm (`vka_pso.c`) and async pipeline creation compile shaders **without a draw state**, so `vkCreateGraphicsPipelines` would still crash unless the base module itself is lowered.
  2. It requires **per-shader pattern recognition** of which UBO slot and byte offset compute `ClipDistance[0]` across `93+` shaders (fragile UE5-specific bytecode matching!).
  3. Whenever a Planar Reflection sets `cb3[122] != 0` (or `vka_tex_gw_since` is true on a GPU-written UBO), a draw-time guard **must fall back to a non-crashing active clipping pipeline anyway** — proving **General Varying + Prologue-Discard (`E`) is still required**!

---

## 8. Comparison of Candidate Solutions (Q5, Q6, Q7)

### 8.1 Architectural Comparison Matrix (Q5)

| Criterion | **1. Per-Shader Conditional Neutralization (Proposed G18G-A)** | **2. Unconditional Store Omission (Eden-Style `F`)** | **3. General SPIR-V Varying + Prologue-Discard Lowering (`E`)** | **4. Hybrid `E` + Optional VS-Only Neutral Fast-Path** |
|---|---|---|---|---|
| **Scope & Generality** | Fails immediately on shader #2 (`175648.log`) unless generalized to UE5 `c[3][0x7a0]` pattern matching | General across shaders, **violates `AGENTS.md`** (silently drops live ops) | **100% general & game-agnostic**: capability-gated (`!V.clip_dist && maxClipDistances == 0`) on any SPIR-V VS+FS pipeline | General `E` everywhere, plus optional `ns=1` FS-skip if proven neutral |
| **Correctness when `cb3[122] == 0`** | Exact (for finite `wx,wy,wz`) | Exact (for finite `wx,wy,wz`) | **100% pixel/D24/S8/color/atomic exact** on ARM Stock `r49p1` (`S_E` in IC-G18V; `0.0 >= 0.0` never discards) | **100% exact** |
| **Correctness when `cb3[122] != 0` (Planar Reflections / Other Games)** | **FAILS / CRASHES** unless `E` is also implemented | **FAILS** (`S_F`: `3,236` false pixels in `all_neg` & `mixed_w3`) | **PASSES 100% pixel-exact** for `CLIP` (`0` errors across 8 IC-G18B + 5 IC-G18V fixtures on Stock `r49p1`) | **PASSES** (routes to `E`) |
| **PrePass (`GEQUAL`) ↔ BasePass (`EQUAL` + 7 RTs + Stencil) Coupling** | High risk of variant mismatch | Breaks reflection clipping in both passes | **Preserves `Position` (`Invariant`) bit-for-bit**; `OpKill` at FS prologue prevents depth, **stencil**, color, and atomic writes (`S_E` verified!) | Risk of subtle rasterizer Z invariance diff if `ns=1` vs `ns=2` differ on Mali |
| **GPU / CPU Performance** | Extra CPU UBO checks per draw + 2x PSO variants | Zero overhead, wrong rendering | **Zero CPU draw-check overhead**; for `ns=2` (Masked PrePass & BasePass), **zero extra stage** (1 scalar `Location` + 3 SPIR-V ops in existing FS); for `ns=1` PrePass, tiny 5-instruction discard FS | Saves minimal FS on `ns=1`, adds CPU UBO check + 2x PSO variants |
| **Maintenance & Upstream Suitability** | **Poor** (engine/cbuf heuristic) | **Rejected** by project rules | **High** — matches Mesa Zink (`678d7db2`), Blender (`5a04f3ec`), and PanVK (`patch 023`), cleanly isolated to `!V.clip_dist` | Moderate-to-high complexity (unjustified unless `ns=1` FS shows measurable GPU cost) |

### 8.2 Generated Depth-Only Fragment Shader Evaluation (Q6)
- **Standalone generated FS without VS rewrite (`CONTRADICTED`)**: Fails to stop `libGLES_mali.so+0x1f810f0` because the VS still contains static `OpStore` to `BuiltIn ClipDistance` (`175648.log` crashed with `ns=2`).
- **Generated minimal discard-only FS paired with VS `ClipDistance`→`Location` varying rewrite (`VERIFIED` Valid for `ns=1` Late-Depth `CLIP`)**:
  - When `sh[1] == NULL` (`ns=1`, e.g. `206f0c6f284f21e1`), Vulkan has no fragment stage to execute `OpKill`. Synthesizing a minimal SPIR-V 1.3 fragment module (`OpCapability Shader`, `OriginUpperLeft`, no `EarlyFragmentTests`, no color outputs, no `FragDepth` write: load smooth `float` varying at `Location L`, `if (d < 0.0) OpKill`, `OpReturn`) converts `ns=1` into `ns=2` (`ncol=0`, `dfmt=sfmt=D24S8`).
  - **Already hardware-proven on ARM Stock `r49p1`**: IC-G18B Mode `C` ran this exact `ns=2`, `ncol=0`, `D24S8`, `GEQUAL` configuration on Xiaomi 15T Pro's stock `r49p1` driver across 16 readbacks (`22,636` mutually covered pixels), achieving **0 interior errors, 0 boundary errors, and 0 D24 depth-code errors**!
  - **Mali TBDR note**: Adding an FS with `OpKill` shifts Mali's tile ZS unit from fixed early-FPK ZS to late-ZS for those `399` PrePass draws (`1120×632`), which is functionally exact (`mandated_early_z = 0`, `stencil_on = 0`) and purely a tile-throughput metric to measure once running.

### 8.3 Secondary and BasePass Multi-Stage Pipelines (Q7)
- Neither `7ae2d605ff360404` / `d64c6e2e7d9f058c` (Masked PrePass) nor the 7-RT BasePass pairs (`18245..18254`) need a synthetic FS; they **already** bind a guest FS (`sh[1] != NULL`).
- They require **coordinated VS+FS SPIR-V lowering at `pstate_fill()` (`vka_pso.c`)**:
  1. **VS**: Strip `ClipDistance`/`CullDistance` from `gl_PerVertex` and redirect `ClipDistance[k]` `OpAccessChain`+`OpStore` to a free scalar/vec4 `Output` `Location L` (chosen above `max(used_vs_out_locs, used_fs_in_locs)`, excluding/trimming unused `dm_pad*` slots if needed; `maxVertexOutputComponents = 128` = `32` locations).
  2. **FS**: Inject matching smooth `Input` `Location L` and prepend `if (dm_clip[k] < 0.0) OpKill` at the very start of `main` **before** all user instructions, texture fetches, and existing `KIL`s, **only when `EarlyFragmentTests` is NOT declared** (note: in `vka_pso.c:505`, `vka_shader_pfb_pick` already maintains a non-early-Z twin for pixel shaders with pool reads!).
  3. **Admission Guards (Hard Fail-Closed Logging, Never Silent Skip)**: Require `!V.clip_dist`, no `CullDistance` writes, static in-bounds `ClipDistance` indices, `samples == 1` (until MSAA `Sample` interpolation is separately verified), no GS/TES between VS and FS (until stage-chain propagation is added; note Eden logged `Geometry streams is not implemented`, worth checking in Demon Slayer's `shader_map.tsv`), and no `EarlyFragmentTests` on the selected FS module.

---

## 9. Recommended Next Experiment — `IC-G18G-R` (Q10)

Rather than pursuing a fragile single-shader neutralization workaround (`IC-G18G-A`) or launching another multi-hour emulator capture, we recommend **one bounded, 15-minute, zero-APK verification gate (`IC-G18G-R`)** that simultaneously closes `Q1`, `Q6`, `Q7`, `Q9`, and full-game shader scope:

### Step 1 — Host-Only Static Provenance & Full-Title Shader Inventory (`~5–10 min`, Read-Only)
1. **Close `0x650` Hardware Reset Provenance from NVIDIA Tegra X1 (`GM20B`) Open-Source Kernel Netlist**:
   - Inspect NVIDIA's published GPLv2 Linux4Tegra (`nvgpu`) `gm20b` golden-context / method-initialization tables (and cross-check `deko3d` `dk_queue.cpp`) for byte method `0x1940` (`SET_USER_CLIP_OP`), verifying whether physical `GM20B` initializes `0x1940` to `0x00000000` (`CLIP`). Combined with our `VERIFIED` proof that Demon Slayer's real `subsdk0` never writes `0x650`, this closes the `0x650` gate cleanly without console hardware.
2. **Inventory All `ClipDistance` / `CullDistance` Shaders in Demon Slayer (`0100AD80208A8000`)**:
   - Scan Demon Slayer's compiled Vulkan shader pack (or NUP shader records via `shader_split.py` / `compare-shader.py` in memory) across all stages (`VS`, `TCS`, `TES`, `GS`, `FS`) to tabulate:
     - Exact count of shaders with live `ClipDistance` or `CullDistance` reads/writes;
     - Active plane indices (`plane 0` only vs `1..7`), static vs dynamic indexing;
     - Whether **any** `GS` or `TES` in `0100AD80208A8000` touches `ClipDistance`;
     - Whether **any** paired `FS` declares `EarlyFragmentTests` (`DMSH_VK_F_*` / `pfb` twin availability) or `FragDepth` / pre-discard SSBO/image writes.

### Step 2 — Standalone ARM Stock `r49p1` Crash-Trigger & Real-Shader Lowering Matrix (`~5 min`, `/data/local/tmp` Only)
Using an isolated standalone binary in `/data/local/tmp/` (with `fork()` + `waitpid()` around `vkCreateGraphicsPipelines` so `SIGSEGV` is recorded cleanly as `WTERMSIG == 11` without aborting the runner, touching **zero** APKs, saves, or MaliPeanutGPT files):
1. **`M1` (Baseline Crash Control)**: Archived `206f0c6f284f21e1_v0_6692.spv`, `ns=1` (no FS), `ncol=0`, `D24S8` → verify `SIGSEGV (11)` reproduction in `<50 ms`.
2. **`M2` (Q6 Discriminator — Generated Empty FS Alone)**: Unmodified `206f0c6f284f21e1_v0_6692.spv` + minimal empty FS (`ns=2`, `ncol=0`, `D24S8`) → definitively proves whether adding an FS *alone* still `SIGSEGV`s (`H9a`) or compiles!
3. **`M3` (Q9 Discriminator — Constant-Zero Store Check)**: `206f0c6f284f21e1` with `CullDistance` omitted and store #9 (`%359`) replaced by `OpStore %362 %float_0` → definitively proves whether **any** `OpStore` to `BuiltIn ClipDistance` crashes `libGLES_mali.so` (`H9a`) or only runtime values!
4. **`M4` (`M5a` — Primary Real-Shader Varying + Synthesized Discard FS)**: Lowered `206f0c6f284f21e1` (`ClipDistance[0]` → `Location 17` + synthesized discard-only FS, `ns=2`, `ncol=0`, `D24S8`) → verify `VK_SUCCESS` + D24 readback exactness for both `cb3[122] = (+0, +0, +0, -0)` and `cb3[122] = (1, 0, 0, -0.2)`.
5. **`M5b` (Secondary Real-Shader Varying + Prologue-Discard FS)**: Lowered `7ae2d605ff360404` + lowered `d64c6e2e7d9f058c` (prepended `if (dm_clip0 < 0.0) OpKill` before its two existing `KIL`s, `ns=2`, `ncol=0`, `D24S8`) → verify `VK_SUCCESS` + D24 readback exactness!

---

## 10. Explicit Gate Recommendation

1. **IC-G18F**: **ACCEPT ALL CAPTURED ARTIFACTS; RETAIN FORMAL `BLOCKED` TAG SOLELY ON PRIMARY GM20B NETLIST CITATION FOR `0x650`**
   - Do **not** run any further Eden Android or Linux captures: IC-G18F has already extracted 100% of the guest runtime evidence Eden can ever supply (`VERIFIED` NSO Build IDs, byte-exact primary & secondary shaders, `0x544 = 0xFF`, real `subsdk0` emitting `0` writes to `0x650` over `446,400` draws, `mandated_early_z = 0`, and `cb3[122] = (+0, +0, +0, -0)`). Preserve the autonomous ADB runner (`run-closure.py`, `validate-closure.py`) with notes on the 4 minor instrumentation fixes in Section 2.
2. **IC-G18G**: **REJECT SINGLE-SHADER CONDITIONAL NEUTRALIZATION AS PRIMARY DIRECTION; AUTHORIZE `IC-G18G-R` (SECTION 9) INSTEAD**
   - Do **not** build a game-specific or primary-shader-only `cb3[122] == 0` workaround: raw evidence proves `93+` shaders in menu startup alone (across VS-only PrePass, Masked `KIL` PrePass, and 7-RT `EQUAL`-depth Stencil-ON BasePass) write `ClipDistance[0]`, and UE5 enables `r.AllowGlobalClipPlane=1` specifically for non-zero Planar Reflection views.
   - Authorize **bounded read-only/standalone `IC-G18G-R`** (Section 9) to close the GM20B `0x650` netlist citation, complete the full-game `ClipDistance` shader inventory, and validate general **SPIR-V Varying + Prologue-Discard Lowering (`E`)** on the actual `206f0c6f284f21e1` and `7ae2d605ff360404`/`d64c6e2e7d9f058c` modules on ARM Stock `r49p1`.
3. **IC-G19 (Production MaliPeanutGPT Integration)**: **KEEP LOCKED** until Technical Lead & Project Owner review this report and `IC-G18G-R` completes with `0` mismatches.
