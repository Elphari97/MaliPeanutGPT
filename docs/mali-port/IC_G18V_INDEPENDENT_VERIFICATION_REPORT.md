# IC-G18V — Independent Verification Gate Report

- **Mission**: Independent audit of Codex's Operation Infinity Castle work (`IC-G11B` through `IC-G18E`), with emphasis on `IC-G18E`, PanVK native `ClipDistance` anomalies, Eden source/logs, and standalone hardware verification.
- **Target Hardware**: Xiaomi 15T Pro (`2506BPN68G`, Dimensity 9400+, ARM Mali-G925 Immortalis MC12, Android SDK 37).
- **Overall Gate Verdict**:
  - **Codex's core technical conclusions**: **VERIFIED** (with **4 material independent findings/corrections** detailed below).
  - **IC-G19 Production Implementation Gate**: **REMAINS LOCKED** (guest `0x544`/`0x650` state still `UNKNOWN`).
  - **Production Renderer / APK / Profiles / Saves / Prior Artifacts**: **100% PRESERVED UNCHANGED**.

---

## 1. Executive Summary of Independent Findings

Our independent verification audited every layer from raw SHA-256 artifacts to a brand-new exact-rational 4D homogeneous Sutherland-Hodgman CPU oracle and 22 new single-process Vulkan runs across **ARM Stock `r49p1`**, **PanVK G925 Mesa 27 (`58f2c55854`)**, and **Faux123 v1.1.9 (`609e653f61`)**.

While Codex's core engineering conclusions hold up cleanly, our independent audit uncovered **four significant findings that Codex missed or left unresolved**:

1. **Root Cause of ALL PanVK / Faux123 Native `ClipDistance` Anomalies Proven (Workstreams C & D)**:
   - Binary string inspection of the staged ICDs reveals `panvk_lower_clip_cull_fs.locs` / `panvk_lower_cull_dist_flags_intr` in **Faux123 v1.1.9** and `panvk_clip_dist0` / `panvk_clip_dist1` in **PanVK G925 Mesa 27**.
   - Byte-for-byte comparison of all 448 IC-G18E readbacks shows **`Da == Ea` is byte-identical across all 8 cases and all 4 channels (32/32 files)**, and **`D == E` is byte-identical across all 8 cases and all 4 channels (32/32 files)**.
   - New IC-G18V device runs prove that **Faux123 v1.1.9 (`F_N_early`) ALSO violates Vulkan `EarlyFragmentTests`** identically to PanVK G925 (`P_N_early`) and ARM Stock (`S_Ea`): `4315/4315/0` (D/S/C), `[0, 0]` atomics in `all_neg`, and `4315/4315/969`, `[1290, 969]` in `mixed_w3`.
   - New IC-G18V runs also prove **PanVK G925 `CULL_vsonly` FAILS (`4315/4315` in `all_neg`)** while **`P_CULL_late` and `F_CULL_late` PASS (`0/0/0 [0,0]` in `all_neg`, `3236/3236/3236 [4315,3236]` in `mixed_w3`)**.
   - **Conclusion**: Neither Faux123 nor PanVK G925 executes fixed-function pre-rasterization clipping on Mali-G925. Both lower native `gl_ClipDistance` and `gl_CullDistance` to **varyings + injected fragment-shader discard**. This single mechanism explains: (a) VS-only `A`/`D`/`CULL_vsonly` silent clipping/culling failure (no FS stage to inject discard into), (b) VS+FS late-depth `N1`/`N1c`/`D`/`CULL_late` success, (c) `Da`/`F_N_early` Early-ZS depth/stencil violation (hardware Early-ZS executes before the driver-injected FS discard), and (d) PanVK G925 `N2` failure (its lowering omits discard when the FS explicitly reads `BuiltIn ClipDistance`).

