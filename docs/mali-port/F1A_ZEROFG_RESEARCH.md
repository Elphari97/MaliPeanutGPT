# F1A — ZeroFG Research and Feasibility Audit

- **Date**: `2026-12-04`
- **Branch**: `operation-fidelity-fg` (branched from `m10c-validated` `5e7e5dc6`)
- **Status**: **FEASIBLE** — legally and technically compatible for Android/ARM64/Mali-G925 integration (proceed to F1B & F1C).

---

## 1. Upstream Identity & Licensing

| Field | Verified Fact |
|---|---|
| **Project Name** | **ZeroFG** (`1.2.2`, CMake project `zerofg 1.2.0`) |
| **Official Repository** | `https://github.com/hy300leosquizz-ctrl/ZeroFG` |
| **Inspected Commit** | `9a0616a` (*"Inline pacer: hold B one vsync for an early frame instead of skipping its generated frame"*) |
| **Source Availability** | Full C++17 source (`include/`, `src/`) + GLSL compute shaders (`shaders/`) + prebuilt SPIR-V headers (`shaders/prebuilt/rc3/*.h`) + reference presenter (`host/presenter/`, `host/inline/`, `host/portable/`) |
| **License** | Dual-licensed: **`Apache-2.0 OR GPL-2.0-or-later`** (`SPDX-License-Identifier: Apache-2.0 OR GPL-2.0-or-later`; `LICENSE` + `LICENSE-GPL-2.0`). Three host-adapter files in `host/xendroid/` and `host/portable/` carry Xenia's BSD 3-Clause (`LICENSE-Xenia`), which are not required if integrating only the core `zerofg` engine. |
| **Compatibility with MaliPeanutGPT** | **Compatible** — Peanut Native / MaliPeanutGPT is `GPL-3.0-or-later`, which is compatible with both `Apache-2.0` (under GPLv3) and `GPL-2.0-or-later`. |

---

## 2. Supported Platforms, APIs & Build Dependencies

- **Graphics API**: **Vulkan 1.3** compute pipelines (`vkCreateComputePipelines`, `vkCmdDispatch`, `vkCmdDispatchIndirect`, `vkCmdPipelineBarrier2`). No OpenGL/DirectX/Metal dependency.
- **Operating Systems**: Platform-agnostic core (`include/`, `src/`, `shaders/`). Explicitly targets **Android** (ARM64) mobile GPUs (tested upstream on Adreno 840, Adreno 650/Turnip, and emulator hosts XenDroid / ARMSX2 / PPSSPP).
- **ARM64 Compatibility**: Standard C++17 + Vulkan headers only; no x86 intrinsics or desktop-only loader linkage. Resolves all Vulkan entry points dynamically via the host-supplied `PFN_vkGetInstanceProcAddr`.
- **Shader Language & Build**:
  - Compute shaders written in GLSL `#version 450` / `#version 460` (`GL_GOOGLE_include_directive`, `GL_KHR_shader_subgroup_arithmetic`, `GL_KHR_shader_subgroup_shuffle`).
  - Compiled offline with `glslangValidator -V --target-env vulkan1.3 -S comp` + `spirv-opt -O` into `inline constexpr uint32_t[]` headers in `shaders/prebuilt/rc3/`.
  - **Zero runtime shader compiler dependency** and **no Vulkan SDK required at APK build time** when using `ZEROFG_PREBUILT_SHADERS=ON` (or `AUTO`).
- **Runtime Dependencies**: Vulkan 1.3 device + standard C++17 STL (`<memory>`, `<vector>`). No external DLLs (unlike LSFG which requires user-supplied `Lossless.dll`).

---

## 3. Algorithm Architecture & Engines

ZeroFG `1.2.2` provides two independent temporal interpolation engines behind `zerofg::Interpolator`:

1. **`Mode::kReallyZero` (`kDenseFlow`, Economy Engine)** (`src/df/df_context.cc`):
   - Multi-level coarse-to-fine pyramid (`df_down`, `df_up`), global camera shift search (`df_cam`), local patch matching (`df_patch_wg` / `df_patch_q8` / `df_patch_sg`), dense flow solve (`df_dense`, `df_clist`), scene-cut detection (`df_cut`), occlusion/halo fill (`df_halo`), midpoint synthesis (`df_final` / `df_final_phase`), and cleanup (`df_clean_t`).
   - Upstream cost: `~0.94 ms` at `1280x896` on Adreno 840; expected higher on Mali-G925 (to be measured in F1C).
2. **`Mode::kZero` (`kRC7`, Layered Quality Engine)** (`src/rc7/rc7_context.cc`):
   - Builds on half-res `DenseFlow` (`CreateDenseFlowSource`) + layered surface decomposition, nearest-moving-object matte, screen-static HUD hold, judge blending, and Advanced Vector Trail Fill (VTF).
   - Supports `kZeroLight` (`ZeroOption::kZeroLight`, ~40% cheaper render pass) and `kZeroQuarterBase`.

### Inputs, Frame History & Synchronization Contract
- **No game motion vectors or depth buffers required**: purely image-based optical flow from two consecutive real color frames (`previous`, `current`).
- **Input/Output Formats**:
  - Input: Any `VkFormat` supporting `VK_FORMAT_FEATURE_SAMPLED_IMAGE_BIT | SAMPLED_IMAGE_FILTER_LINEAR_BIT` (e.g., `R8G8B8A8_UNORM`, `B8G8R8A8_UNORM`, `A2B10G10R10_UNORM_PACK32`). Supports `ActiveRect` crop for padded/letterboxed frames.
  - Output: `VK_FORMAT_A2B10G10R10_UNORM_PACK32` with `STORAGE` usage writes directly; other swapchain/output formats (e.g., `R8G8B8A8_UNORM`) write to an internal image and `vkCmdBlitImage` to `output` (requires `BLIT_DST` + `TRANSFER_DST`).
- **Frame History & Ownership**:
  - ZeroFG does **not** own a queue, swapchain, or presentation loop.
  - Host passes `VkCommandBuffer` + `frame_context_index` (`0..frame_context_count-1`, recommended `3` for x2) + `previous` / `current` / `output` `zerofg::Image` descriptors with `sequence` IDs.
  - ZeroFG caches pyramid/prep state across consecutive continuous pairs (`previous.sequence == last_current.sequence`) and resets cleanly on sequence gaps, geometry changes, or scene cuts.
- **Synchronization**:
  - Uses Vulkan 1.3 `vkCmdPipelineBarrier2` internally; expects `previous` and `current` in `SHADER_READ_ONLY_OPTIMAL` or `GENERAL`, and transitions `output` back to its declared layout.
  - Host owns queue submission, timeline/binary semaphores, image lifetimes, and presentation pacing.
