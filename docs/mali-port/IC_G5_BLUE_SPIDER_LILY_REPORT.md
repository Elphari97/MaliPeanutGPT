# IC-G5 Blue Spider Lily Report — `DM_VK_PCACHE_NULL=1` & `206f0c6f284f21e1` SPIR-V Capture

- **Milestone**: Operation Infinity Castle — IC-G5 (Blue Spider Lily)
- **Diagnostic APK**: `0.15-icg5-diagnostic` (`dev.nxnative.peanutmali.m9b4.test`, `153/153` profiles)
- **Target Shader**: `206f0c6f284f21e1` (`6692` bytes, `ns=1`)

---

## 1. Implemented Diagnostic Instrumentation

1. **True Pipeline Cache Bypass (`DM_VK_PCACHE_NULL=1`, default OFF)**:
   - In `full_pipeline()` (`vka_pso.c`), when `DM_VK_PCACHE_NULL=1` and `pre0->key == 0x206f0c6f284f21e1 && P->ns == 1`, passes `VK_NULL_HANDLE` instead of `g_pc` to `vkCreateGraphicsPipelines()`.
   - All other pipelines continue using `g_pc`.
   - `vka_crumb_set_gfx()` records the actual `pc_use` handle (`pc=0x0` when bypassed).
2. **Exact Runtime SPIR-V Capture (`DM_VK_BREADCRUMB=1`)**:
   - In `spv_module()` (`vka_shader.c`), when `g_vka_crumb_on && key == 0x206f0c6f284f21e1`, writes the post-transformation SPIR-V bytes once per variant to `$DM_TEMP/206f0c6f284f21e1_v<variant>_<bytes>.spv` outside the signal handler and logs `[vk-crumb] dumped spv ...`.

---

## 2. IC-G5 Test Protocol

Keep the IC-G2 + `DM_VK_PCACHE=0` configuration and add **only**:

```text
DM_VK_PCACHE_NULL=1
```

Full IC-G5 ENV list:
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
```

After the run, pull `$DM_TEMP/206f0c6f284f21e1_v*.spv` and validate/disassemble with NDK `spirv-val.exe` and `spirv-dis.exe`.