2. **Three Factual / Regex Omissions in Codex's Eden Log Audit (`ic_g18e_logs.py`)**:
   - **NSO Build IDs WERE logged**: Codex wrote *"the log does not print the three NSO Build IDs of the running reference."* Raw `eden_log.txt.old.txt:334–337` explicitly prints `build_id=DADF52C97D951FBCC95F1A7468A7FD3E` (`main`), `7C1A58CAC01C4AA3935C6243F69CF0D39B351C44` (`subsdk0`), `835C229763CE5C1816A70F875BD70CCD94A85041` (`sdk`), and `1C6DAA47389CB7915F054CBE9750A98EF821A78C` (`rtld`) — matching the v1.80 (`917504`) NUP and stock HLE `195234.log` verbatim. Codex missed them because `ic_g18e_logs.py` matched `Build ID` (space) instead of `build_id=` (underscore).
   - **5 `CreateGraphicsPipeline` Shader Exceptions Explains the 4 `.ash` Files**: Codex's `log-analysis.json` reported `"shader_failure": 0` and claimed the 4 `.ash` files had unverified provenance because `dump_guest_shaders` was off. Raw `eden_log.txt.old.txt` lines `446`, `528`, `581`, `585`, and `632` contain **5 `<Error>` records**: `vk_pipeline_cache.cpp:946:CreateGraphicsPipeline: Geometry streams is not implemented`. Pinned `vk_pipeline_cache.cpp:932–947` unconditionally executes `env.Dump(hash, key.unique_hashes[index])` inside `catch (const Shader::Exception&)` even when `dump_guest_shaders=false` — directly explaining the presence of `97eff8d019b4105e_gs.ash` and its paired VS/FS dumps, and confirming those dumps came from failed GS pipelines rather than `206f0c6f284f21e1`.
   - **Two Distinct `6553x` Counters**: `eden_log.txt.old.txt:333` (`65530` from `common/heap_tracker.cpp:25`) reports Linux `vm.max_map_count`, whereas line `474` (`core/memory.cpp:551`, `assert current_block != 65535`) is Eden's internal 16-bit `PageTable` block counter (`block_count.fetch_add(1)`). Both are verified in pinned source; causal linkage to the later `161,235` unmapped reads (`t=101.601s`) remains `INCONCLUSIVE`.

3. **Two Edge-Case Limitations in Codex's CPU Oracle (`ic_g18_fixtures.py`)**:
   - **No Vulkan Top-Left Tie-Breaking**: `ic_g18_fixtures.py:172` uses `all(t >= 0)` without top-left edge classification. Our exact-rational audit found pixel `(29, 66)` has sample center `(29.5, 66.5)` lying **exactly** on edge `v0(13,19)->v2(46,114)` (`w1 == 0`). It only matched GPU hardware (`4315`) because that edge is a **LEFT** edge. In our new `mirror_right_edge` fixture (midpoint `(98.5, 66.5)` on a **RIGHT** edge), all three Mali drivers produced **`4314`** (`3232` after `x%4` discard), matching our exact-rational Vulkan top-left oracle (`4314`) and exposing that `t >= 0` would overcount by 1 pixel on right/bottom edges.
   - **Hardcoded `4 // v[2]`**: `ic_g18_fixtures.py:155` computes `4 // w`, which is exact only for `w ∈ {1, 2, 4}` and silently corrupts non-power-of-2 weights such as `w = 3`. Our new `mixed_w3` fixture (`w = (1, 3, 2)`) validated exact perspective-correct clipping (`1290` clipped, `969` surviving) across all three drivers with 0 mismatches.

