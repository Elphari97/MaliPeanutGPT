# M10A — Multi-Repository Deep Research

**Date**: `2026-12-04`  
**Methodology**: Targeted source and specification inspection across Research Groups A–F, reusing M11R (`D:\mali-m11r-research\`) and M9A (`D:\malipeanut-references\bcn_layer`) without indiscriminate cloning. Every finding is classified as **CONFIRMED**, **INFERRED**, **DEVICE TEST REQUIRED**, **NOT APPLICABLE**, or **ALREADY IMPLEMENTED**.

---

## Group A — Mali-Specific Implementations

### A1. `DEGROUCHO/xendroid-mali`
1. **Repo**: `https://github.com/DEGROUCHO/xendroid-mali` | **Commit**: `79439d178f3de54bca601fb11c37334dde666b50` | **License**: `BSD-3-Clause`
2. **Source**: `src/xenia/gpu/vulkan/vulkan_compatibility.h` (commits `a546fcc7`, `f62b7037`, `742e3147`)
3. **Problem**: Black screen on `r44p1` Mali-G615 with RT-to-texture shortcuts and `VK_EXT_extended_dynamic_state` errata.
4. **Applicability**: Older Valhall `r44p1` stock drivers.
5. **Relation to MaliPeanutGPT**: MaliPeanutGPT's NVN replay does not use Xenia's RT shortcut system, and `vka_dev.c` already gates `vin_dyn` via `DM_VK_VIN_DYN`. However, `r44p1` dynamic-state gating is a key reference for `MALI-ERR-005`.
6. **Status**: **INFERRED / DEVICE TEST REQUIRED** (Priority: **P2**, M10B/M10C).

### A2. Mesa PanVK / Panfrost / Panthor
1. **Repo**: `https://gitlab.freedesktop.org/mesa/mesa` | **Branch**: `main` | **License**: `MIT` (Mesa)
2. **Source**: `src/panfrost/vulkan/panvk_physical_device.c`, `panvk_vX_physical_device.c`
3. **Problem**: Open-source Vulkan driver support across Bifrost (`v7`), Valhall JM (`v9`), and Valhall/5th Gen CSF (`v10+` / Panthor DRM). Handles `nullDescriptor` via dummy zero-filled surface tables on `v10+`, supports `dynamicRendering` and `push_descriptor` progressively across generations, and does NOT use `libGLES_mali` Scudo allocators.
4. **Applicability**: Custom Android PanVK wrappers (`faux123`, `JimMali/JimVulkan` `mali-panvk`) and Linux Mali.
5. **Relation to MaliPeanutGPT**: `vka_dev.c` currently treats `driverID != VK_DRIVER_ID_ARM_PROPRIETARY` as non-Mali unless `DM_VK_MALI_STAGING=1` is forced. PanVK lacks `placed` maps (`vka_dev.c:454` `#47`) and should be recognized via `VK_DRIVER_ID_MESA_PANVK` without forcing proprietary `libGLES_mali` errata.
6. **Status**: **CONFIRMED** (Priority: **P1**, M10B).

---

## Group B — Emulator Vulkan Backends

### B1. `dolphin-emu/dolphin`
1. **Repo**: `https://github.com/dolphin-emu/dolphin` | **License**: `GPL-2.0-or-later`
2. **Source**: `Source/Core/VideoBackends/Vulkan/VulkanContext.cpp` (`vendor_id == 0x13B6 || device_name.contains("Mali")` -> `VENDOR_ARM` / `DRIVER_ARM`), `DriverDetails.cpp`
3. **Problem**: Stock Mali drivers exhibit incomplete extension support, shader compilation bugs, and memory quirks; Dolphin maintains a structured `DriverDetails::Bug` table keyed on vendor/driver/version.
4. **Relation to MaliPeanutGPT**: Validates our M10A-2 `vka_drv_info` + structured errata database design. Note: `GPL-2.0-or-later` — conceptual pattern only, do not copy code.
5. **Status**: **CONFIRMED** (Priority: **P1**, M10B).

### B2. `hrydgard/ppsspp`
1. **Repo**: `https://github.com/hrydgard/ppsspp` | **License**: `GPL-2.0-or-later`
2. **Source**: `Common/GPU/Vulkan/VulkanContext.cpp` (`VulkanContext::CreateInstance`), `VulkanFeatures`
3. **Problem**: Requesting `VK_API_VERSION_1_3` unconditionally on older Mali (Vulkan 1.1/1.2) causes device creation failures; also tracks Mali depth/clamp quirks.
4. **Relation to MaliPeanutGPT**: Directly confirms our audit finding in `vka_dev.c:163` (`apiVersion < VK_API_VERSION_1_3` hard-fail).
5. **Status**: **CONFIRMED** (Priority: **P0**, M10B/M10C).

### B3. `mamcjr/BOTWRecompAndroid` & `mamcjr/TOTKDroid` (Reused from M11R)
1. **Repos**: `https://github.com/mamcjr/BOTWRecompAndroid` (`f148bf57`, MIT) & `https://github.com/mamcjr/TOTKDroid` (`a6a30458`, MIT)
2. **Key Findings**:
   - `pass_dup_null` (`exec.c:2674-2687`): **ALREADY IMPLEMENTED** in M11C.
   - Classic `VkRenderPass` default on Mali `r49+` (`c1a29d9`): **ALREADY IMPLEMENTED** in M11D.
   - `vk_arm_driver_major()` (`device_compat.h:67-109`) & Arm erratum 3787671 (`e5593e5` for `r42–r47`): **CONFIRMED** -> **P1/P2** for M10B/M10C.
   - `slin` software linear filter (`a106b0c`): **CONFIRMED** -> **P2** for M10C.
   - `lsfg_chain.c` 1x1 `c->blank` (`e3ccd7a` / `980eacd`): **CONFIRMED** -> **P1** for Operation Fidelity.
   - `nlclear`, `depth_none_on`, `LARECOMP_DETACH`, `O(1) views_forget`, `TexContentCache`, `PREROTATE`: **CONFIRMED** -> **P2** for Operation 4W.
   - `MADV_PAGEOUT` (`dec8130`): **CONFIRMED** -> **P2** for M10 Memory Efficiency.
   - `host_import` + `dc cvac/civac` (`9e4dc19`): **NOT APPLICABLE** on `r49p1` (no `VK_EXT_external_memory_host`); viable only on `r54+` with >7 GB RAM.

---

## Group C — Translation Layers

### C1. `google/angle`
1. **Repo**: `https://github.com/google/angle` | **License**: `BSD-3-Clause`
2. **Source**: `src/libANGLE/renderer/vulkan/vk_renderer.cpp` (`Renderer::initFeatures`, `IsARM`, `isARMProprietary`)
3. **Problem**: Pre-`r47` Mali drivers fail SPIR-V 1.4 (`OpSelect`), leak secondary command pools without `RESET_COMMAND_BUFFER_BIT`, and have mixed depth-stencil `LOAD_OP_NONE` + `LOAD_OP_LOAD` restrictions (`disallowMixedDepthStencilLoadOpNoneAndLoad`).
4. **Relation to MaliPeanutGPT**: Confirms why driver-major (`rXX`) gating is essential before enabling SPIR-V 1.4 or aggressive TBDR load/store optimizations on older Mali.
5. **Status**: **CONFIRMED** (Priority: **P1**, M10B).

### C2. `doitsujin/dxvk`
1. **Repo**: `https://github.com/doitsujin/dxvk` | **License**: `zlib`
2. **Source**: `src/dxvk/dxvk_adapter.cpp` (desktop-oriented; minimal ARM proprietary workarounds compared to ANGLE/Dolphin)
3. **Relation to MaliPeanutGPT**: **NOT APPLICABLE** for Mali proprietary errata, though DXVK's capability-struct pattern is consistent with `vka_dev.c`.

---

## Group D & E — Mobile Rendering & Authoritative References

### D1. `KhronosGroup/Vulkan-Samples` (ARM Mali TBDR Best Practices)
1. **Repo**: `https://github.com/KhronosGroup/Vulkan-Samples` | **License**: `Apache-2.0`
2. **Source**: `samples/performance/render_passes/`
3. **Problem**: `LOAD_OP_LOAD` forces DRAM->tile-SRAM reads; `STORE_OP_STORE` on transient/read-only depth forces tile-SRAM->DRAM writeback.
4. **Relation to MaliPeanutGPT**: `vka_draw.c:895` already applies `STORE_OP_DONT_CARE` via `vka_exec_discard_mask`; `nlclear` (`LOAD_OP_CLEAR`) and `depth_none_on` (`STORE_OP_NONE`) remain high-value **Operation 4W** candidates.
5. **Status**: **CONFIRMED** (Priority: **P2**, Operation 4W).

---

## Group F — Frame Generation Readiness

### F1. `hy300leosquizz-ctrl/ZeroFG`
1. **Repo**: `https://github.com/hy300leosquizz-ctrl/ZeroFG` | **License**: Dual **`Apache-2.0` / `GPL-2.0-or-later`** (compatible with MaliPeanutGPT `GPL-3.0-or-later` APK)
2. **Findings**: Mobile-first Vulkan compute frame-interpolation engine (pyramid coarse-to-fine motion estimation, `Zero` and lighter `ReallyZero` presets, independent Vulkan context). Relies on Vulkan 1.3 compute pipelines, `float16`, storage images, and **subgroup operations** (subgroups are 16-wide in CS/FS on Valhall/5th Gen, but 4/8-wide on Bifrost).
3. **Status**: **INFERRED / DEVICE TEST REQUIRED** (Deferred to **Operation Fidelity**).
