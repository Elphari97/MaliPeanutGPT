# IC-G19 — Minimal General `ClipDistance` Lowering Architecture Proposal

- **Date**: `2026-12-07`
- **Status**: **PROPOSAL ONLY — IC-G19 REMAINS LOCKED** pending explicit Project Owner & Technical Lead approval.
- **Scope**: General, capability-gated, upstream-compatible SPIR-V `BuiltIn ClipDistance` → ordinary varying + fragment prologue-discard lowering for Vulkan drivers lacking `shaderClipDistance` (e.g., ARM Mali stock `r49p1`). Zero title-specific hacks, zero shader-hash exceptions, zero UBO-dependent pipeline switching, zero impact on Adreno/Turnip or games not using `ClipDistance` (including FC27).

---

## 1. Audited Integration Points

| File | Current Mechanism | Proposed Minimal IC-G19 Change |
|---|---|---|
| `dm/gfx/vk_android/vka.h` & `vka_dev.c` | `vka_dev.c:306` already queries `f2.features.shaderClipDistance` and `V.props.limits.maxClipDistances` (`L353`), but does not store a `V.clip_dist` flag. | Store `uint8_t clip_dist;` (`f2.features.shaderClipDistance && V.props.limits.maxClipDistances > 0`) in `V`. Add reversible env switch `DM_VK_MALI_CLIP_EMU` (default `1` when `!V.clip_dist`, `0` otherwise; `=0` disables lowering). |
| `dm/gfx/vk_android/vka_spvpatch.h` & `.c` | Plain-C binary SPIR-V rewriters (`vka_spv_vin_retype`, `vka_spv_gs_link`, `vka_spv_pool_fb`, etc.). | Add 3 pure-C, Vulkan-free helpers (unit-testable on host in `dm/gfx/tests`!):<br>1. `vka_spv_clip_inspect(w, nw, &info)` — detects `BuiltIn ClipDistance`/`CullDistance` stores, active plane bitmask, static vs dynamic indexing, and occupied `Location` bitmask.<br>2. `vka_spv_clip_lower_vs(w, nw, loc, &plane_mask, &out_nw, err, errn)` — strips `ClipDistance`/`CullDistance` from `gl_PerVertex` and capabilities, allocates `Output Location loc Component k`, rewrites static `OpAccessChain`+`OpStore` to `ClipDistance[k]`.<br>3. `vka_spv_clip_synth_fs(loc, plane_mask, &out_nw)` & `vka_spv_clip_inject_fs(w, nw, loc, plane_mask, &out_nw, err, errn)` — generates minimal discard-only FS (when `sh[1] == NULL`) or injects prologue discard at `main()` entry after function-scope `OpVariable`s (when `sh[1] != NULL`), rejecting `EarlyFragmentTests` and `BuiltIn ClipDistance` reads. |
| `dm/gfx/vk_android/vka_shader.c` | Caches derived `VkShaderModule`s per `vka_shader` (`vin`, `fout`, `tex`, `gslink`, `pfb` twins). `vka_shader_noclip_module` (`L703`) is a diagnostic stub behind `DM_VK_VS_NOCLIP=0`. | Add thread-safe per-`(vka_shader*, loc, plane_mask)` cache for lowered VS modules and prologue-injected FS modules, plus a global small cache for synthesized discard-only FS modules keyed by `(loc, plane_mask)` (at most a few dozen unique `(loc, mask)` pairs across an entire run!). Remove/keep dormant diagnostic `DM_VK_VS_NOCLIP`. |
| `dm/gfx/vk_android/vka_pso.c` (`pstate_fill()`) | `pstate_fill()` (`L458–512`) resolves all active stages `sh[0..4]`, calls `vka_shader_gs_link_module` (`L487`) for cross-stage linkage, and `vka_shader_pfb_pick` (`L505`) for late-Z twin selection. | Right after stage modules are resolved in `pstate_fill()`, when `!V.clip_dist && clip_emu_on() && !mesh && sh[0]` has live `ClipDistance` stores:<br>- Verify admission guards (below).<br>- Compute `uint32_t occ = vs_out_locs | fs_in_locs;` and choose first free `loc < min(maxVertexOutputComponents, maxFragmentInputComponents) / 4`.<br>- Replace VS `P->ss[vs_i].module` with lowered VS module.<br>- If `sh[1] == NULL` (`ns=1`): append synthesized discard-only FS stage to `P->ss[P->ns++]`.<br>- If `sh[1] != NULL` (`ns=2`): select late-Z twin via `vka_shader_pfb_pick(..., force_late=1)` (preventing `csm_pfb` from adding `EarlyFragmentTests`), then replace FS `P->ss[fs_i].module` with prologue-discard FS module. |

---

## 2. Cache Identity, Prewarm, Async Compilation, and GPL Compatibility