4. **First Side-Effect / Stencil / Atomic / Early-Test Verification on ARM Stock `r49p1` + First GPU `CLIP` vs `CULL` Verification**:
   - Codex only ran IC-G18E (`D/E/L/F/Da/Ea/Fa`) on PanVK G925 (`side_effects.cpp:201` required `support.shaderClipDistance`). IC-G18V executed `E`, `L`, `Ea`, and `F` directly on **ARM Stock `r49p1` (`driverID=9`)**, confirming `S_E` **PASSES** 5/5 cases across all 4 channels (D24, S8, RG32F, atomics) with `0` errors, while `S_L`, `S_Ea`, and `S_F` fail in the exact expected ways.
   - IC-G18V also executed the first hardware `gl_CullDistance[0]` discriminator (`P_CULL_late`, `F_CULL_late`), proving on real hardware that `CULL` rejects `all_neg` (`0/0/0 [0,0]`) while retaining the entire mixed-sign `mixed_w3` triangle (`3236/3236/3236 [4315,3236]`), cleanly diverging from `CLIP` (`969/969/969 [1290,969]`).

---

## 2. Workstream A — Evidence Integrity Audit

All checks executed via `dm/tools/diagnostics/ic_g18v_audit.py` (full machine-readable output archived at `.mali-dev/diagnostics/ic-g18v/audit_abc_results.json`):

- **Git History & Preservation**: Branch `operation-hyrule-ii`, `HEAD` at `d614ba06` over `a8969569` (`h2b-eclipse-validated`), clean index, 1 pre-existing stash on `m7a-upstream-019`. Zero destructive Git operations; all Codex reports and working-tree changes intact.
- **Original Crash Artifacts**: Independently verified identical crash signature `CRASH sig=11 addr=0x18 pc=0x73742160f0 (libGLES_mali.so+0x1f810f0) lr=0x73742160cc (libGLES_mali.so+0x1f810cc)` across all 7 locally archived stock crash logs (`221938`, `112045`, `172030`, `175648`, `180321`, `181110`, `195234`).
- **Original Target SPIR-V**: Stock (`ic-g6`), Faux123 (`ic-g6`), and IC-G11A device pull (`ic-g12`) all hash to `220901541DE62A6F0654088EAB99B76A969260AF5D2967F4B744083A9F8D83BF` (`6692` B).
- **Eden Source Manifest**: All **23/23** pinned files at commit `4ddefde5e1735304c7143d27d87f715709b88aa7` match their SHA-256 digests in `.mali-dev/diagnostics/ic-g18e/eden/source-manifest.tsv` (minor formatting note: line 1 has a leading UTF-8 BOM `\ufeff`).
- **Archived GPU Readbacks**: Independently opened, parsed, and re-evaluated all **784/784** prior raw readback files (`16` IC-G18 A + `32` IC-G18B B/C + `32` IC-G18B D/E + `256` IC-G18C + `448` IC-G18E) with zero missing files and 100% agreement with our independent 4D CPU oracle.

---

## 3. Workstream B — Independent 4D Homogeneous CPU Oracle

Rather than copying Codex's screen-space `affine()` (`sum(e * d * (4 // w))` + `t >= 0`), IC-G18V implemented an independent **exact-rational (`fractions.Fraction`)** reference directly over the IEEE-754 float32 clip-space vertices `(x_c, y_c, z_c, w_c, d_0, d_1)` unpacked from `cases.bin`:

1. **4D Homogeneous Sutherland-Hodgman Clipping**: Clips each triangle in 4D homogeneous space against the 6 Vulkan clip-volume planes (`-w <= x <= w`, `-w <= y <= w`, `0 <= z <= w`) and, for `CLIP` mode, against each enabled user half-space `d_p >= 0`. For `CULL` mode, rejects the entire triangle prior to rasterization iff all 3 vertices satisfy `d_p < 0` for any enabled plane `p`.
2. **Perspective Projection & Exact Vulkan Top-Left Rasterization**: Projects clipped polygon vertices to `[0, 128] × [0, 128]`, fan-triangulates, evaluates edge functions at `(x + 0.5, y + 0.5)` with exact Vulkan top-left tie-breaking (`a > 0` or `a == 0 and b > 0`), and quantizes `z/w` to `D24_UNORM` via round-to-nearest-even (`GEQUAL` depth test).
3. **Cross-Check Against Perspective-Correct Fragment Interpolation**: A second independent exact-rational evaluator rasterizes the unclipped triangle and computes `d_p(x,y) = (sum b_i d_i / w_i) / (sum b_i / w_i)`, rejecting iff `d_p < 0` (`OpFOrdLessThan`).

