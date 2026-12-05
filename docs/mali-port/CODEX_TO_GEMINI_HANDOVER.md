# Operation Infinity Castle — Codex to Gemini Handover Reconstruction

- **Target Hardware**: Xiaomi 15T Pro (MediaTek Dimensity 9400+, ARM Mali-G925 Immortalis MC12)
- **Primary Target Driver**: ARM proprietary stock Vulkan driver `v1.r49p1-03bet0` (`driverID=9`, `0xc401000`, Vulkan `1.3.278`)
- **Title Under Investigation**: Demon Slayer — The Hinokami Chronicles 2 (`0100AD80208A8000`, Update `1.80` / `v917504`, UE 5.3.2, SDK `16.2.3` / NVN `55.15`)
- **Handover Span**: From Gemini's last verified checkpoint (**IC-G11A**, `a8969569+dirty`, `2026-12-05`) through Codex's final checkpoint (**IC-G18E**, commit `d614ba06`, `2026-12-06`) and Gemini's independent audit (**IC-G18V**).
- **Status Vocabulary**: `VERIFIED`, `REPRODUCED`, `SUPPORTED BUT UNCONFIRMED`, `INCONCLUSIVE`, `FAILED`, `BLOCKED`, `NOT TESTED`.

---

## 1. Project State Before Codex Took Over

At the end of Gemini's prior session (`2026-12-05`), the repository was on branch `operation-hyrule-ii` at commit `a8969569` (tag `h2b-eclipse-validated`), with all prior validated milestones intact (`FirstKickoff`, `FlowState`, `M8B`, `M9` BCn/ASTC, `Operation Hyrule`, `Hyrule II` H2A/H2B, `Operation Fidelity` ZeroFG + True Super Resolution + Graphics Unification).

Uncommitted working-tree diagnostic changes from IC-F through IC-G11A were present in `dm/gfx/vk_android/`, `dm/host/crash.c`, `docs/env_switches.tsv`, and untracked `vka_crumb.{c,h}` plus IC-A..IC-G11 reports. Gemini had established:

- **REPRODUCED**: Stock ARM `r49p1` consistently crashed with `SIGSEGV` (`SEGV_MAPERR`, read of `0x18`) at `libGLES_mali.so+0x1f810f0` (`LR +0x1f810cc`) during `vkCreateGraphicsPipelines` for VS `206f0c6f284f21e1` (`6692` B, no FS, `ncol=0`, `D24_UNORM_S8_UINT`, null pipeline cache).
- **REPRODUCED (IC-G10)**: Stripping `ClipDistance` and `CullDistance` from `206f0c6f284f21e1` (`6692 -> 6264` B, `removed_members=2`, `removed_stores=9`) allowed the first pipeline to compile in `6.2 ms`, after which a second 2-stage pipeline (`VS 7ae2d605ff360404` / `FS d64c6e2e7d9f058c`) crashed at the same driver offsets.
- **FAILED (IC-G11 / IC-G11A)**: Generalizing `DM_VK_VS_NOCLIP=1` with a conservative zero-store analyzer caused `206f0c6f284f21e1` to be rejected first with `read_or_escape` (`180321.log`) and then with `nonzero_write` (`181110.log`), restoring the original stock crash.
- **INCORRECT HISTORICAL HYPOTHESIS CARRIED INTO HANDOVER**: IC-G10's report described the nine removed stores as "8 ClipDistance + 1 CullDistance zero-stores". Gemini's session terminated before IC-G11B could audit the ninth store.

---

## 2. Chronological Milestone History (Codex Period)

