# IC-G8 Thirteenth Form Report — IC-G7 Failure & `DM_VK_PSO_NO_FEEDBACK=1`

- **Milestone**: Operation Infinity Castle — IC-G8 (Thirteenth Form)
- **Diagnostic APK**: `0.17-icg8-diagnostic` (`dev.nxnative.peanutmali.m9b4.test`, `153/153` profiles)
- **IC-G7 Log**: `.mali-dev/diagnostics/ic-g6/stock-r49p1/0100AD80208A8000-20261205-172856.log`

---

## 1. IC-G7 Result (`172856.log`, L762–778) — FAILED TO RESOLVE CRASH

- `vka_shader_nopad_module()` stripped 17 `dm_pad` outputs (`6692 -> 5576` bytes, `mod=0x75562a0980`).
- `vkCreateGraphicsPipelines` (`seq=189795`, `tid=8443`, `pc=0x0`, `stages=0x1@0x75562a0980`, `pNext=1000192000`) still crashed with the identical `libGLES_mali.so+0x1f810f0` (`addr=0x18`) `SIGSEGV`.

---

## 2. Diagnostic Change: `DM_VK_PSO_NO_FEEDBACK=1`

- Implemented in `full_pipeline()` (`vka_pso.c`), registered in `vka_ctl.c` and `docs/env_switches.tsv` (default OFF).
- Restricted to `V.driver_id == VK_DRIVER_ID_ARM_PROPRIETARY`, `pre0->key == 0x206f0c6f284f21e1`, `P->ns == 1`.
- Uses a local copy `VkGraphicsPipelineCreateInfo ci = P->ci;` and omits `VkPipelineCreationFeedbackCreateInfo` (`1000192000`) from `ci.pNext` while preserving any other `pNext` entries.

---

## 3. IC-G8 Test Protocol

Use the IC-G5 environment, set `DM_VK_VS_NOPAD=0`, and add `DM_VK_PSO_NO_FEEDBACK=1`:
```text
DM_VK_MALI_STAGING=1
DM_VK_MALI_TEX_OUTPUT=1
DM_VK_CS_LANE=0
DM_VK_PSO_ASYNC=0
DM_VK_PREWARM=0
DM_VK_ENC=0
DM_VK_WORKER=0
DM_VK_BREADCRUMB=1
DM_VK_PCACHE=0
DM_VK_PCACHE_NULL=1
DM_VK_VS_NOPAD=0
DM_VK_PSO_NO_FEEDBACK=1
```
