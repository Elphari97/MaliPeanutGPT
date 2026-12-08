# F1A — ZeroFG vs Mali-G925 (`r49p1`) Capability Matrix

- **Target Device**: Xiaomi 15T Pro — Mali-G925 Immortalis MC12 (`vendor=0x13b5`, `device=0xd8300010`)
- **Driver**: ARM proprietary stock `r49p1` (`v1.r49p1-03bet0...`, `drv_id=9(arm-prop)`, `drv_ver=0xc401000`, Vulkan `1.3.278`)
- **Host Device Setup**: `dm/gfx/vk_android/vka_dev.c` (queries and enables `VkPhysicalDeviceFeatures2`, `f11`, `f12`, `f13` on `V.dev`)

---

## 1. Vulkan Feature & Extension Audit

| Requirement | ZeroFG Scope | Required? | Mali-G925 `r49p1` Status | Classification | Notes |
|---|---|---|---|---|---|
| **Vulkan API >= 1.3** | Core (`df_context.cc:184`, `rc7_context.cc:217`) | **Mandatory** | `api=1.3.278` | **Supported natively** | Verified in `[mali-diag] gpu=... api=1.3.278` |
| **`synchronization2`** | `VkPhysicalDeviceVulkan13Features::synchronization2` (`vkCmdPipelineBarrier2`) | **Mandatory** | Core 1.3; `f13` queried & enabled in `vka_dev.c:298-302` | **Supported natively** | Verify `f13.synchronization2 == VK_TRUE` at runtime in F1C |
| **`shaderStorageImageExtendedFormats`** | `VkPhysicalDeviceFeatures::shaderStorageImageExtendedFormats` | **Mandatory** | Supported on Valhall CSF (`G925`); `f2` enabled in `vka_dev.c:301` | **Supported natively** | Required for `R16_SFLOAT` / `R16G16_SFLOAT` / `A2B10G10R10` storage images; verify in F1C |
| **Compute Shaders + Storage Images** | All ZeroFG passes | **Mandatory** | Core Vulkan | **Supported natively** | Verified |
| **Motion Vectors / Depth Buffers** | N/A | **Not required** | N/A | **Not required** | Purely color-frame optical flow |
| **Null Descriptors (`VK_EXT_robustness2`)** | N/A | **Not required** | `null_desc=0` (unsupported on Mali stock) | **Not required** | **Key advantage over LSFG**: ZeroFG never uses null descriptors |
| **Buffer Device Address (`BDA`)** | N/A | **Not required** | `bda=1` | **Not required** | ZeroFG uses standard SSBO/image descriptors |
| **External Memory / Semaphores** | N/A | **Not required** | `placed=0`, `fd_alias=0` | **Not required** | Host supplies normal `VkImage` + `VkCommandBuffer` |
| **`shaderFloat16` (`f12`)** | Optional half-precision path | Optional | `fp16=1` (`[mali-diag] features`) | **Supported natively** | Enabled in `vka_dev.c:299` |
| **Subgroup 64-wide (`df_patch_sg`)** | `subgroup_size >= 64` + `ARITHMETIC` + `COMPUTE_BIT` (`df_context.cc:206`) | Optional | `subgroup=16` (`16-16`, `ops=0x6ff`, `stages=0x3f30`) | **Unsupported (graceful fallback)** | `use_subgroup_` evaluates `false`; ZeroFG automatically selects `df_patch_q8` or `df_patch_wg` |
| **Subgroup Quad/8-wide (`df_patch_q8`)** | `subgroup_size >= 8` + `SHUFFLE_BIT` + `COMPUTE_BIT` (`df_context.cc:211`) | Optional | `subgroup=16`, `SHUFFLE_BIT (0x10)` in `0x6ff`, `COMPUTE_BIT (0x20)` in `0x3f30` | **Supported natively** | `use_quad_` evaluates `true` on Mali-G925; `kCompat` falls back to `df_patch_wg` |
| **`VK_EXT_filter_cubic` / `VK_IMG_filter_cubic`** | Optional cubic colour sampling (`rc7_context.cc:599`) | Optional | Typically absent on ARM Mali stock | **Portable fallback** | Falls back automatically to linear filtering (`VK_FORMAT_FEATURE_SAMPLED_IMAGE_FILTER_LINEAR_BIT`) |
| **`VK_EXT_pipeline_executable_properties`** | Diagnostic only | Optional | Diagnostic only | **Not required** | Disabled by default |

---

## 2. Image Format Audit

| Format | Usage Required by ZeroFG | Engine | Mali-G925 Classification |
|---|---|---|---|
| **`VK_FORMAT_R16_SFLOAT`** | `STORAGE \| SAMPLED \| SAMPLED_FILTER_LINEAR` | `ReallyZero` (`df_context.cc:190`) | **Supported natively** (verify `VkFormatProperties` in F1C) |
| **`VK_FORMAT_R16G16B16A16_SFLOAT`** | `STORAGE \| SAMPLED \| SAMPLED_FILTER_LINEAR` | `ReallyZero` (`df_context.cc:190`) | **Supported natively** (core Vulkan storage format) |
| **`VK_FORMAT_R16G16_SFLOAT`** | `STORAGE \| SAMPLED \| SAMPLED_FILTER_LINEAR` | `Zero` (`rc7_context.cc`) | **Supported natively** (verify `VkFormatProperties` in F1C) |
| **`VK_FORMAT_R8G8B8A8_UNORM`** | `STORAGE \| SAMPLED \| SAMPLED_FILTER_LINEAR` | `Zero` (`rc7_context.cc:219`) | **Supported natively** (core Vulkan storage format) |
| **`VK_FORMAT_A2B10G10R10_UNORM_PACK32`** | `STORAGE \| SAMPLED \| BLIT_SRC` | Both (`df_context.cc:191`, `rc7_context.cc:220`) | **Supported natively** (verify `VkFormatProperties` in F1C) |
| **Swapchain / Host Output (`R8G8B8A8_UNORM`, etc.)** | `BLIT_DST \| TRANSFER_DST` (if not `A2B10G10R10`) | Both | **Supported natively** |

---

## 3. Feasibility Verdict (Gate A)

- **Legal Gate**: **PASS** (`Apache-2.0 OR GPL-2.0-or-later`, compatible with `GPL-3.0-or-later`).
- **Technical Gate**: **PASS** — all mandatory Vulkan 1.3 capabilities (`API 1.3`, `synchronization2`, `shaderStorageImageExtendedFormats`) are present on Mali-G925 `r49p1` and already enabled in `vka_dev.c`. Unlike LSFG, ZeroFG **does not** require `nullDescriptor` (`VK_EXT_robustness2`).
- **Open Hardware Questions for F1C Standalone Prototype**:
  1. Runtime confirmation of `VK_FORMAT_R16_SFLOAT` / `R16G16_SFLOAT` / `A2B10G10R10_UNORM_PACK32` optimal tiling feature flags on `r49p1`.
  2. Actual GPU execution time (ms) of `Mode::kReallyZero` vs `Mode::kZero` (`kZeroLight` / full) at `640x360`, `960x540`, and `1280x720` on Mali-G925 (16-wide subgroups, `df_patch_q8` vs `df_patch_wg`).