| Milestone | Scope | Key Outcome | Status |
|---|---|---|---|
| **IC-G11B** | Forensic audit of the 9 removed stores & `nonzero_write` rejection | Disproved "9 zero stores / CullDistance" hypothesis. All 9 removed stores target `ClipDistance`; store #9 (`OpStore %362 %359`, word `1621`) writes a live runtime FP32 dot-product (`OpFAdd %345 %358`) to `ClipDistance[0]`. Current C analyzer correctly refused it (`CASE B`). | **VERIFIED** |
| **IC-G12** | Device capability audit, IC-G11A log/dump recovery, native candidates A–E | Pulled device dump matching IC-G6 SHA-256 (`22090154...`). Captured `stock-vkjson.json`: ARM `r49p1` reports `shaderClipDistance=0`, `shaderCullDistance=0`, `maxClipDistances=0`, `maxCullDistances=0`, `maxCombinedClipAndCullDistances=0`, `maxVertexOutputComponents=128`. Original SPIR-V omits `OpCapability ClipDistance` despite live write. All native candidates A–E ruled out on stock. | **VERIFIED** |
| **IC-G13** | Guest Maxwell clip-state & NVN HLE audit | Identified Maxwell B197/C797 `SET_USER_CLIP_ENABLE` (`0x1510` / word `0x544`) and `SET_USER_CLIP_OP` (`0x1940` / word `0x650`, CLIP=`0`, CULL=`1`). Verified Android HLE NVN replay (`hle_nvn.c`, `vka_draw.c`, `vka_exec.c`) has no fields or records for user-plane enable/op (`CASE C`). | **VERIFIED** |
| **IC-G14** | Four-driver audit + `DM_VK_CLIP_DIAG=1` diagnostic APK `0.20-icg14-diagnostic` | Audited Stock `r49p1`, Faux123 v1.1.9 (`609e653f61`), Zenith Blue (`795ca7ff3e`), and PanVK kbase Mesa 27 (`58f2c55854`). PanVK kbase progressed with `placed=0, fd_alias=0, staging=1`. Built & installed `0.20-icg14-diagnostic` (`153/153` profiles preserved). | **VERIFIED** |
| **IC-G15** | Controlled IC-G14 A/B/C log closure + offline varying/FS-discard prototype | A (`195234`) confirmed stock `0/0` clip/cull, `0/0/0` limits, active GEQUAL depth test/write, stencil OFF, discard OFF, full-call crash. B (`195317`) and C (`195435`) proved Faux123 (`1/1`, `8/8/8`) creates the full pipeline even with `DM_VK_GPL=0`. Prototype transformed VS failed `spirv-val` because `spirv-as --target-env vulkan1.3` upgraded SPIR-V 1.3 -> 1.6 (`OpEntryPoint` Uniform `%19` error). | **VERIFIED** (A/B/C) / **FAILED** (first VS asm) |
| **IC-G16** | Offline SPIR-V 1.3 recovery + HLE provenance audit | Assembling with `--target-env spv1.3` fixed validation (only word 1 version header differed). Recovered VS (`6788` B) and generated FS (`0x01`, `0x00`, `0x85`) passed `spirv-val --target-env vulkan1.3`. Confirmed HLE boundary cannot produce native `0x544`/`0x650` (`Decision D`). | **VERIFIED** (offline) / **BLOCKED** (guest state) |
| **IC-G17** | SDK 16.2.3 / NVN 55.15 / NUP / Eden v0.2.1 feasibility audit | Verified NUP Update `917504` NSO Build IDs (`main`, `subsdk0`, `sdk`) match `game.tsv` and `195234.log`. Confirmed HLE replaces `nvnBootstrapLoader`; no user-clip API in 739 NVN thunks. Identified Eden `DmaPusher`/`Maxwell3D`/`DrawManager` hook points, but stock Eden v0.2.1 zip + loose NUP had no verified runnable trace path (`Decision C`). | **VERIFIED** (audit) / **BLOCKED** (capture) |
| **IC-G18** | Standalone Vulkan depth/coverage harness (`ic_g18_depth.cpp`) — Mode A | Offline PASS for 7 SPIR-V 1.3 modules. On Xiaomi 15T Pro, **Faux123 A** (native VS-only `ClipDistance`) **FAILED** coverage: all-negative case wrote `4315` samples against `0` expected. Execution stopped at predeclared gate; B and C skipped. | **FAILED** (native VS-only A) / **REPRODUCED** |
| **IC-G18B** | Standalone B/C (Faux123 + Stock) and PanVK G925 D/E continuation | **Faux123 B**, **Stock ARM r49p1 C**, and **PanVK G925 E** (varying + FS discard) all **PASSED** 8/8 cases (0 coverage diff, 0 D24 error, 2x byte-identical). **PanVK G925 D** (native VS-only) **FAILED** (`4315` writes in all-negative). Direct `dlopen` ICD loader introduced after hooked loader SIGSEGV'd on PanVK G925. | **VERIFIED** (B/C/E PASS, D FAIL) |
| **IC-G18C** | Native control matrix (N1, N1c, N2, U1, Uc) on Faux123 & PanVK G925 + guest audit | `N1`, `N1c`, `U1`, `Uc` **PASSED** on both drivers (adding an empty FS restored clipping!). `N2` (FS reads `ClipDistance`) **PASSED** on Faux123 and **FAILED** on PanVK G925 (`4315` depth writes + RG32F `(-1, 0)` in all-negative). 20 processes, 256 readbacks, 100% reproducible. | **VERIFIED** |
| **IC-G18D** | Local guest reference acquisition check + historical ENV reconciliation | Confirmed local NUP Update `917504` and 3 NSO Build IDs. Stopped at go/no-go gate (no local trace-capable build/capture). Reconciled `DM_VK_CS_LANE=0` (`164219`, `164427`) and `DM_VK_PREWARM=0` (`164427`, `164601`) in `IC_TEST_MATRIX.md`. | **BLOCKED** (capture) / **VERIFIED** (inventory) |
| **IC-G18E** | Eden Nightly (`4ddefde5e1`) source/log audit + PanVK side-effect/early-test differential (`D,E,L,F,Da,Ea,Fa`) | Verified Eden omits unsupported ClipDistance stores when `maxClipDistances=0`. Ran 14 PanVK G925 processes (34 PSOs, 112 executions, 448 readbacks): `D` & `E` **PASS**; `L` **FAIL** before-atomic (`4315`); `F` **FAIL** clipping (`3236`); `Da` & `Ea` **FAIL** Early-ZS depth/stencil (`4315/4315`). Audited 161,235 unmapped reads & `core/memory.cpp:551` assert separately. Committed as `d614ba06`. | **VERIFIED** (with 3 audit corrections in IC-G18V) |

