# M11R — Mali Driver Compatibility Notes (Track F)

Summary of preliminary driver-compatibility findings across `BOTWRecompAndroid`, `TOTKDroid`, and `xendroid-mali` (`2026-12-03`). Implementation is deferred to a future dedicated driver compatibility milestone.

---

## 1. Driver Detection & Version Parsing

- **Pattern (`BOTWRecompAndroid` `device.c:2434`, `device_compat.h:67-109`)**:
  - Match ARM Mali via `driverID == VK_DRIVER_ID_ARM_PROPRIETARY` **OR** `vendorID == 0x13B5` (catches Xclipse / Maleoon devices that report Mesa or ARM IDs).
  - Parse `VkPhysicalDeviceDriverProperties.driverInfo` for `r<major>p<minor>` (`vk_arm_driver_major()`), e.g., `v1.r49p1-03bet0` -> `49`.
  - Distinguish **PanVK** (`driverID != VK_DRIVER_ID_ARM_PROPRIETARY`) from ARM proprietary stock drivers.

---

## 2. Driver-Generation Matrix

| Driver / GPU Generation | Verified / Reported Behaviors | External Mitigation |
|---|---|---|
| **Mali `r42–r47`** (e.g., G57/G68/G615/G715 on older firmware) | 1. **Arm erratum 3787671**: `(x << c0) >> c1` with literal `c1 > c0` miscompiled in shader compiler (`TOTKDroid` `e5593e5`).<br>2. **Missing `VK_EXT_robustness2` `nullDescriptor`** (`r44`, `BOTWRecompAndroid` `e3ccd7a`).<br>3. **Black screen with RT-to-texture shortcuts** on `r44p1` Mali-G615 (`xendroid-mali` `a546fcc7`, `f62b7037`).<br>4. **Extended dynamic state errata** (`xendroid-mali` `742e3147`). | 1. Add runtime-opaque zero (`(cb1[0][0] * (cb1[0][0] + 1u)) & 1u`) to cbuf 1 indexed offset.<br>2. Bind 1x1 blank image in LSFG (`c->blank`).<br>3. Disable RT shortcuts / EDS via driver-version gate. |
| **Mali `r49p1`** (e.g., **Mali-G925** Xiaomi 15T Pro, **Mali-G720**) | 1. **`vkCmdBeginRendering` Scudo `mmap/munmap` churn** in `libGLES_mali.so` (`BOTWRecompAndroid` `c1a29d9`).<br>2. **No `VK_EXT_external_memory_host`**, no placed maps, no opaque FD export.<br>3. **`R16G16B16A16_UNORM` lacks `SAMPLED_IMAGE_FILTER_LINEAR`** (`a106b0c`).<br>4. **Narrow 8/16-bit integer RT saturation** (`86ac04d`, fixed in MaliPeanutGPT M4B).<br>5. **No `nullDescriptor`**, **1-lane vertex/geometry subgroups**. | 1. Classic `VkRenderPass` default (`DM_VK_CLASSIC_RP=1`).<br>2. Copy Mode (`DM_VK_MALI_STAGING=1` + `HOST_CACHED`).<br>3. Software `texelFetch` bilinear (`slin`).<br>4. `DM_VK_RT_NARROW=1`. |
| **Mali `r54+`** (e.g., Pixel 9 Pro G715 `r54p3`, G1-Ultra `r54p1`) | 1. **`VK_EXT_external_memory_host` available** on non-coherent memory type `0xb` (`TOTKDroid` `9e4dc19`).<br>2. `vkCmdBeginRendering` + `DETACH` + `VK_NULL_HANDLE` crash reports (`TOTKDroid` `#88`, `#90`). | 1. `host_import` + `dc cvac` / `dc civac` cache maintenance (requires >7 GB RAM; inapplicable to `r49p1`).<br>2. Classic `VkRenderPass` avoids `vkCmdBeginRendering` driver crash. |
| **PanVK / Custom Drivers** | Distinct capabilities (e.g., PanVK supports BCn emulation or different descriptor/memory caps). | Key workarounds on `driverID` + feature probes, never assuming ARM proprietary behavior on PanVK. |
