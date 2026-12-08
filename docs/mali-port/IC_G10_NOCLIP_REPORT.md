# IC-G10 NOCLIP Report — `DM_VK_VS_NOCLIP=1` (`206f0c6f284f21e1`)

- **Milestone**: Operation Infinity Castle — IC-G10 (Blue Spider Lily — NOCLIP)
- **Diagnostic APK**: `0.18-icg10-diagnostic` (`dev.nxnative.peanutmali.m9b4.test`, `153/153` profiles)
- **Target Shader**: `206f0c6f284f21e1` (`ns=1`, `VK_DRIVER_ID_ARM_PROPRIETARY`)

---

## 1. SPIR-V Transformation (`vka_shader_noclip_module`)

- **Source Changes**: `vka.h`, `vka_shader.c`, `vka_pso.c`, `vka_ctl.c`, `docs/env_switches.tsv`.
- **Opt-In Gate**: `DM_VK_VS_NOCLIP=1` (default OFF), restricted to `VK_DRIVER_ID_ARM_PROPRIETARY`, `sh[0]->key == 0x206f0c6f284f21e1`, `!sh[1] && !mesh`.
- **Transformation**: Dynamically locates `gl_PerVertex` via `OpMemberDecorate BuiltIn ClipDistance/CullDistance`, removes `ClipDistance` and `CullDistance` members/decorations/names, shrinks `OpTypeStruct` to `{Position, PointSize}`, and removes the associated `OpAccessChain` and `OpStore` instructions. Uses a separate cached `VkShaderModule`.

---

## 2. Offline SPIR-V Validation (Pre-Build Gate)

- **Original**: `6692` bytes, SHA-256 `220901541DE62A6F0654088EAB99B76A969260AF5D2967F4B744083A9F8D83BF` (`spirv-val --target-env vulkan1.3` **PASS**).
- **Transformed**: `6264` bytes (`rem_ac=9`, `rem_stores=9`), SHA-256 `9B8AE5836057D6A5169D49277A2B95FC1338FB2312FD3F399007A190065D69FD` (`spirv-val --target-env vulkan1.3` **PASS**, archived in `.mali-dev/diagnostics/ic-g10/`).

---

## 3. IC-G10 Test Protocol

Run on **Stock Driver** with:
```text
DM_VK_MALI_STAGING=1
DM_VK_MALI_TEX_OUTPUT=1
DM_VK_BREADCRUMB=1
DM_VK_VS_NOCLIP=1
```
*(Ensure `DM_VK_VS_NOPAD=0` or unset.)*

---

## 4. Runtime Result (`0100AD80208A8000-20261205-175648.log`) — **PARTIAL PROGRESS (BREAKTHROUGH)**

- **Target Pipeline Fixed (`L830–831`)**: `206f0c6f284f21e1` (`6692 -> 6264` B, `removed_members=2`, `removed_stores=9`: 8 `ClipDistance` + 1 `CullDistance` zero-stores) **successfully created its graphics pipeline in `6.2 ms`**.
- **New Crashing Pipeline (`L839–840`)**: The crash moved to a **different** 2-stage pipeline:
  - `VS: 7ae2d605ff360404` (`11956` B), `FS: d64c6e2e7d9f058c` (`8108` B), `ns=2`, `ncol=0`, `dfmt=129`, `sfmt=129`, `dyn=21`.
- **Next Targeted Experiment (Awaiting Approval)**: Generalize `DM_VK_VS_NOCLIP=1` to any vertex shader on `VK_DRIVER_ID_ARM_PROPRIETARY` whose `gl_PerVertex` has `ClipDistance`/`CullDistance` without `OpCapability ClipDistance`/`CullDistance` and only constant `0.0` stores (cached per `vka_shader`), so `7ae2d605ff360404` and all similar shaders are covered safely.
