# M10A — MaliPeanutGPT Architecture Audit

**Date**: `2026-12-04`  
**Branch**: `m11-operation-hyrule` (at `d86836e4`, tag `m11-operation-hyrule-complete`)  
**Scope**: Read-only source-level audit of `dm/gfx/vk_android/` and `android/app/` to determine what MaliPeanutGPT currently requires, what already has fallbacks, and what blocks older Mali GPUs (Bifrost, Valhall Gen 1–4, 5th Gen) and custom drivers (PanVK).

---

## 1. Current Hard Requirements vs. Optional Features

### 1.1 Hard Device-Creation Gates (`vka_dev.c`)
| Requirement | Source Location | Current Behavior | Impact on Older Mali / Custom Drivers |
|---|---|---|---|
| **Vulkan 1.3 Physical Device API** | `vka_dev.c:163` (`V.props.apiVersion < VK_API_VERSION_1_3`) | **Hard fail** (`return 0` -> `no Vulkan`) | **Blocks** all Bifrost (`G51/G52/G72/G76`) and many Valhall Gen 1–2 (`G57/G77/G68/G78`) stock drivers capped at Vulkan 1.1 or 1.2. |
| **`timelineSemaphore` (Vk 1.2)** | `vka_dev.c:299` (`!f12.timelineSemaphore`) | **Hard fail** (`return 0`) | **Blocks** Vulkan 1.1 drivers lacking `VK_KHR_timeline_semaphore`. |
| **`dynamicRendering` (Vk 1.3)** | `vka_dev.c:299` (`!f13.dynamicRendering`) | **Hard fail** (`return 0`) even though Mali defaults to Classic `VkRenderPass` (`vka_draw.c:348`) | **Blocks** Vulkan 1.1/1.2 devices that support Classic `VkRenderPass` + `imagelessFramebuffer` but not `VK_KHR_dynamic_rendering`. |
| **Graphics + Compute Queue** | `vka_dev.c:166` | **Hard fail** (`V.qf == UINT32_MAX`) | Met by all Mali Bifrost/Valhall/5th Gen GPUs. |
| **`VK_KHR_swapchain`** | `vka_dev.c:554` | `VRED` (no presentation) | Met by all Android Vulkan devices. |

### 1.2 Features Requiring `V.push_desc` (`VK_KHR_push_descriptor`)
While the main graphics draw path (`vka_pso.c:129`, `vka_draw.c`) supports `L->push == 0` via descriptor pool allocation, **multiple Mali-critical and helper subsystems hard-fail when `!V.push_desc`**:
1. **GPU BCn Compute Decoder (`vka_bc_gpu.c:84,117`)**: Returns `0` (forces CPU `vka_bc_decode` fallback, causing severe frame stalls on older CPUs).
2. **GPU ASTC 4x4 Compute Encoder (`vka_astc_gpu.c:46`)**: Returns `0` (disables ASTC memory savings).
3. **Mesh Draws Through Compute (`vka_memu.c:188`)**: Skips NVN2 mesh draws if `!V.push_desc`.
4. **Scaled Depth/Color Copies (`vka_exec.c:1689,1702,1821,1865`)**: Skips scaled copies when `!V.push_desc`.
5. **B2T / Color-Level Helpers (`vka_tex.c:3735,3814`)**: Skips GPU B2T / mip helpers when `!V.push_desc`.
6. **FSR3 / DLSS / NaN Scan (`vka_fsr3.c:117`, `vka_dlss.c:50`, `vka_nanscan.c:40`)**: Disabled without `V.push_desc`.

**Audit Conclusion**: On older Mali stock drivers (especially Vulkan 1.1/1.2 Bifrost/early Valhall where `VK_KHR_push_descriptor` is frequently absent), `vka_bc_gpu` and `vka_astc_gpu` silently lose GPU acceleration unless a pooled descriptor fallback is added.