---

## 3. Commit Hashes, Tags, and Checkpoints

- **Current Branch**: `operation-hyrule-ii`
- **HEAD**: `d614ba069075aac4c003b6fc3e323a0efa35dec2` (`research: record IC-G18E Eden clipping differential`, `2026-12-06 06:13:38 +0700`) — contains 5 files (`dm/tools/diagnostics/ic_g18e_{build,compare,logs,run}.py`, `docs/mali-port/IC_G18E_EDEN_DIFFERENTIAL_REPORT.md`).
- **Last Validated Production Tag**: `a8969569` (`tag: h2b-eclipse-validated`, Operation Eclipse — `DM_VK_TBUF_GW=0` default on Mali).
- **Preceding Preserved Tags**: `h2a-writeback-validated` (`0343c916`), `fidelity-unified-checkpoint` (`b828064b`), `fidelity-tsr-checkpoint` (`1a41b1b1`), `fidelity-fluidmotion-checkpoint` (`1e2e216a`), `fidelity-fg-x2-validated` (`28ba2331`), `m10c-validated`, `m10b-validated`, `m10u-0111-validated`, `m11-operation-hyrule-complete`, `m9c-dpp-validated`, `m9b4-gemini-validated`, `m9u-0110-validated`.
- **Staged Index**: Empty (`git diff --cached --stat` empty).
- **Stash**: `stash@{0}: On m7a-upstream-019: wip from failed m7a-upstream-019` (pre-existing, untouched).
- **Uncommitted Working-Tree State**: All IC-F..IC-G14 C diagnostics, IC-G15/IC-G18 Python/C++ diagnostic tools, IC-A..IC-G18D reports, and `STATE.md`/`ROADMAP.md`/`DECISIONS.md`/`IC_TEST_MATRIX.md` edits remain uncommitted in the working tree (preserved untouched).

---

## 4. Source Files Modified (Working Tree vs `HEAD`)

