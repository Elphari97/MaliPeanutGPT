# M10A — Driver Errata & Compatibility Database Design

**Date**: `2026-12-04`  
**Scope**: M10A-2 structured driver compatibility database distinguishing hardware limits, proprietary stock driver bugs, custom driver (PanVK) differences, and runtime implementation bugs.

---

## 1. Driver Identification Fields

To avoid brittle GPU marketing-name checks (e.g., `deviceName.contains("Mali-G925")`), M10B should extract a normalized `vka_drv_info` struct at device creation (`vka_dev.c`):

| Field | Vulkan Source | Purpose |
|---|---|---|
| `vendor_id` | `VkPhysicalDeviceProperties.vendorID` | `0x13B5` (ARM) or `0x13B6` (legacy/Dolphin) |
| `device_id` | `VkPhysicalDeviceProperties.deviceID` | Distinguish Mali GPU core generation |
| `driver_id` | `VkPhysicalDeviceDriverProperties.driverID` | `VK_DRIVER_ID_ARM_PROPRIETARY` (`9`) vs `VK_DRIVER_ID_MESA_PANVK` (`25`) |
| `driver_version` | `VkPhysicalDeviceProperties.driverVersion` | Raw driver version (`0xc401000` on `r49p1`) |
| `driver_name` / `driver_info` | `VkPhysicalDeviceDriverProperties` | Parse `r<major>p<minor>` (e.g., `v1.r49p1-03bet0` -> `major=49, minor=1`) |
| `api_version` | `VkPhysicalDeviceProperties.apiVersion` | Core Vulkan `1.1` / `1.2` / `1.3` / `1.4` |
| `is_panvk` | `driver_id == VK_DRIVER_ID_MESA_PANVK` | Custom Mesa driver; never apply proprietary `libGLES_mali` workarounds |

---

## 2. Known Driver Errata & Workaround Matrix

