# IC-G2 Pipeline Identity Report — Demon Slayer (`0100AD80208A8000`)

- **Milestone**: Operation Infinity Castle — IC-G2 (Muzan's Identity)
- **Diagnostic APK**: `0.14-icg2-diagnostic` (`dev.nxnative.peanutmali.m9b4.test`, `153/153` profiles)
- **Target Title**: Demon Slayer -Kimetsu no Yaiba- The Hinokami Chronicles 2 (`0100AD80208A8000`, UE 5.3.2, `1.80` / `v917504`)

---

## 1. Graphics Pipeline Metadata Extension (`vka_crumb.h`, `vka_crumb.c`, `vka_pso.c`)

Extended `DM_VK_BREADCRUMB=1` to capture and dump `crumb_gfx_info` before `vkCreateGraphicsPipelines` in `full_pipeline()` (`vka_pso.c:665`):
- **Shader & Stage Identity**: `sh0`/`sh1` hashes, `ns` (`stageCount`), per-stage `VkShaderStageFlagBits@VkShaderModule`, `has_rsg` (`pNext != NULL`), `has_spec` (`pSpecializationInfo != NULL`).
- **Pipeline & Render Pass State**: `ncolor`, `cfmt[0..7]`, `dfmt`, `sfmt`, `samples`, `topo`, `vin_static`, `fs_variant`, `dyn_count`, `blend_count`, `renderPass`, `subpass`, `g_pc`, `ci.flags`, `pNext` `sType`.
- **Async-Signal-Safe**: Preallocated per-thread `crumb_gfx_info` slot with `seq0`/`seq1` torn-write guard; dumped via `write(2, ...)` in `vka_crumb_dump()` without `malloc`, `fprintf`, or locks.

---

## 2. Controlled Reproduction Configuration (IC-G2 Gate)

Keep the exact IC-F runtime configuration:

```text
DM_VK_MALI_STAGING=1
DM_VK_MALI_TEX_OUTPUT=1
DM_VK_CS_LANE=0
DM_VK_PSO_ASYNC=0
DM_VK_PREWARM=0
DM_VK_ENC=0
DM_VK_WORKER=0
DM_VK_BREADCRUMB=1
```

- **Expected Output**: `INFLIGHT ... ENTER vkCreateGraphicsPipelines` followed immediately by `[dm] [vk-crumb]   gfx_info: ns=1 stages=...` naming the exact shader hash, `VkShaderStageFlagBits`, `VkShaderModule`, `renderPass`, formats, and `pNext` state.