### Tracked Modified Files (`12 files, +355 / -14`)
- `dm/gfx/vk_android/vka.h` (+7): `vka_clip_diag_target()`, `vka_clip_diag_replay()`, `vka_shader_nopad_module()`, `vka_shader_noclip_module()`.
- `dm/gfx/vk_android/vka_ctl.c` (+4/-?): diagnostic env switch registration (`DM_VK_CLIP_DIAG`, `DM_VK_VS_NOCLIP`, `DM_VK_VS_NOPAD`, `DM_VK_PSO_NO_FEEDBACK`, `DM_VK_PCACHE_NULL`, `DM_VK_BREADCRUMB`).
- `dm/gfx/vk_android/vka_dev.c` (+20): `DM_VK_CLIP_DIAG=1` physical/requested clip/cull & GPL capability logging (read-only logging; feature requests unchanged).
- `dm/gfx/vk_android/vka_draw.c` (+19): `DM_VK_CLIP_DIAG=1` pre-lookup draw state snapshot (bounded 32 entries).
- `dm/gfx/vk_android/vka_exec.c` (+4): `vka_clip_diag_replay()` frame/queue accessor.
- `dm/gfx/vk_android/vka_pso.c` (+59): breadcrumb hooks, `DM_VK_PCACHE_NULL`, `DM_VK_PSO_NO_FEEDBACK`, `DM_VK_VS_NOPAD`/`DM_VK_VS_NOCLIP` opt-in gates, `clip_diag_pipeline()` bounded logger.
- `dm/gfx/vk_android/vka_shader.c` (+212): `vka_shader_nopad_module()` and `vka_shader_noclip_module()` (conservative zero-store analyzer, default OFF).
- `dm/host/crash.c` (+3): breadcrumb dump call on signal handler.
- `docs/env_switches.tsv` (+6): documentation of diagnostic env switches.
- `docs/mali-port/DECISIONS.md` (+8): ADR-008 and ADR-009.
- `docs/mali-port/ROADMAP.md` (+17): IC-G11B..IC-G18D timeline.
- `docs/mali-port/STATE.md` (+10): IC-G13..IC-G18E checkpoint summaries.

### Untracked Source & Diagnostic Files
- `dm/gfx/vk_android/vka_crumb.c`, `dm/gfx/vk_android/vka_crumb.h` (Gemini IC-F breadcrumbs).
- `dm/tools/diagnostics/ic_g15_clip.py`, `test_ic_g15_clip.py`, `ic_g18_depth.cpp`, `ic_g18_fixtures.py`, `ic_g18_run.ps1` (Codex standalone diagnostics).
- `docs/mali-port/IC_A_BASELINE_REPORT.md` .. `IC_G18D_GUEST_REFERENCE_ACQUISITION_REPORT.md`, `IC_TEST_MATRIX.md`.
- Root prompt/handover files: `IC_G15_PROMPT.md` .. `IC_G18E_PROMPT.md`, `IC-G18_QWEN_RESUME.md`.

### Committed Diagnostic Files (`d614ba06`)
- `dm/tools/diagnostics/ic_g18e_{build,compare,logs,run}.py`
- `docs/mali-port/IC_G18E_EDEN_DIFFERENTIAL_REPORT.md`

---

## 5. Diagnostic Infrastructure Introduced by Codex

1. **`DM_VK_CLIP_DIAG=1`** (`0.20-icg14-diagnostic`): Logs advertised vs requested `shaderClipDistance`/`shaderCullDistance`/GPL flags, clip/cull limits, per-draw depth/stencil/sample state before pipeline lookup, and keyed full/GPL pipeline creation calls without altering rendering behavior.
2. **Offline SPIR-V Rewrite Prototype (`ic_g15_clip.py`, `test_ic_g15_clip.py`)**: Rewrites `BuiltIn ClipDistance` writes into smooth scalar outputs (`Location 17`, `Component 0..3`) and synthesizes a depth-only `OpFOrdLessThan` + `OpKill` FS; enforces strict admission rejections (CULL, stencil, MSAA, early tests, pointer escapes, dynamic indices).
3. **Standalone Android NDK Vulkan Harnesses**:
   - `ic_g18_depth.cpp` + `ic_g18_fixtures.py` + `ic_g18_run.ps1`: Depth-only D24S8 offscreen readback harness (`A/B/C`).
   - `.mali-dev/diagnostics/ic-g18/run-g18de-.../` direct `dlopen` ICD loader (`D/E` on PanVK G925).
   - `.mali-dev/diagnostics/ic-g18c/native_controls.cpp`: Added RG32F color attachment + `noop`/`constant`/`consume` fragment shaders (`N1/N1c/N2/U1/Uc`).
   - `dm/tools/diagnostics/ic_g18e_{build,run,compare,logs}.py`: Added stencil replace (`S8`), RG32F color, two SSBO fragment atomics around an existing x-column discard, and `EarlyFragmentTests` variants (`D/E/L/F/Da/Ea/Fa`), plus Eden log summarizer.

