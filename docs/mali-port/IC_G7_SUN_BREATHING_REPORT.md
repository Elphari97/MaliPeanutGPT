# IC-G7 Sun Breathing Report — Faux123 Differential & `DM_VK_VS_NOPAD=1`

- **Milestone**: Operation Infinity Castle — IC-G7 (Sun Breathing)
- **Diagnostic APK**: `0.16-icg7-diagnostic` (`dev.nxnative.peanutmali.m9b4.test`, `153/153` profiles)
- **Faux123 Log**: `.mali-dev/diagnostics/ic-g6/faux123/0100AD80208A8000-20261205-172400.log`
- **Faux123 Specimen**: `.mali-dev/diagnostics/ic-g6/faux123/206f0c6f284f21e1_v0_6692.spv` (`6692` B, SHA-256 `220901541DE62A6F0654088EAB99B76A969260AF5D2967F4B744083A9F8D83BF`)

---

## 1. Stock vs Faux123 Differential Diagnosis

- **Identical Input**: Faux123 (`PanVK`, Vulkan 1.4.363, GPL enabled) compiled the **exact same 6692-byte SPIR-V** (`SHA-256 220901541DE62A6F0654088EAB99B76A969260AF5D2967F4B744083A9F8D83BF`) for `206f0c6f284f21e1` (`FS absent`), linked it in `0.8 ms`, and ran cleanly through frame 677.
- **Root Cause Isolation**: `init_outputs()` (`dm/gfx/tools/vk_android_spv_native/spvn.c:918-947`) injected **17 synthetic `dm_pad0..dm_pad16` (`vec4(0,0,0,1)`)** outputs (`Location 0..16`) for fragment-paired shaders. In a vertex-only (`sh[1] == NULL`) pipeline, those 17 outputs are completely unused and safe to strip.

---

## 2. Targeted Experiment: `DM_VK_VS_NOPAD=1`

- Implemented `vka_shader_nopad_module()` (`vka_shader.c`, `vka.h`, `vka_pso.c`, `vka_ctl.c`, `docs/env_switches.tsv`):
  - **Opt-in (`DM_VK_VS_NOPAD=1`, default OFF)**.
  - Restricted to `V.driver_id == VK_DRIVER_ID_ARM_PROPRIETARY`, vertex-only (`!sh[1] && !mesh`), and `sh[0]->key == 0x206f0c6f284f21e1`.
  - Strips only `dm_pad*` `OpName`, `OpDecorate`, `OpVariable`, `OpStore`, and `OpEntryPoint` interface entries, using a separate cached `VkShaderModule` so fragment-linked pipelines still use `s->mods[0]`.

---

## 3. Next Validation Gate

Switch back to **Stock Driver**, keep the IC-G5 ENV, and add **only**:

```text
DM_VK_VS_NOPAD=1
```
