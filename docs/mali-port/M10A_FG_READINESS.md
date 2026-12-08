# M10A — Frame Generation Readiness Assessment (Research Group F)

**Date**: `2026-12-04`  
**Status**: Preliminary research only. **No FG implementation in M10A**; execution belongs to **Operation Fidelity** (post-M10).

---

## 1. Existing Upstream LSFG (`dm/gfx/vk_android/vka_framegen.c`, `lsfg/`)

- **License**: `GPL-3.0-or-later` (already shipped with `NX_LSFG=ON`, requires user-supplied `Lossless.dll`).
- **Current Blocker on Mali (`vka_framegen.c:85`)**:
  - `device_ok()` hard-rejects any GPU where `!V.null_desc` (`VK_EXT_robustness2` `nullDescriptor`).
  - **Proven Fix (M11R)**: `BOTWRecompAndroid` (`e3ccd7a`) & `TOTKDroid` (`980eacd`) bind a 1x1 `R16G16B16A16_SFLOAT` blank image (`c->blank`) when `!V.null_desc`, unblocking LSFG on Mali `r49p1` (`27.7 -> 55.4 fps` reported in `BOTWRecompAndroid`).
- **Remaining LSFG Hardware Requirements (`vka_framegen.c:84-90`)**:
  - `shaderFloat16` (Vulkan 1.2)
  - `shaderStorageImageExtendedFormats`
  - `shaderStorageImageWriteWithoutFormat`
  - `STORAGE_IMAGE | SAMPLED_IMAGE_FILTER_LINEAR` on `R8_UNORM`, `R8G8B8A8_UNORM`, `R16G16B16A16_SFLOAT`
  - **Mali Compatibility**: Met by Valhall CSF (`G610/G710/G615/G715/G720/G925`) and most Valhall JM (`G78/G68`); often missing `shaderFloat16` or storage formats on Bifrost (`G52/G51`).

---

## 2. Candidate Evaluation: `hy300leosquizz-ctrl/ZeroFG`

- **Repository**: `https://github.com/hy300leosquizz-ctrl/ZeroFG`
- **License**: Dual **`Apache-2.0` / `GPL-2.0-or-later`** (compatible with MaliPeanutGPT's `GPL-3.0-or-later` APK).
- **Technical Characteristics**:
  - Platform-agnostic Vulkan compute frame interpolation (coarse-to-fine pyramid motion estimation, `Zero` and lighter `ReallyZero` modes).
  - Does **not** require user-supplied `Lossless.dll` shaders (major usability advantage over LSFG).
  - **Requirements**: Vulkan 1.3 compute pipelines (`vkCreateComputePipelines`), `float16`, storage images, and **subgroup operations** (need device verification on Mali-G925 16-wide compute subgroups and older Mali).
  - **Integration Risk**: Runs its own independent Vulkan device/presentation context by default; integrating into MaliPeanutGPT's `vka_present.c` + `vka_fg_pace.h` requires adapting ZeroFG to share `V.dev` / `V.q` / timeline semaphores cleanly without breaking native pacing.

---

## 3. Operation Fidelity Plan (Deferred)

1. **Phase F1**: Restore LSFG via `c->blank` (`!V.null_desc`) fallback and verify `R8`/`RGBA8`/`RGBA16F` format checks + `vka_fg_pace.h` on Mali-G925.
2. **Phase F2**: Clone & audit `ZeroFG` source shaders/compute requirements; prototype optional engine selector (`Off` / `LSFG` / `ZeroFG`).
3. **Phase F3**: Benchmark native 60 FPS vs native 30 FPS + FG x2 (latency, artifacts, frame pacing, Watts, °C) on Mali-G925.
