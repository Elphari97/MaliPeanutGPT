# IC-G1 Graphics Pipeline Investigation Report — Demon Slayer (`0100AD80208A8000`)

- **Milestone**: Operation Infinity Castle — IC-G1 (Finding Muzan)
- **Diagnostic APK**: `0.13-icf-diagnostic` (`dev.nxnative.peanutmali.m9b4.test`, `153/153` profiles)
- **Evidence Log**: `0100AD80208A8000-20261205-170141.log` (L765–770, user-confirmed)
- **Crash Signature**: `CRASH sig=11 addr=0x18 pc=0x73742160f0 (libGLES_mali.so+0x1f810f0) lr=0x73742160cc (libGLES_mali.so+0x1f810cc)` on host tid `15783` (guest `RHIThread` `0x1019`)

---

## 1. Confirmed Evidence

IC-F breadcrumbs (`DM_VK_BREADCRUMB=1`) captured the exact in-flight Vulkan API at the moment of the `SIGSEGV`:

```text
INFLIGHT seq=193061 tid=15783 ENTER vkCreateGraphicsPipelines h0=0x7486490530 p=1,1
seq=193060 tid=15783 EXIT vkCreateShaderModule res=0 h0=0x75561c8f80 p=6692,0
seq=193059 tid=193059 tid=15783 ENTER vkCreateShaderModule p=6692,0
```

Decoding `vka_crumb.c` (`w_cgp` and `w_csm`):
- `seq=193059..193060`: `vkCreateShaderModule` succeeded (`res=0`) creating module `0x75561c8f80` from `6692` bytes of SPIR-V.
- `seq=193061`: `vkCreateGraphicsPipelines` entered with `h0=0x7486490530` (`ci[0].layout`), `p0=1` (`createInfoCount=1`), `p1=1` (**`stageCount = 1`**), and never returned.
- The preceding compute pipeline `be25b30a86739558` completed before the crash; compute pipeline creation is no longer the primary suspect.

---

## 2. Exact Graphics Pipeline Call Chain

1. `vka_gfx_pipeline()` -> `gfx_build()` (`vka_pso.c:2324`)
2. `pstate_fill(P, sh, lay, k)` (`vka_pso.c:458`):
   - Builds **1 shader stage** (`P->ns == 1`, `stageCount == 1`), calling `vka_shader_module()` / `vka_shader_vin_module()` / `vka_shader_tex_module()` -> `vkCreateShaderModule` (`6692` bytes, `0x75561c8f80`).
   - Sets `P->ci.pNext = vka_classic_rp() ? P->ri.pNext : &P->ri` (`NULL` on Mali where `classic_rp=1`) and `P->ci.renderPass = vka_rp_compat(P->cf, k->ncolor, k->dfmt, k->sfmt, k->samples)`.
3. `full_pipeline(P, sh, how)` (`vka_pso.c:657`):
   - Chains `VkPipelineCreationFeedbackCreateInfo fbi` onto `P->ci.pNext`.
   - Calls `vk.vkCreateGraphicsPipelines(V.dev, g_pc, 1, &P->ci, NULL, &p)` (`vka_pso.c:666`), entering `w_cgp()` in `vka_crumb.c`.
   - *(Note: `full_pipeline()` did not call `vka_crumb_tag()`, so `sh0`/`sh1` were `0` in `INFLIGHT seq=193061`.)*

---

## 3. Source-Level Findings (`stageCount = 1`)

- On Mali-G925 (`V.gpl == 0`), `full_pipeline()` is the active `vkCreateGraphicsPipelines` path.
- `stageCount = 1` (`P->ns == 1`) means the pipeline has **no fragment shader** (`sh[1] == NULL`) — i.e., a **vertex-only** (depth-only / shadow / rasterizer-discard / XFB) or **mesh-only** pipeline.
- Potential `VkGraphicsPipelineCreateInfo` edge cases in `pstate_fill()` / `full_pipeline()` for `stageCount = 1`:
  1. `P->ss[0].pNext = &P->rsg[0]` (`VkPipelineShaderStageRequiredSubgroupSizeCreateInfo`) or `P->ss[0].pSpecializationInfo = &P->spec` (`DMSH_VK_SPEC_GL_DEPTH`) on the single stage.
  2. `P->ci.renderPass` from `vka_rp_compat()` when `ncolor == 0 && dfmt == 0 && sfmt == 0` (0-attachment render pass) or `ncolor > 0` without a fragment shader (`P->bs.attachmentCount = k->ncolor`).
  3. `P->vi` / `P->dy` (`VK_DYNAMIC_STATE_VERTEX_INPUT_EXT` when `!k->vin_static`).
  4. Mali `r49p1` driver compiler NULL-pointer dereference (`addr=0x18`) on the 6692-byte SPIR-V module or single-stage pipeline state.

---

## 4. Ranked Hypotheses

1. **H1 (P0) — Mali `r49p1` Driver Defect or Invalid State in 1-Stage (`stageCount=1`) Graphics Pipeline**: Either a specific `VkGraphicsPipelineCreateInfo` combination (e.g., 0-attachment `renderPass`, `pColorBlendState` / `pMultisampleState` with `sh[1]==NULL`, or `VkPipelineShaderStageRequiredSubgroupSizeCreateInfo`) or a driver compiler bug on the 6692-byte vertex/mesh SPIR-V causes `libGLES_mali.so+0x1f810f0` to dereference `NULL+0x18`.
2. **H2 (P1) — `VkPipelineCache` (`g_pc`) Corruption or Lookup Failure**: `g_pc` lookup/insert during `vkCreateGraphicsPipelines` hits a NULL entry.
3. **H3 (P2) — Stale `VkRenderPass` or `VkPipelineLayout` Handle**: Less likely since `rp_obtain` and `lay->layout` are process-lifetime cached.

---

## 5. ONE Targeted Next Diagnostic Proposal (Before Any Fix)

Extend `vka_crumb` (still opt-in via `DM_VK_BREADCRUMB=1`) in `vka_pso.c` (`full_pipeline()`):
1. Call `vka_crumb_tag(pre0 ? pre0->key : 0, sh[1] ? sh[1]->key : 0, k->vin_u, k->vin_s, 0)` around `vkCreateGraphicsPipelines`.
2. Record a compact, async-signal-safe `vka_crumb_gfx_info` struct on `INFLIGHT` `vkCreateGraphicsPipelines` containing: `stage0_flags`, `ncolor`, `dfmt`, `sfmt`, `samples`, `topo`, `renderPass`, `g_pc`, `ci.flags`, `has_rsg`, `has_spec`, `vin_static`.
3. Dump those fields in `vka_crumb_dump()` so we immediately get the **exact shader hash** of the 6692-byte module (allowing us to extract & `spirv-val` its SPIR-V from `dmsh_vk.lib`) and the exact `VkGraphicsPipelineCreateInfo` state.

*Awaiting user approval before building or installing a new diagnostic APK.*