### Cross-Check Outcomes & Shared Assumptions
- **100% Pixel-Exact Agreement**: On all 8 IC-G18 fixtures, our 4D Sutherland-Hodgman oracle and our perspective-correct fragment oracle agree on all `16,384` pixels (`4315`, `4315`, `0`, `4315`, `2371`, `1145`, `1050`, `5125`) and match every passing GPU readback with `0` coverage mismatches and `0` D24 error.
- **Shared Assumptions Between Both References**: Single-sample (`1×`) center sampling at `(x+0.5, y+0.5)`, `OriginUpperLeft`, positive `w > 0`, depth range `[0, 1]`, no depth bias, no derivatives/helper-lane side-effect interactions, and `GEQUAL` depth comparison with constant per-triangle `z/w`.
- **Two Oracle Improvements Identified**: (1) Vulkan top-left tie-breaking (verified by `mirror_right_edge`: `4314` vs `4315`), and (2) exact general `w > 0` arithmetic instead of `4 // w` (verified by `mixed_w3` with `w = (1, 3, 2)`).

---

## 4. Workstream C — Independent Shader Controls & Spec Analysis

- **Independent SPIR-V Validation**: Ran `spirv-val.exe --target-env vulkan1.3` (NDK `28.2.13676358`) across all **31/31** archived `.spv` modules in `ic-g18/inputs/`, `ic-g18c/inputs/`, and `ic-g18e/side-effects/inputs/` — **31/31 PASS (exit 0)**, plus **10/10 PASS** for the new IC-G18V SPIR-V 1.3 modules.
- **Direct Verification of IC-G18E Shaders**: Inspected `Da0.fs.spvasm`, `E1.fs.spvasm`, `Ea1.fs.spvasm`, `L1.fs.spvasm`, `native1.vs.dis.spvasm`, `emu.vs.dis.spvasm`, `consume1.fs.spvasm`, and `noop.fs.spvasm`. Confirmed:
  - `Da0.fs` declares `OpExecutionMode %main EarlyFragmentTests`, performs `OpAtomicIAdd` (`before`), `gl_FragCoord.x & 3 == 0` -> `OpKill`, `OpAtomicIAdd` (`after`), `OpStore %color (11,22)`, and has NO `ClipDistance` input or clipping discard.
  - `E1.fs` / `Ea1.fs` test `OpFOrdLessThan %plane0 0.0` -> `OpKill` **before** `before` atomic; `L1.fs` places it **after** `before` atomic.
  - `F` uses `native0.vs.spv` (no `ClipDistance` output, `enable.shaderClipDistance = 0`) paired with `F0.fs.spv` (no clipping discard).

### Attribution of PanVK / Faux123 Configuration Discrepancies (vs Vulkan Spec)

Under the Vulkan 1.3 Specification (*Vertex Post-Processing — Primitive Clipping* and *Fragment Operations — Early Per-Fragment Tests*), `BuiltIn ClipDistance` clipping and `BuiltIn CullDistance` culling occur **prior to rasterization**. A clipped or culled primitive MUST NOT generate fragments, MUST NOT invoke the fragment shader, and MUST NOT execute early depth/stencil tests or updates — regardless of whether a fragment shader is bound, whether the fragment shader reads `ClipDistance`, or whether `EarlyFragmentTests` is declared.