---

## 6. Successful Experiments

- **VERIFIED — IC-G11B C Analyzer Replay**: Standalone replay of production `vka_shader_noclip_module()` reproduced `nonzero_write` on the verified `6692`-byte stock shader.
- **VERIFIED — IC-G12 Stock Capability Capture**: `adb shell cmd gpu vkjson` (`stock-vkjson.json`) proved stock ARM `r49p1` advertises `shaderClipDistance=0`, `shaderCullDistance=0`, limits `0/0/0`.
- **VERIFIED — IC-G14/G15 Controlled A/B/C**: Proved Faux123 compiles `206f0c6f284f21e1` (`path=full`, `VK_SUCCESS`) with `DM_VK_GPL=0`; stock crashes on the same full-pipeline call.
- **VERIFIED — IC-G16 SPIR-V 1.3 Recovery**: Transformed VS (`6788` B) and generated FS (`0x01`, `0x00`, `0x85`) passed `spirv-val --target-env vulkan1.3`.
- **VERIFIED — IC-G18B B/C/E Emulation**: Varying + fragment discard passed 8/8 synthetic single-sample depth-only fixtures with `0` coverage mismatches and `0` D24 error on Faux123 (`B`), ARM Stock `r49p1` (`C`), and PanVK G925 (`E`), 100% reproducible.
- **VERIFIED — IC-G18C N1/N1c/U1/Uc (+ Faux N2)**: Adding an FS restored exact clipped coverage on both Faux123 and PanVK G925; Faux123 also passed `N2`.
- **VERIFIED — IC-G18E Late `D` & `E`**: On PanVK G925, late-depth native VS+FS (`D`) and discard-first emulation (`E`) matched the CPU reference across depth, stencil, color, and single-triangle atomics (and in IC-G18V, `E` was independently verified **PASS** on **ARM Stock `r49p1`** as well).

---

## 7. Failed Experiments

- **FAILED — IC-G15 First VS Assembly**: `spirv-as --target-env vulkan1.3` upgraded header to SPIR-V 1.6, failing `OpEntryPoint` validation for Uniform `%19`. Resolved in IC-G16 via `--target-env spv1.3`.
- **FAILED — IC-G18 A (Faux123) & IC-G18B D (PanVK G925) Native VS-Only**: Both failed clipping coverage (`4315` writes vs `0` expected in all-negative).
- **FAILED — IC-G18B Initial Hooked PanVK G925 Launch**: `libnxadreno.so` crashed (`SIGSEGV`/`SEGV_ACCERR`, exit `139`) during initialization before physical-device reporting. Bypassed in standalone tests via direct `dlopen` ICD loading.
- **FAILED — IC-G18C PanVK G925 `N2`**: FS reading `gl_ClipDistance` wrote `4315` depth samples and RG32F `(-1.0, 0.0)` at `(30,30)` in the all-negative fixture.
- **FAILED — IC-G18E `L` (Discard After Atomic)**: Failed side-effect equivalence (`4315` before-atomics vs `0` expected in all-negative).
- **FAILED — IC-G18E `F` / `Fa` (Eden-Style Omission)**: Failed clipping equivalence (`3236` depth/stencil/color in `F`, `4315` depth/stencil in `Fa` for all-negative).
- **FAILED — IC-G18E `Da` & `Ea` (Forced `EarlyFragmentTests`)**: Both wrote `4315` depth and `4315` stencil in all-negative (and `4315` in crossing vs `2371` expected). Independently shown in IC-G18V to occur identically on **Faux123 `F_N_early`** and **ARM Stock `S_Ea`** because PanVK/Faux123 lower native `ClipDistance` to FS discard.

