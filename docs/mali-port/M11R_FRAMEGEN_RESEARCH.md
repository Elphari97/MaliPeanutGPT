# M11R — Frame Generation Research (Track E)

Comparison of **MaliPeanutGPT** (`dm/gfx/vk_android/vka_framegen.c`, `lsfg/`) against **BOTWRecompAndroid** (`e3ccd7a`, `runtime/nvn/vulkan/lsfg/`) and **TOTKDroid** (`980eacd`, `runtime/nvn/vulkan/framegen.c`, `lsfg/`).

---

## 1. Architectural Finding

All three projects use the **exact same LSFG C port** (derived from Eden / `lsfg-vk`, `GPL-3.0-or-later`, reading user-supplied `Lossless.dll` shaders at runtime).

### Why MaliPeanutGPT's LSFG Currently Fails on Mali-G925
In `dm/gfx/vk_android/vka_framegen.c` (line 85):
```c
const char *miss = !f12.shaderFloat16 ? "shaderFloat16"
                 : !f2.features.shaderStorageImageExtendedFormats ? "shaderStorageImageExtendedFormats"
                 : !f2.features.shaderStorageImageWriteWithoutFormat ? "shaderStorageImageWriteWithoutFormat"
                 : !V.null_desc ? "null descriptors (robustness2)" : NULL;
```
Because Mali-G925 (`r49p1`) reports `null descriptors: no` (`VK_EXT_robustness2` `nullDescriptor` unsupported), `vka_framegen.c:device_ok()` immediately aborts LSFG initialization.

---

## 2. Proven External Solution (`BOTWRecompAndroid` `e3ccd7a` / `TOTKDroid` `980eacd`)

- **Mechanism**:
  1. In `device_ok()`, remove `!V.null_desc` as a fatal gate (log a diagnostic note instead).
  2. In `lsfg_chain_create()` (`lsfg_chain.c:218`), when `!g_vk.null_descriptors`:
     - Allocate a 1x1 `LSFG_MOTION_FORMAT` (`VK_FORMAT_R16G16B16A16_SFLOAT`) image `c->blank` (transitioned to `VK_IMAGE_LAYOUT_GENERAL` and cleared to `0`).
  3. In descriptor writer `w_tex()` / `w_store()`: bind `c->blank->view` instead of `VK_NULL_HANDLE` when `im == NULL`.
- **Validation Evidence**: `BOTWRecompAndroid` (`e3ccd7a`) verified `LARECOMP_LSFG_BLANK=1` produced correct visual output and `27.7 -> 55.4 fps`.
- **Remaining Mali Checks Needed (When Implementing Post-M11C)**:
  - Verify `shaderFloat16`, `shaderStorageImageExtendedFormats`, `shaderStorageImageWriteWithoutFormat`, and `R8_UNORM` / `RGBA8_UNORM` / `RGBA16_SFLOAT` `STORAGE_IMAGE | SAMPLED_IMAGE_FILTER_LINEAR` on Mali-G925 `r49p1`.
  - Integrate with `vka_fg_pace.h` (already present in MaliPeanutGPT).
- **Status**: **P1**, deferred until after M11C BOTW rendering correctness.