| Discrepancy | Observed Behavior | Proven Root Cause | Attribution |
|---|---|---|---|
| **VS-only native `A` (Faux123), `D` (PanVK G925), `P_N_vsonly`, `P_CULL_vsonly`** | All-negative writes `4315` depth/stencil samples (no clipping/culling). | Mali-G925 PanVK/Faux123 implement `ClipDistance`/`CullDistance` via NIR FS-discard lowering (`panvk_lower_clip_cull_fs` / `panvk_clip_dist0`). With no FS stage in the pipeline, no discard is injected. | **Driver behavior** (non-conforming FS-lowering omission for VS-only pipelines) |
| **VS+FS late-depth `N1`, `N1c`, `D`, `P_N_late`, `P_CULL_late`, `F_CULL_late`** | Exact match to Vulkan clipping/culling reference (`0/0/0` in `all_neg`). | Presence of an FS allows PanVK's NIR pass to prepend `if (dist < 0) discard;` before user atomics and late depth/stencil tests. Matches explicit varying+discard (`E`) byte-for-byte. | **Driver behavior** (FS-lowering works for late-depth non-consuming FS) |
| **Forced early tests `Da` (PanVK G925) and `F_N_early` (Faux123)** | All-negative writes `4315` depth & `4315` stencil, `0` color, `[0,0]` atomics — byte-identical to `Ea` and `S_Ea`. | Hardware Early-ZS executes **before** PanVK's injected FS discard. Because clipping was lowered to FS discard rather than pre-rasterization clipping, Early-ZS still updates depth/stencil on clipped fragments. | **Driver behavior** (Vulkan spec violation on both PanVK G925 and Faux123) |
| **Consuming FS `N2`: Faux123 PASS vs PanVK G925 FAIL** | PanVK G925 wrote `4315` depth + RG32F `(-1, 0)`; Faux123 clipped cleanly. | PanVK G925 (`58f2c55854`) fails to emit discard when the FS explicitly reads `BuiltIn ClipDistance`; Faux123 (`609e653f61`) emits discard alongside the FS read. | **Driver behavior** (PanVK `58f2c55854` lowering bug) |

---

## 5. Workstream D — Independent Device Verification Results

Executed **22 independent Android processes** (11 driver×mode configurations × 2 repetitions) via isolated `dm/tools/diagnostics/ic_g18v_probe.cpp` + `ic_g18v_run.py` under `/data/local/tmp/malipeanut-icg18v/`, pulling raw artifacts to `.mali-dev/diagnostics/ic-g18v/device_run/`. All 22 processes exited `0`, and **all 11 pairs were 100% byte-identical across independent process launches (`repro=1`)**.

### Independent Exact-Rational 4D Oracle Expectations (5 New Discriminating Cases)
- `all_neg`: `w=(1,1,1)`, `d0=(-1,-1,-1)` → `CLIP=0`, `CULL=0`, `UNCLIP=4315`
- `mixed_w3`: `w=(1,3,2)`, `d0=(-3,2,1)` → `CLIP=1290` (`969` after `x%4` discard), `CULL=4315` (`3236` after `x%4` discard)
- `pos_ctrl`: `w=(1,1,1)`, `d0=(1,1,1)` → `4315` (`3236` after `x%4` discard)
- `zero_ctrl`: `w=(1,1,1)`, `d0=(0,0,0)` → `4315` (`3236` after `x%4` discard)
- `mirror_right_edge`: horizontally mirrored triangle with midpoint `(98.5, 66.5)` on a **RIGHT** edge → **`4314`** (`3232` after `x%4` discard)

### Observed Hardware Results (Per-Pixel Verified Against 4D Oracle)