---

## 8. Rejected Hypotheses

| Hypothesis | Verdict | Disproving Evidence |
|---|---|---|
| Simple VRAM exhaustion causes `libGLES_mali.so+0x1f810f0` | **REJECTED** | IC-B (`163457.log`, ASTC ON) cut images ~60% (`2075 -> 835 MiB`, `MemAvailable 1995 MiB`), IC-E RAM Saver cut further (`MemAvailable 2593 MiB`), identical crash persisted. |
| Async PSO / `CS_LANE` / prewarm / worker / encoder concurrency race | **REJECTED** | IC-C/D/E/F (`CS_LANE=0, PSO_ASYNC=0, PREWARM=0, ENC=0, WORKER=0`) crashed inline on `RHIThread` with identical PC/LR/addr. |
| `VkPipelineCache`, `dm_pad*` padding, `VkPipelineCreationFeedback`, dynamic vertex input | **REJECTED** | IC-G5 (`pc=0x0`), IC-G7 (`NOPAD=1`), IC-G8 (`NO_FEEDBACK=1`), IC-G9B (`VIN_DYN=0`) all crashed identically. |
| IC-G10 removed 9 zero stores (8 ClipDistance + 1 CullDistance) | **REJECTED** | IC-G11B binary diff proved all 9 target `ClipDistance`, 0 target `CullDistance`, and store #9 (`word 1621`) writes live runtime FP32 `%359`. |
| Native `OpCapability ClipDistance` fix works on stock ARM `r49p1` | **REJECTED** | IC-G12 `stock-vkjson.json` proved `shaderClipDistance=0`, `maxClipDistances=0`. |
| Active GPL routing is required for Faux123 to survive target pipeline | **REJECTED** | IC-G15 Test C (`195435.log`, `DM_VK_GPL=0`) succeeded on `path=full` (`VK_SUCCESS`). |
| Eden's stock Mali behavior implements clipping emulation | **REJECTED** | IC-G18E pinned source (`4ddefde5e1`) proved Eden omits unsupported ClipDistance stores (`OutputAttrPointer` returns `std::nullopt`). |
| `0x544`/`0x650` can be read from MaliPeanutGPT's HLE NVN replay or `DM_NVN_CAPTURE` | **REJECTED** | IC-G13/G16/G17 proved HLE replaces `nvnBootstrapLoader` and never receives native Maxwell method packets. |

---

## 9. Partially Supported Hypotheses

- **SUPPORTED BUT UNCONFIRMED — `BuiltIn ClipDistance` without capability/support triggers stock `libGLES_mali.so+0x1f810f0`**: Stripping `ClipDistance` in IC-G10 let `206f0c6f284f21e1` compile in `6.2 ms`, and PanVK/Faux123 (which support/lower `ClipDistance`) do not crash there. However, the exact internal `libGLES_mali.so` fault path (`read 0x18`) is closed-source and unverified, and the secondary pipeline (`7ae2d605ff360404`/`d64c6e2e7d9f058c`) has not had its SPIR-V binaries audited.
- **SUPPORTED BUT UNCONFIRMED — Varying + discard-first FS emulation (`E`) is viable for bounded draw classes**: Independently proven exact on single-sample late-depth CLIP with no `EarlyFragmentTests`, no prior side effects, and no CULL semantics on Stock `r49p1`, PanVK G925, and Faux123. Production applicability remains blocked on guest `0x544`/`0x650` state, MSAA, GS/TCS/TES, queries, and real-game pipelines.

---

## 10. Remaining Unresolved Questions