### 1.3 Features With Existing Fallbacks
| Feature | Source Location | Fallback Behavior |
|---|---|---|
| `VK_EXT_map_memory_placed` / `fd_alias` | `vka_dev.c:339-342`, `vka_mem.c` | `V.mali_staging = 1` (shadow `VkBuffer` Copy Mode). Currently auto-enables only when `pdr0.driverID == VK_DRIVER_ID_ARM_PROPRIETARY` and `!V.placed && !V.fd_alias`. |
| `imagelessFramebuffer` (Vk 1.2) | `vka_draw.c:344-354` | `vka_classic_rp()` checks `V.imageless`; falls back to Dynamic Rendering if `!V.imageless` (fails if neither is supported). |
| `nullDescriptor` (`VK_EXT_robustness2`) | `vka_draw.c:2060,2117,2135` | Binds `g_zero.buf` / `g_sink.buf` / `placeholder()` for buffers and images. **Unbound texel buffers (`vka_draw.c:2135`) still skip the draw**; **LSFG (`vka_framegen.c:85`) still hard-fails**. |
| `vertexInputDynamicState` | `vka_draw.c:2699`, `vka_pso.c:1471` | Falls back to static vertex input state in PSO key (`vin_static = !V.vin_dyn`). |
| `indexTypeUint8` | `vka_draw.c:3897` | Widens 8-bit indices to 16-bit on CPU. |
| `vertexAttributeInstanceRateDivisor` | `vka_draw.c:2694` | Clamps divisor to `1` (`VRED_ONCE`). |
| `geometryShader` / `tessellationShader` | `vka_shader.c:342-343`, `vka_draw.c:3392` | Refuses shader / skips draw (`VRED_ONCE`). |
| `subgroupSize` / `subgroup_stages` | `vka_shader.c:42-61,406` | Rewrites non-matching / unsupported stages to 1-lane (`one-invocation subgroups`) or `DM_VK_SHUFFLE_LDS=1`. |
| `updateAfterBind` / `descriptorIndexing` (`V.uab`) | `vka_tex.c:4202,4315` | Disables texture pool table / feedback (`VRED`). |
| `VK_EXT_memory_budget` (`V.mem_budget`) | `vka_tex.c:2831-2863`, `vka_texlimit.h` | Falls back to `/proc/meminfo` `MemAvailable` + `/proc/pressure/memory` PSI. |

---

## 2. Implicit Assumptions About Modern Mali / CSF Hardware

1. **Driver ID Assumption (`vka_dev.c:341`, `vka_draw.c:348`, `vka_shader.c:741`)**:
   - `V.mali_staging`, `vka_classic_rp()`, and `vka_rt_narrow_on()` check `driverID == VK_DRIVER_ID_ARM_PROPRIETARY` (and `V.mali_staging`).
   - **Gap**: Does not check `vendorID == 0x13B5` (ARM) or parse `driverInfo` (`r<major>p<minor>`), so custom drivers like **PanVK** (`VK_DRIVER_ID_MESA_PANVK`) or older drivers reporting different IDs are not distinguished by generation (`r32..r47` JM vs `r49+` CSF).
2. **`HOST_CACHED` Memory Assumption (`Prefs.java:641`, `vka_mem.c:560`)**:
   - `Prefs.java` enables `DM_VK_MALI_HOST_CACHED=1` on `MALI_BACKEND_M6G` (default for `Mali-G925`).
   - `vka_mem.c:566` gracefully falls back if no `HOST_VISIBLE | HOST_CACHED` type exists, **but** `Prefs.java:623` defaults all non-G925 Mali GPUs to `MALI_BACKEND_FLOWSTATE` (`HOST_CACHED=0`, `UPLOAD_OPT=0`, `ARCH_OPT=0`), leaving Valhall CSF GPUs (G720, G715, G710) on slower uncached `HOST_COHERENT` reads.
3. **Classic RP vs. Dynamic Rendering (`vka_draw.c:348`)**:
   - Currently enables Classic RP on **all** `VK_DRIVER_ID_ARM_PROPRIETARY` devices when `V.imageless == 1`. On older Mali (`r32..r47`) lacking `V.imageless` (Vulkan 1.1), `vka_classic_rp()` returns `0` and falls back to Dynamic Rendering — which itself may not exist on Vulkan 1.1!
4. **ASTC 4x4 Shader Assumptions (`vka_astc_gpu.c`, `M9C`)**:
   - `astc_4x4.comp` uses GLSL 450 (`OpCapability Shader`) without requiring `shaderInt8` (`uint8_t`), making it more portable than `leegao/bcn_layer` v3, but still gates on `V.push_desc` and `V.astc_caps & VKA_ASTC_4X4`.

---

## 3. Summary of Architectural Gaps for M10B+

1. **Vulkan 1.1 / 1.2 Support Path**: Relaxing the hard `VK_API_VERSION_1_3` and `dynamicRendering` gates in `vka_dev.c` when `Classic VkRenderPass` (with standard `VkFramebuffer` fallback if `!V.imageless`) and fence-based timeline emulation (`tl_host`) are available.
2. **Driver Fingerprinting**: Adding `r<major>p<minor>` parser and `vendorID == 0x13B5` / `VK_DRIVER_ID_MESA_PANVK` awareness in `vka_dev.c`.
3. **Capability-Driven Policy Engine**: Replacing the binary `Mali-G925 -> M6G` vs `everything else -> FlowState` heuristic in `Prefs.java` with a native capability + errata policy layer.
4. **Push-Descriptor Fallback for Compute Helpers**: Adding descriptor-pool fallback in `vka_bc_gpu.c` / `vka_astc_gpu.c` for Mali drivers lacking `VK_KHR_push_descriptor`.
