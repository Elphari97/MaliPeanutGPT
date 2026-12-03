# M11R — Architecture Comparison

Comparison of **MaliPeanutGPT**, **Upstream Peanuts / Banana Native**, **BOTWRecompAndroid**, **TOTKDroid**, and **XenDroid Mali** based on direct source inspection (`2026-12-03`).

---

## 1. Subsystem Matrix

| Dimension | MaliPeanutGPT (`af0b5b39`) | Upstream Peanuts (`v0.1.10-1`) | BOTWRecompAndroid (`f148bf5`) | TOTKDroid (`a6a3045`) | XenDroid Mali (`79439d17`) |
|---|---|---|---|---|---|
| **Execution Model** | Native ARM64 NSO/NRO rewriter (`patch_nso.py`) | Native ARM64 NSO/NRO rewriter | Static PPC/ARM64 recompiler + Native mode | Static ARM64 recompiler + Native mode | Xbox 360 PowerPC->ARM64 JIT (`a64`) |
| **Guest OS Services** | General Horizon OS HLE (`dm/host`, `android/host`) | General Horizon OS HLE | BOTW-tailored Horizon HLE (`runtime/services/`) | TOTK-tailored Horizon HLE (`runtime/services/`) | Xbox 360 Kernel HLE (`xenia/kernel/`) |
| **Graphics API** | NVN -> Vulkan (`dm/gfx/vk_android/`) | NVN -> Vulkan (`dm/gfx/vk_android/`) | NVN -> Vulkan (`runtime/nvn/vulkan/`) | NVN -> Vulkan (`runtime/nvn/vulkan/`) | Xbox 360 Xenos PM4 -> Vulkan (`xenia/gpu/vulkan/`) |
| **Guest Memory (Mali)** | Copy Mode (`DM_VK_MALI_STAGING=1`): persistent shadow `VkBuffer` (`HOST_CACHED` / `HOST_COHERENT`) + `nvn_dirty.c` (`DM_DIRTY_CHUNK=1`) | Requires `placed` or `fd_alias` (no Mali stock Copy Mode) | `gcopy_mode`: `gres` arena + `wt_frun` SIGSEGV page tracking + 8-byte CAS writeback (`97f14f2`) + `cbwin` snapshot | `gcopy_mode` + optional AHB blocks (`1f41aee`) + `VK_EXT_external_memory_host` + `dc cvac/civac` on Mali r54 (`9e4dc19`) | `VulkanSharedMemory` with CPU upload/invalidation |
| **Shader Translation** | Offline AOT SPIR-V (`dmsh_xlate_bin`) + runtime SPIR-V patching (`vka_spvpatch.c`) | Offline AOT SPIR-V (`dmsh_xlate_bin`) | Runtime Maxwell->GLSL->shaderc (`maxwell/translate.c`) | Runtime Maxwell->GLSL->shaderc (`maxwell/translate.c`) + `.smeta` cache | Runtime Xenos->SPIR-V (`spirv_shader_translator.cc`) |
| **Texture Processing** | CPU + **GPU Compute BCn decode** (`M9B`) + **GPU Compute ASTC 4x4** (`M9C`) + BCn Alias (`M9B-4`) | Native HW BCn (`textureCompressionBC`); CPU `bcdec` fallback | Parallel 4-thread CPU BCn decode (`bc_parallel.h`) + analytic `BC1->ASTC 4x4` (`bc1_astc.c`) | Parallel CPU BCn decode + `TexContentCache` + `O(1) views_forget` (`84feb47`, `06be247`) | Xenos tiled->linear compute shaders (`texture_load_*.cs.slang`) |
| **Synchronization** | Host-signalled timeline probe (`vka_dev.c`), `vka_gbar.h` narrow barriers, `vka_dloop.h` | Same as MaliPeanutGPT minus Mali-specific guards | `mali-waiter` (`7fd2b91`), `dchain` compute chaining (`7845d58`), `in-place feedback` (`9f46f29`) | Same + `LARECOMP_BARRIER_FRAG`, `VS_HAZARD_GPU_OWNED` (`6f6c5f9`) | Vulkan pipeline barriers + `CompatibilityRendering()` |
| **Driver Workarounds** | `DM_VK_RT_NARROW`, `DM_VK_CLASSIC_RP`, 1-lane subgroup + LDS shuffle | Adreno/Turnip-first | `pass_dup_null`, `rt_kind_key`, `slin` SW linear filter, `c->blank` LSFG, classic RP default r49+ | Same + Arm erratum 3787671 (`e5593e5`), `depth_none_on`, `DETACH`, pre-rotation | `mali_auto_compatibility_rendering` (`r44`), EDS off on Mali errata (`742e3147`) |
| **Design Scope** | General-purpose (153+ Switch titles) | General-purpose | Single-game (BOTW) | Single-game (TOTK) | Multi-game Xbox 360 emulator |