| Driver & Mode | Rep | `all_neg` D / S / C, Atomics | `mixed_w3` D / S / C, Atomics | `mirror` D | Verdict vs Vulkan Spec |
|---|---:|---|---|---:|---|
| **ARM Stock `r49p1` — `S_E`** (varying + discard first) | 2/2 | `0 / 0 / 0`, `[0, 0]` | `969 / 969 / 969`, `[1290, 969]` | `3232` | **PASS** (5/5 cases, all 4 channels 100% exact) |
| **ARM Stock `r49p1` — `S_L`** (discard after 1st atomic) | 2/2 | `0 / 0 / 0`, **`[4315, 0]`** | `969 / 969 / 969`, **`[4315, 969]`** | `3232` | **FAIL** side-effect equivalence (before-atomic) |
| **ARM Stock `r49p1` — `S_Ea`** (`EarlyFragmentTests`) | 2/2 | **`4315 / 4315`** `/ 0`, `[0, 0]` | **`4315 / 4315`** `/ 969`, `[1290, 969]` | `4314` | **FAIL** depth/stencil equivalence (Early-ZS) |
| **ARM Stock `r49p1` — `S_F`** (Eden-style omission) | 2/2 | **`3236 / 3236 / 3236`**, `[4315, 3236]` | **`3236 / 3236 / 3236`**, `[4315, 3236]` | `3232` | **FAIL** clipping equivalence |
| **PanVK G925 — `P_N_vsonly`** (native CLIP, VS-only) | 2/2 | **`4315 / 4315`** `/ —` | **`4315 / 4315`** `/ —` | `4314` | **FAIL** coverage (no FS for PanVK lowering) |
| **PanVK G925 — `P_N_late`** (native CLIP, VS+FS late) | 2/2 | `0 / 0 / 0`, `[0, 0]` | `969 / 969 / 969`, `[1290, 969]` | `3232` | **PASS** (5/5 cases, all 4 channels 100% exact) |
| **PanVK G925 — `P_N_early`** (native CLIP, Early-ZS) | 2/2 | **`4315 / 4315`** `/ 0`, `[0, 0]` | **`4315 / 4315`** `/ 969`, `[1290, 969]` | `4314` | **FAIL** depth/stencil (proves FS-discard lowering) |
| **PanVK G925 — `P_CULL_late`** (native CULL, VS+FS late) | 2/2 | `0 / 0 / 0`, `[0, 0]` | `3236 / 3236 / 3236`, `[4315, 3236]` | `3232` | **PASS** CULL semantics (retains whole `mixed_w3`) |
| **PanVK G925 — `P_CULL_vsonly`** (native CULL, VS-only) | 2/2 | **`4315 / 4315`** `/ —` | `4315 / 4315` `/ —` | `4314` | **FAIL** CULL in VS-only (also uses FS lowering) |
| **Faux123 v1.1.9 — `F_N_early`** (native CLIP, Early-ZS) | 2/2 | **`4315 / 4315`** `/ 0`, `[0, 0]` | **`4315 / 4315`** `/ 969`, `[1290, 969]` | `4314` | **FAIL** depth/stencil (proves Faux123 also lowers to FS discard) |
| **Faux123 v1.1.9 — `F_CULL_late`** (native CULL, VS+FS late) | 2/2 | `0 / 0 / 0`, `[0, 0]` | `3236 / 3236 / 3236`, `[4315, 3236]` | `3232` | **PASS** CULL semantics (retains whole `mixed_w3`) |

All `pos_ctrl` and `zero_ctrl` cases passed 100% pixel-exact across all 11 configurations (exact `0.0` is retained under both CLIP and CULL). Note: runtime Vulkan validation layer status remains `UNKNOWN` (no validation layer binary on device).

---

## 6. Independent Audit of Eden Source & Separate Memory Evidence