1. **Guest Maxwell state for `206f0c6f284f21e1` (`UNKNOWN`)**: Effective `SET_USER_CLIP_ENABLE` (`0x544`), `SET_USER_CLIP_OP` (`0x650`), bound 3D class/subchannel, channel/context provenance, and guest instruction PC writing attribute `0x2c0`.
2. **Secondary crashing pipeline (`UNKNOWN`)**: Raw SPIR-V binaries, ClipDistance/CullDistance usage, and guest state for `VS 7ae2d605ff360404` / `FS d64c6e2e7d9f058c`.
3. **Depth destination consumer (`UNKNOWN`)**: Whether depth serial `506` (`1120×632`, `D24_UNORM_S8_UINT`) is later sampled, resolved, or depth-tested in Demon Slayer.
4. **Exact stock driver crash mechanism (`INCONCLUSIVE`)**: Why `libGLES_mali.so+0x1f810f0` dereferences `0x18` (whether missing `OpCapability ClipDistance`, `maxClipDistances=0`, or another compiler IR state).
5. **Vulkan Validation Layers on Android (`UNKNOWN`)**: No `VK_LAYER_KHRONOS_validation` binary was present on device or in SDK during IC-G18..IC-G18V.
6. **Broader rendering contract (`NOT TESTED`)**: MSAA/sample shading, geometry/tessellation stage chains, occlusion queries, transform feedback, depth bias, and Mali TBDR performance impact of adding an FS to depth-only passes.
7. **Eden memory burst causality (`INCONCLUSIVE`)**: Causal relationship between `core/memory.cpp:551` (`assert current_block != 65535`), `161,235` unmapped device reads, and Eden's final process state; completely separate from MaliPeanutGPT's stock `vkCreateGraphicsPipelines` SIGSEGV.

---

## 11. Current Production Renderer State

- **Active default behavior is unchanged from `h2b-eclipse-validated` (`a8969569`)**: Every Infinity Castle working-tree switch (`DM_VK_BREADCRUMB`, `DM_VK_PCACHE_NULL`, `DM_VK_VS_NOPAD`, `DM_VK_PSO_NO_FEEDBACK`, `DM_VK_VS_NOCLIP`, `DM_VK_CLIP_DIAG`) defaults to `0` (OFF).
- **No clipping emulation, global ClipDistance stripping, or capability spoofing exists in production code.**
- **All validated milestones remain intact**: FC27 playable 60 FPS baseline, Copy Mode `DM_VK_MALI_STAGING=1`, BCn CPU/GPU/Auto & Alias, ASTC 4x4, BOTW G-buffer/Classic RP/writeback (`H2A`), Stray/FC27 `DM_VK_TBUF_GW=0` (`H2B`), FluidMotion, ZeroFG (sole active FG; no LSFG auto-fallback), True Super Resolution, and Adreno/Turnip paths.

---

## 12. Current APK and Profile State

- **Installed Test APK on Xiaomi 15T Pro**: `MaliPeanutGPT-0.20-icg14-diagnostic-debug.apk`
  - Package ID: `dev.nxnative.peanutmali.m9b4.test`
  - Version: `0.20-icg14-diagnostic` (`versionCode 2000000`)
  - Size / SHA-256: `22,374,843` bytes / `00504834B79D00313681B9CD4F5F6AA7C3B83AB8DDC1A51791866BE7119BFDA0`
  - Certificate SHA-256: `af3f1f346201c66db8c5fe7b22115a6707e8f3926a7f1a870ee8b0b0b8aceb4e`
  - Profiles & Seeds: `153/153` profiles and `153/153` seeds verified byte-identical to `0.19.1-icg11a-diagnostic` (`-PnxGenericHost=true -PnxPackEngine=fake`).
- **Preserved Historical APKs** under `.mali-dev/artifacts/`: `0.8-m11d-classicrp`, `0.10-fidelity-superresolution`, `0.11-fidelity-unified`, `0.12-h2a-validated`, `0.12-h2b-eclipse`, `0.13-icf`, `0.14-icg2`, `0.15-icg5`, `0.16-icg7`, `0.17-icg8`, `0.18-icg10`, `0.19-icg11`, `0.19.1-icg11a`, `0.20-icg14`.

---

## 13. Regression Risks