| Erratum ID | Affected Hardware / Driver | Category | Symptom / Root Cause | Mitigation | Status in MaliPeanutGPT |
|---|---|---|---|---|---|
| **MALI-ERR-001** | ARM Proprietary `r49p1` (`G925`, `G720`) & `r54+` | Proprietary Driver Bug | `vkCmdBeginRendering` (Dynamic Rendering) causes Scudo `mmap/munmap` churn and non-deterministic NaN/Inf cascades across pause/menu transitions (BOTW). | Default `DM_VK_CLASSIC_RP=1` (`vka_classic_rp()`). | **ALREADY IMPLEMENTED** (M11D, `vka_draw.c:348`). |
| **MALI-ERR-002** | ARM Proprietary (All TBDR Mali) | Hardware / TBDR Semantics | Binding same `VkImageView` to multiple color slots in one pass with partial write masks causes unwritten slot to overwrite tile memory on `STORE_OP_STORE` (BOTW G-buffer). | `DM_VK_MALI_PASS_DUP_NULL=1` deduplicates duplicate color slots (`vka_draw.c:rp_begin()`). | **ALREADY IMPLEMENTED** (M11C, default `0`; evaluate enabling per-profile or auto). |
| **MALI-ERR-003** | ARM Proprietary (All Mali) | Hardware / Driver Spec | Narrow 8/16-bit integer RTs saturate out-of-range shader outputs instead of wrapping low bits. | `DM_VK_RT_NARROW=1` (`vka_shader.c:738-761`). | **ALREADY IMPLEMENTED** (M4B). |
| **MALI-ERR-004** | ARM Proprietary `r42–r47` (`G57/G68/G610/G615/G715`) | Proprietary Compiler Bug | **Arm Erratum 3787671**: `(x << c0) >> c1` with literal `c1 > c0` on cbuf1 indexed offset miscompiled in shader compiler (`TOTKDroid` `e5593e5`). | Gate on `arm_drv_major >= 42 && arm_drv_major <= 47`: add runtime-opaque zero or SPIR-V workaround. | **NEW (M10C Candidate)** (`r49p1` unaffected). |
| **MALI-ERR-005** | ARM Proprietary `r44p1` (`G615` / older) | Proprietary Driver Bug | RT-to-texture shortcuts and `VK_EXT_extended_dynamic_state` cause black screen / corruption (`xendroid-mali` `a546fcc7`, `742e3147`). | Gate dynamic state / RT-shortcut workarounds on `arm_drv_major <= 46`. | **INFERRED / DEVICE TEST REQUIRED**. |
| **MALI-ERR-006** | ARM Proprietary `< r47` (ANGLE) | Proprietary Compiler Bug | `supportsSPIRV14` / `OpSelect` miscompilation on pre-`r47` Mali drivers; secondary command pools leak without `RESET_COMMAND_BUFFER_BIT`. | Gate SPIR-V 1.4 features on `arm_drv_major >= 47`; keep command pool reset flags safe. | **INFERRED** (ANGLE `vk_renderer.cpp`). |
| **MALI-ERR-007** | ARM Proprietary `r49p1` (Mali-G925) | Hardware / Format Limit | `R16G16B16A16_UNORM` (NVN `0x2a`) lacks `SAMPLED_IMAGE_FILTER_LINEAR_BIT`; nearest fallback smears BOTW water heightfields. | Software `texelFetch` bilinear (`slin`) via `vka_spvpatch.c` when format lacks linear filter bit. | **CONFIRMED GAP** (M11R P1, deferred to M10C/post-M11). |
| **MALI-ERR-008** | ARM Proprietary (All `r49p1` & older) | Driver Limitation | Lacks `VK_EXT_robustness2` `nullDescriptor` (`V.null_desc == 0`). | Buffers/images use `g_zero`/`g_sink`/`placeholder()`; texel buffers & LSFG (`c->blank`) need fallback. | **PARTIAL** (draws OK; texel buf & LSFG open). |
| **MALI-ERR-009** | ARM Proprietary (`r49p1` & older) | Driver Limitation | No `VK_EXT_map_memory_placed`, no `fd_alias`, no `VK_EXT_external_memory_host` (appears only on `r54+`). | `V.mali_staging = 1` Copy Mode + `HOST_CACHED` (`DM_VK_MALI_HOST_CACHED=1`). | **ALREADY IMPLEMENTED** (M3–M8B). |
| **MALI-ERR-010** | ARM Proprietary (All Mali) | Hardware Architecture | Subgroups: `size 16`, vertex/geometry stages lack subgroup support (`stages 0x3f30`). | `one-invocation subgroups` + `DM_VK_SHUFFLE_LDS=1` (`vka_shader.c`). | **ALREADY IMPLEMENTED**. |
| **MALI-ERR-011** | Mesa PanVK (`driverID == 25`) | Custom Driver | Distinct capability profile (e.g., may expose `nullDescriptor` or different `push_descriptor` / `HOST_CACHED` behavior; does not have `libGLES_mali` Dynamic Rendering Scudo bug). | Key on `driverID == VK_DRIVER_ID_MESA_PANVK`; probe capabilities honestly without applying `libGLES_mali` errata blindly. | **NEW (M10B Candidate)**. |

---

## 3. Classification Discipline

- **Do NOT enable all workarounds on all Mali GPUs**:
  - `MALI-ERR-004` (`3787671`) must ONLY activate on `r42–r47`.
  - `MALI-ERR-001` (Classic RP default) applies on `ARM_PROPRIETARY` when `imagelessFramebuffer` is available; PanVK should probe/use its own optimal path.
  - `MALI-ERR-007` (`slin`) activates strictly by `vkGetPhysicalDeviceFormatProperties` (`!(optimalTilingFeatures & VK_FORMAT_FEATURE_SAMPLED_IMAGE_FILTER_LINEAR_BIT)`), never by GPU name.