- **`vka_gkey` & Prewarm (`vka_gkey.h`, `vka_pwlist.h`) — ZERO LAYOUT CHANGE**:
  - Lowering is a pure deterministic function of `(V.clip_dist, sh[0], sh[1], k->samples, ...)`.
  - `vka_gkey` (`sizeof`, offsets, `vka_pw_layout` fingerprint) remains **100% unchanged** — preserving all shipped `vk_prewarm.bin` seeds, all `153` game profiles, and `t_android_pwlist` unit tests.
  - Because `pstate_fill()` is the single choke point called by **synchronous draws (`L2370`), async PSO workers, background optimizer (`L1105`), and prewarm (`L2082`)**, all four paths automatically lower `ClipDistance` consistently before `vkCreateGraphicsPipelines`!
- **`VkPipelineCache` & `vka_shader_drop_modules()`**:
  - `VkPipelineCache` keys internally on the actual `VkShaderModule` SPIR-V bytecode passed to `vkCreateGraphicsPipelines`, so lowered pipelines cache and reload cleanly with zero collision.
  - Update `vka_shader_drop_modules()` (`vka_shader.c:316`) to check the new `s->clip` derived-module pointer just like `s->vin`/`s->fout`/`s->gslink` so modules are safely managed.
- **`csm_pfb` (`vka_shader.c:245–302`) Interaction**:
  - `csm_pfb` hooks `vkCreateShaderModule` and may attach `EarlyFragmentTests` to pool-reading FS modules while creating a `late` twin (`g_tw[i].late`).
  - Passing `force_late = 1` to `vka_shader_pfb_pick()` (or skipping `VKA_PFB_EARLY` on clip-lowered FS) guarantees `EarlyFragmentTests` is **never** paired with prologue discard.
- **Stage Composition with Existing Rewrites (`vin_u/vin_s`, `tex_u/tex_s`, `fout`, `narrow`, `single_lane`)**:
  - Apply VS clip-lowering **on top of** the already-prepared VS SPIR-V words (after `prep_words` + `vin` + `tex` retyping), and FS prologue-discard **on top of** the already-prepared FS SPIR-V words (after `prep_words` + `fout`/`narrow` + `tex` retyping). Neither rewrite conflicts with `gl_PerVertex` or `main()` entry prologue.

---

## 3. Fail-Closed Admission Guards (Mandatory)

Never silently strip clipping or proceed with an unsupported shader into `vkCreateGraphicsPipelines` on `!V.clip_dist`:

1. **No `CullDistance` writes**: Reject if `OpCapability CullDistance` or any `OpStore` to `BuiltIn CullDistance` is present.
2. **Static in-bounds plane indices only**: Reject dynamic `OpAccessChain` indexing into `ClipDistance` or plane index `>= 4` (extendable to 2 `vec4` slots for `0..7` if ever needed).
3. **No intermediate GS / TES stages**: Reject if `sh[2]` (GS), `sh[3]` (TCS), or `sh[4]` (TES) is bound alongside a clip-writing VS (Demon Slayer has `0` TCS/TES and `0/4` clip-touching GS).
4. **Single-sample only (`k->samples <= 1`)**: Reject MSAA (`samples > 1`) until `Sample`-qualified varying interpolation is validated.
5. **No `EarlyFragmentTests` on FS**: Reject if the final FS SPIR-V (after `pfb` late-twin selection) still declares `OpExecutionMode EarlyFragmentTests`.
6. **No FS `BuiltIn ClipDistance` reads**: Reject if FS reads `BuiltIn ClipDistance` (Demon Slayer has `0 / 101,593`).
7. **Collision-free varying slot within hardware limits**: Require `free_loc < min(V.props.limits.maxVertexOutputComponents, V.props.limits.maxFragmentInputComponents) / 4`.
8. **Explicit refusal behavior**: If any guard trips on `!V.clip_dist`, log a rate-limited `[RED] clip-emu: refused shader=<key> reason=<why>` and return `0` from `pstate_fill()` (refusing pipeline creation cleanly rather than crashing `libGLES_mali.so` or silently misrendering).

---

## 4. Mali TBDR Performance & Upstream Compatibility

- **Mali TBDR cost**:
  - For `ns=2` pipelines (Masked PrePass & 7-RT BasePass): **zero extra shader stage**, `+1` scalar varying (`Location 17.x`) and `+3` fragment ALU instructions before existing logic. Masked PrePass already uses `OpKill` (late-ZS). BasePass (`depthWrite=OFF`, `EQUAL`) may shift from early-ZS to late-ZS on Mali TBDR; measurable in IC-G19 gameplay validation.
  - For `ns=1` Opaque Depth PrePass: adds a tiny 5-instruction synthesized discard-only FS (`316` B), shifting those draws from fixed early-FPK ZS to late-ZS — functionally exact and low ALU cost.
- **FC27 / Adreno / Turnip Zero-Regression Guarantee**:
  - On Adreno/Turnip (`V.clip_dist == 1`): **0 lines of lowering execute** (single branch `if (!V.clip_dist)`).
  - On Mali games that do not write `ClipDistance` (FC27, BOTW, Stray): `vka_spv_clip_inspect` caches a 1-bit `has_clip = 0` flag per `vka_shader` on first lookup (`O(1)` fast path; **0 runtime overhead** after first touch).
- **Upstream Peanut Native Suitability**: Matches the exact architecture of `vka_spvpatch.c` + `pstate_fill()`, completely game-agnostic, plain C11, and independently unit-testable with `spirv-val` in `dm/gfx/tests`.
