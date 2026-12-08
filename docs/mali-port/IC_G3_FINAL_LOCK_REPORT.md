# IC-G3 Final Lock Report — Shader `206f0c6f284f21e1` & Pipeline State Audit

- **Milestone**: Operation Infinity Castle — IC-G3 (The Final Lock)
- **Diagnostic APK**: `0.14-icg2-diagnostic` (`dev.nxnative.peanutmali.m9b4.test`, `153/153` profiles)
- **Evidence Log**: `0100AD80208A8000-20261205-171112.log`
- **Crashing Call**: `vkCreateGraphicsPipelines` (`seq=194669`, `tid=21669`, `RHIThread 0x1019`)
- **Target Shader**: `206f0c6f284f21e1` (`codeSize=6692` bytes, `VkShaderModule 0x7555a70730`, paired in `dm/games/0100AD80208A8000/shader_pairs.tsv:2184` with `0a24f80fbcd7b2e2`)

---

## 1. Shader Extraction & Validation Status

- `206f0c6f284f21e1` is confirmed in `dm/games/0100AD80208A8000/shader_pairs.tsv:2184`.
- `spirv-val` and `spirv-dis` are not installed on this Windows host (and WSL returned `Wsl/E_ACCESSDENIED` in the sandbox), so offline SPIR-V disassembly/validation of the 6692-byte module could not be run locally.

---

## 2. Graphics Pipeline State Audit (`pstate_fill` & `full_pipeline`)

Decoded `gfx_info` from `0100AD80208A8000-20261205-171112.log`:
- **`ns=1`, `stages=0x1@0x7555a70730`**: Single-stage **vertex-only** pipeline (`VK_SHADER_STAGE_VERTEX_BIT = 0x1`), `sh[1] == NULL`. Valid Vulkan 1.3.
- **`rsg=0x0`, `spec=0x0`**: No `VkPipelineShaderStageRequiredSubgroupSizeCreateInfo` and no `VkSpecializationInfo`.
- **`ncol=0`, `dfmt=129`, `sfmt=129`, `samp=1`, `blend=0`**: `129` = `VK_FORMAT_D24_UNORM_S8_UINT`. `rp=0x74e5fa4240` (`vka_rp_compat`), `sub=0`, `P->bs.attachmentCount=0`, `rasterizationSamples=1`. Valid Vulkan 1.3.
- **`vin=0`, `dyn=21`, `topo=3`**: `VK_PRIMITIVE_TOPOLOGY_TRIANGLE_LIST`, 20 base dynamic states + `VK_DYNAMIC_STATE_VERTEX_INPUT_EXT` (`V.vin_dyn == 1`). Valid Vulkan 1.3.
- **`pc=0x759532e0e0`, `flags=0x0`, `pNext=1000192000`**: `1000192000` = `VK_STRUCTURE_TYPE_PIPELINE_CREATION_FEEDBACK_CREATE_INFO` (`vka_pso.c:659`), with `pipelineStageCreationFeedbackCount = P->ns = 1`, `fb_st[5]`, `fb_all`, and `fbi.pNext = NULL`. Valid Vulkan 1.3.

**Result**: No invalid Vulkan 1.3 state or `pNext` corruption was found in `pstate_fill()` or `full_pipeline()`.

---

## 3. Ranked Hypotheses

1. **H1 (P0) — Mali `r49p1` Driver Compiler Defect on Vertex-Only (`ns=1`) Pipeline / `206f0c6f284f21e1` SPIR-V**: `libGLES_mali.so+0x1f810f0` dereferences `NULL+0x18` while compiling/linking this 6692-byte vertex-only pipeline.
2. **H2 (P1) — `VkPipelineCache` (`g_pc`) Lookup/Insert Fault**: `g_pc` (`0x759532e0e0`) triggers a NULL dereference inside `libGLES_mali.so` during `vkCreateGraphicsPipelines`.

---

## 4. ONE Targeted Next Diagnostic Proposal (Zero Rebuild)

- **Test `DM_VK_PCACHE=0`** (keeping the exact IC-G2 config) on `0.14-icg2-diagnostic`:
  - **Why**: Single-variable test to immediately rule in or rule out `VkPipelineCache` (`g_pc`) as the trigger without any APK rebuild or cache deletion.
  - **Expected Result**:
    - If `DM_VK_PCACHE=0` **passes**, the crash is a `VkPipelineCache` bug on Mali `r49p1`.
    - If `DM_VK_PCACHE=0` **still crashes** with `206f0c6f284f21e1`, `H1` (Mali `r49p1` compiler defect on `206f0c6f284f21e1` / `ns=1`) is confirmed, and the next step is extracting the 6692-byte `.spv` for `spirv-val` / `spirv-dis` and a minimal standalone reproducer.
