# IC-G6 Blue Spider Lily Analysis — `206f0c6f284f21e1_v0_6692.spv` & `DM_VK_PCACHE_NULL=1`

- **Milestone**: Operation Infinity Castle — IC-G6 (Blue Spider Lily Analysis)
- **Diagnostic APK**: `0.15-icg5-diagnostic` (`dev.nxnative.peanutmali.m9b4.test`, `153/153` profiles)
- **Stock Log**: `.mali-dev/diagnostics/ic-g6/stock-r49p1/0100AD80208A8000-20261205-172030.log`
- **Archived Specimen**: `.mali-dev/diagnostics/ic-g6/stock-r49p1/206f0c6f284f21e1_v0_6692.spv` (`6692` bytes, SHA-256 `220901541DE62A6F0654088EAB99B76A969260AF5D2967F4B744083A9F8D83BF`)
- **Disassembly**: `.mali-dev/diagnostics/ic-g6/stock-r49p1/206f0c6f284f21e1_v0_6692.spvasm`

---

## 1. Confirmed IC-G5 Results (`172030.log`)

- **Cache Bypass Confirmed (`L779`)**: `gfx_info` reported `pc=0x0` (`VK_NULL_HANDLE`) for `vkCreateGraphicsPipelines` (`seq=196801`, `tid=30402`, `sh=0x206f0c6f284f21e1`, `ns=1`, `stages=0x1@0x755630e060`).
- **Crash Persisted (`L771`)**: `CRASH sig=11 addr=0x18 pc=0x73742160f0 (libGLES_mali.so+0x1f810f0) lr=0x73742160cc (libGLES_mali.so+0x1f810cc)`.
- **Conclusion**: `VkPipelineCache` (`g_pc`) is **eliminated** as the root cause.
- **SPIR-V Capture Confirmed (`L770`)**: `dumped spv .../206f0c6f284f21e1_v0_6692.spv (6692 bytes, mod=0x755630e060)` matches the exact module handle `0x755630e060` in `INFLIGHT seq=196801`.

---

## 2. SPIR-V Validation & Disassembly Findings

- **Validation**: `spirv-val.exe --target-env vulkan1.3` **PASSED (`exit=0`)**.
- **Disassembly Inspection (`206f0c6f284f21e1_v0_6692.spvasm`)**:
  - **Capabilities**: `Shader`, `ImageBuffer`, `ImageGatherExtended`, `ImageQuery`, `SampledBuffer`, `DrawParameters`.
  - **Entry Point**: `OpEntryPoint Vertex %34 "main" %24 %31 %dm_pad0 .. %dm_pad16`.
  - **Critical Finding — Excessive Padded Outputs (`dm_pad0`..`dm_pad16`)**:
    - `init_outputs()` (`dm/gfx/tools/vk_android_spv_native/spvn.c:918-947`) injected **17 `vec4` output variables** (`%dm_pad0`..`%dm_pad16`, `Location 0`..`16` = **68 components**) alongside `gl_PerVertex` (`Position` 4 + `PointSize` 1 + `ClipDistance[8]` 8 + `CullDistance[1]` 1 = **14 components**), totaling **82 vertex output components**.
    - The shader originally had **0** user outputs, and this pipeline has **no fragment shader (`ns=1`)**.
    - On ARM Mali GPUs where `maxVertexOutputComponents` is `64` (16 `vec4`s), `Location 16` (`68`–`82` components) exceeds the device limit and can trigger an unchecked NULL-pointer dereference (`addr=0x18`) in `libGLES_mali.so+0x1f810f0`.

---

## 3. Stock vs Faux123 Differential Diagnosis

- *Pending user's Faux123 run on `0.15-icg5-diagnostic` with identical ENV.*

---

## 4. Ranked Remaining Root Causes

1. **H1 (P0) — `dm_pad0..dm_pad16` (`Location 0..16`, 68–82 components) Exceeding Mali `maxVertexOutputComponents` / `ns=1` Output Handling**: `init_outputs()` padded 17 `vec4` outputs into `206f0c6f284f21e1`, exceeding 64 output components even when `sh[1] == NULL`.
2. **H2 (P1) — `gl_PerVertex` (`ClipDistance[8]` / `CullDistance[1]`) or `DrawParameters` in `ns=1` Pipeline on `r49p1`**: Secondary Mali compiler defect candidate.

---

## 5. ONE Targeted Next Step

- **Run the Faux123 differential test** on `0.15-icg5-diagnostic` (identical ENV) to verify whether Faux123 passes `206f0c6f284f21e1` and compare `maxVertexOutputComponents` / capabilities.
- If `maxVertexOutputComponents` (64) or `dm_pad*` is confirmed, the targeted fix will strip `dm_pad*` outputs at runtime when `sh[1] == NULL` (`ns == 1`) or cap them within `V.props.limits.maxVertexOutputComponents`.