1. **Premature ClipDistance stripping or varying+discard adoption**: Could silently corrupt active `CULL` draws, `EarlyFragmentTests` draws, pre-discard atomic/storage-image writes, or MSAA/query passes across all 153 titles.
2. **Uncommitted working-tree sprawl**: 12 tracked files and ~30 untracked files sit uncommitted on `operation-hyrule-ii`. Any future production commit or branch merge must carefully separate diagnostic instrumentation from production renderer changes and keep `h2b-eclipse-validated` (`a8969569`) intact.
3. **ZeroFG / TSR / Hyrule / Eclipse preservation**: Any future shader/pipeline cache key change (e.g., adding clip-state variant bits) must preserve prewarm compatibility, `vka_gkey` determinism, and non-Mali Adreno/Turnip behavior.

---

## 14. Reproduction Commands and Artifact Locations

All commands run from the repository root (PowerShell, using `$env:LOCALAPPDATA` for SDK/NDK paths; no hardcoded local paths):

- **Archived Evidence Roots** (gitignored under `.mali-dev/diagnostics/`):
  - Original target SPIR-V & stock/Faux logs: `.mali-dev/diagnostics/ic-g6/`, `ic-g10/`, `ic-g11b/`, `ic-g12/`, `ic-g14/`, `ic-g15/`
  - Offline varying+discard SPIR-V recovery: `.mali-dev/diagnostics/ic-g16/`
  - NUP/SDK/Eden v0.2.1 audit: `.mali-dev/diagnostics/ic-g17/`
  - IC-G18 A (`16` readbacks), IC-G18B B/C (`32`) & D/E (`32`): `.mali-dev/diagnostics/ic-g18/`
  - IC-G18C native controls (`256` readbacks): `.mali-dev/diagnostics/ic-g18c/native-20261206-032526-776088/`
  - IC-G18D acquisition inventory: `.mali-dev/diagnostics/ic-g18d/`
  - IC-G18E Eden logs, pinned source (`4ddefde5e1`), and side-effects (`448` readbacks): `.mali-dev/diagnostics/ic-g18e/`
  - IC-G18V independent audit & 22-process discriminating device runs: `.mali-dev/diagnostics/ic-g18v/`
- **Re-run IC-G18V Offline Audit** (all 784 Codex readbacks + Eden manifest/logs + 31 SPIR-V + PanVK binaries):
  ```powershell
  $ndk = "$env:LOCALAPPDATA/Android/Sdk/ndk/28.2.13676358/shader-tools/windows-x86_64"
  python -B dm/tools/diagnostics/ic_g18v_audit.py --tools $ndk --out .mali-dev/diagnostics/ic-g18v
  ```
- **Re-run IC-G18V Independent Device Probe** (ARM Stock `r49p1`, PanVK G925, Faux123):
  ```powershell
  $ndk = "$env:LOCALAPPDATA/Android/Sdk/ndk/28.2.13676358"
  $adb = "$env:LOCALAPPDATA/Android/Sdk/platform-tools/adb.exe"
  python -B dm/tools/diagnostics/ic_g18v_run.py --ndk $ndk --adb $adb --out .mali-dev/diagnostics/ic-g18v
  ```

---

## 15. Recommended Next Steps

1. **Keep IC-G19 LOCKED** until guest Maxwell state (`0x544` / `0x650`) for `206f0c6f284f21e1` is proven.
2. **Review and authorize IC-G18F** ([IC_G18F_GUEST_CAPTURE_PROPOSAL.md](IC_G18F_GUEST_CAPTURE_PROPOSAL.md)): Because IC-G18V independently verified that Eden Nightly (`4ddefde5e1`) ALREADY launched the exact matching v1.80 (`917504`) NSO Build IDs (`main`, `subsdk0`, `sdk`) on this device, an isolated, read-only bounded Maxwell register + shader-byte trace in Eden (or a desktop/Android instrumented reference build on the user's existing XCI+NSP) is the single highest-value next experiment to close the guest-state gate.
3. **Do not build or install a new MaliPeanutGPT APK** until IC-G18F resolves whether plane 0 is `DISABLED`, `ENABLED+CLIP`, or `ENABLED+CULL`.
