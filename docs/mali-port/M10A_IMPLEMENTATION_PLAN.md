# M10A — Prioritized Implementation Plan (M10B / M10C / M10D)

**Date**: `2026-12-04`  
**Constraint**: Do not start M10B code edits until explicit user approval. Preserve Mali-G925 (`M6G` + `M11D` Classic RP) baseline and Adreno/Turnip behavior at every step.

---

## Prioritized Implementation Candidates

| Rank | ID | Item | Target Files | Correctness / Compat Impact | Perf / Mem Impact | Complexity / Risk | Physical Validation |
|---|---|---|---|---|---|---|---|
| **1 (P0)** | **M10B-1** | **Driver Fingerprinting & Errata DB (`vka_drv_info`)**: Parse `vendorID`, `deviceID`, `driverID` (`ARM_PROPRIETARY` vs `MESA_PANVK`), `r<major>p<minor>` in `vka_dev.c`. | `vka_dev.c`, `vka.h`, `vka_readiness.c` | Enables accurate capability/errata gating without GPU name hacks. | Neutral | Low / Very Low | Mali-G925 (`r49p1`) |
| **2 (P0)** | **M10B-2** | **Relax Hard Vulkan 1.3 / `dynamicRendering` Gate**: Allow Vulkan 1.1/1.2 devices when Classic `VkRenderPass` + `VkFence` timeline emulation (`tl_host`) are usable; add standard `VkFramebuffer` fallback when `!V.imageless`. | `vka_dev.c`, `vka_draw.c` | **Unblocks** Bifrost & Valhall JM (`G57/G77/G68/G78/G610`) on stock VK 1.1/1.2 drivers. | Neutral | Medium / Low-Med | Mali-G925 (`DM_VK_API_CAP=1.1/1.2` sim) + community JM device |
| **3 (P0)** | **M10B-3** | **Adaptive Backend Policy Engine**: Replace `Mali-G925`-only check in `Prefs.java` with capability-driven **Compatibility / Balanced / Performance** selection + `[mali-diag]` startup block. | `vka_dev.c`, `Prefs.java` | Unlocks `HOST_CACHED` + `M6G` optimizations for `G720/G715/G710` CSF while protecting older GPUs. | High on non-G925 CSF | Low / Low | Mali-G925 (`Auto` == `M6G`) |
| **4 (P1)** | **M10C-1** | **Pooled Descriptor Fallback for `vka_bc_gpu` & `vka_astc_gpu`**: Support devices lacking `VK_KHR_push_descriptor` (`!V.push_desc`). | `vka_bc_gpu.c`, `vka_astc_gpu.c` | Restores GPU BCn/ASTC on older Mali drivers without `push_descriptor`. | High (avoids CPU BCn stall) | Low-Med / Low | Mali-G925 (`DM_VK_PUSH_DESC=0` test) |
| **5 (P1)** | **M10C-2** | **Targeted Errata Gating**: Arm erratum `3787671` (`r42–r47`) + `r44p1` `vin_dyn` / RT-shortcut guard + `slin` software linear filter (`R16G16B16A16_UNORM`). | `vka_dev.c`, `vka_spvpatch.c`, `vka_tex.c` | Fixes shader miscompilation on `r42–r47` and BOTW water smearing on `r49p1`. | Neutral | Medium / Low-Med | G925 (`slin`) + community `r44–r47` |
| **6 (P1)** | **M10C-3** | **Memory-Pressure & Low-RAM Tiering**: Scale `VKTL_FLOOR` (`256/384/512 MiB`) by `MemTotal`, add periodic memory telemetry, and evaluate `MADV_PAGEOUT` + Demon Slayer OOM root cause. | `vka_texlimit.h`, `vka_lowram.h`, `vka_tex.c` | Prevents `lmkd` kills on 6–8 GB devices and diagnoses Demon Slayer. | High (RSS) | Low-Med / Low | Mali-G925 (Demon Slayer) + 6/8 GB community |
| **7 (P2)** | **M10C-4** | **Unbound Texel Buffer Fallback (`!V.null_desc`)**: Avoid skipping draws on `vka_draw.c:2135` when a 1x1 dummy `VkBufferView` can be bound. | `vka_draw.c` | Prevents missing geometry on Mali without `nullDescriptor`. | Neutral | Low / Low | Mali-G925 |

---

## Phased Rollout

- **M10B (Foundation)**: `M10B-1` + `M10B-2` + `M10B-3` + `[mali-diag]` community log header -> verify `Mali-G925` (`FC27` + `BOTW` + `Stray` zero regression).
- **M10C (Fallbacks & Memory)**: `M10C-1`..`M10C-4` -> verify with simulated capability toggles on `Mali-G925` (`DM_VK_PUSH_DESC=0`, etc.).
- **M10D (Community Validation)**: Distribute test APK to community testers (`G57/G68/G78/G710/G715/G720`) using `M10A_COMMUNITY_TEST_PLAN.md`.
- **M10E (Stabilization)**: Freeze errata DB & release prep.