---

## 2. Portability Classification

1. **Directly Applicable Techniques (Low Adaptation)**:
   - `pass_dup_null` duplicate color attachment deduplication (`BOTWRecompAndroid/exec.c:2678-2687`) -> `vka_draw.c:rp_begin()`.
   - `lsfg_chain.c` 1x1 `c->blank` image for `!V.null_desc` (`BOTWRecompAndroid` `e3ccd7a`) -> `vka_framegen.c` & `lsfg_chain.c`.
   - `O(1) views_forget` (`TOTKDroid` `06be247`) -> `vka_tex.c` view table cleanup.
   - `nlclear` (`vkCmdClearAttachments` -> `LOAD_OP_CLEAR` promotion) -> `vka_draw.c:rp_begin()`.
   - `gmem_zero` once per submission (`TOTKDroid` `fbf11ed`) -> `vka_draw.c` `g_zero`.

2. **Techniques Requiring Architectural Adaptation**:
   - `slin` software linear filtering (`BOTWRecompAndroid` `a106b0c`): requires SPIR-V patching in `vka_spvpatch.c` instead of GLSL emission in `translate.c`.
   - `LARECOMP_DETACH` (`TOTKDroid` `a3a9130`) & `depth_none_on` (`926862c`): must integrate cleanly with `vka_draw.c` classic RP and `vka_exec_discard_mask`.
   - `gcopy_back_changed` 8-byte CAS writeback (`BOTWRecompAndroid` `97f14f2`): adapt to `vka_mem.c:vka_mali_sync_from_gpu()` if concurrent CPU/GPU writes corrupt heap headers.
   - `TexContentCache` (`TOTKDroid` `84feb47`): adapt to `vka_tex.c` while preserving `M9B` GPU BCn and `M9C` ASTC paths.

3. **Conceptual References Only**:
   - `wt_frun` SIGSEGV page write tracking (`BOTWRecompAndroid` `aa34207`) — MaliPeanutGPT already uses `nvn_dirty.c` `DM_DIRTY_CHUNK=1` + `HOST_CACHED` (`M8B-1e`).
   - `xendroid-mali` `CompatibilityRendering()` (`f62b7037`, `a546fcc7`) — useful reference for `r44p1` driver errata gating in future driver-compat milestones.

4. **Incompatible or Unsuitable Techniques**:
   - `TOTKDroid` `host_import` + `dc cvac/civac` (`9e4dc19`): Mali-G925 `r49p1` lacks `VK_EXT_external_memory_host` (verified in Milestone 2).
   - `BOTWRecompAndroid` `bc_parallel.h` / `bc1_astc.c`: superseded by MaliPeanutGPT's superior `M9B` GPU BCn decoder and `M9C` GPU ASTC 4x4 transcoder.
   - `TOTKDroid` `maxwell_cb1_opaque` (`e5593e5`): `BOTWRecompAndroid`/`TOTKDroid` emit GLSL `cb1[...]`; MaliPeanutGPT uses AOT SPIR-V (`dmsh_xlate_bin`), so any r42–r47 erratum 3787671 mitigation would need SPIR-V or translator-level handling.