### 6.1 Pinned Eden Nightly (`4ddefde5e1735304c7143d27d87f715709b88aa7`) ClipDistance Audit
Directly verified against all 23 hashed files in `.mali-dev/diagnostics/ic-g18e/eden/`:
- `vulkan_device.h:164–165, 1004–1005`, `vulkan_device.cpp:456–474, 1148–1171, 1249–1262`: Marks `shaderClipDistance`, `shaderCullDistance`, `maxClipDistances >= 8`, `maxViewports >= 16` mandatory, logs errors, and continues (`"Unsuitable driver - continuing anyways"`), passing raw `maxClipDistances` (`0`) into `profile.max_user_clip_distances` (`vk_pipeline_cache.cpp:468`).
- `emit_spirv_context_get_set.cpp:71–88, 416–433`: `OutputAttrPointer` checks `index >= ctx.profile.max_user_clip_distances` -> logs `"Ignoring clip distance store {} >= {} supported"` and returns `std::nullopt`; `EmitSetAttribute` returns without emitting `OpStore`.
- `spirv_emit_context.cpp:827–836, 863–879, 1631–1645`: At capacity `0`, indexed clip stores omit both switch cases (falling through to `OpReturn`), and `DefineOutputs` skips declaring `BuiltIn ClipDistance` entirely.
- `emit_spirv_special.cpp:127–135`, `emit_spirv_control_flow.cpp:13–24`: No compensating varying or fragment discard is synthesized. All 160 ignored store warnings in `eden_log.txt.old.txt` were specifically `0 >= 0`.
- **Scope Boundary**: Verified strictly for the inspected Vulkan/SPIR-V backend at `4ddefde5e1`. Guest `CULL` behavior and uninspected backends remain `INCONCLUSIVE`. Zero Eden GPL source was copied into MaliPeanutGPT.

### 6.2 Separate Demon Slayer Memory Investigation (Retained `INCONCLUSIVE`)
Directly parsed raw `eden_log.txt` (`54` lines, `9,160` B) and `eden_log.txt.old.txt` (`161,890` lines, `30,723,950` B):
- **Verified Facts**:
  - `161,235` `Unmapped Device ReadBlock` records across `161,235` distinct 4 KiB page addresses from `101.601356 s` (`0x1abb000`, line `656`) to `105.169992 s` (`0x82da0000`, line `161890`), peaking at `109,342` records in second `104`. `device_memory_manager.inc:482–489` confirms unmapped portions are zero-filled (`std::memset(dest_pointer, 0, copy_amount)`).
  - Line `333` (`30.718454 s`) reports Linux `vm.max_map_count`-derived permissible resident map count `65530`.
  - Line `474` (`53.334935 s`) triggers `<Critical> core/memory.cpp:551: assert current_block != 65535` (Eden's internal 16-bit `PageTable` block counter). Logging continues for ~52 seconds afterward (160 ignored clip stores at `70.44s–92.35s`, 5 `Geometry streams is not implemented` errors at `37.96s–91.60s`, and the unmapped-read burst at `101.60s–105.17s`).
  - Zero `VK_ERROR_OUT_OF_*_MEMORY`, zero `VK_ERROR_DEVICE_LOST`, zero `SIGSEGV`/`SIGABRT`, and no clean shutdown record exist in either log.
- **Unproven Claims Explicitly Rejected**: We do **NOT** claim that `assert current_block != 65535` caused the `t=101.6s` unmapped-read burst, that Eden suffered Vulkan OOM or device loss, that Eden and MaliPeanutGPT share a crash mechanism, or that Eden's final process state is known. Status remains **`INCONCLUSIVE`** and strictly separate from the Mali stock `vkCreateGraphicsPipelines` SIGSEGV.

---

## 7. Gate Verdict & Next Step

- **IC-G18V Audit Status**: **PASS — INDEPENDENT VERIFICATION COMPLETE** (core Codex conclusions verified; PanVK/Faux123 FS-lowering root cause proven; 3 Eden log omissions and 2 CPU oracle edge-case limitations corrected; ARM Stock `r49p1` side-effects and hardware `CLIP` vs `CULL` verified).
- **IC-G19 Production Implementation**: **LOCKED**.
- **Authorized Next Proposal**: Review [IC_G18F_GUEST_CAPTURE_PROPOSAL.md](IC_G18F_GUEST_CAPTURE_PROPOSAL.md) to capture effective guest `0x544` (`SET_USER_CLIP_ENABLE`), `0x650` (`SET_USER_CLIP_OP`), and exact shader/draw provenance for `206f0c6f284f21e1`.
