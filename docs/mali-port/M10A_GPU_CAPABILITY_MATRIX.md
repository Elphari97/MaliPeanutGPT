# M10A — ARM Mali GPU Architecture & Capability Matrix

**Date**: `2026-12-04`  
**Status**: Research Audit (M10A-1). Only **Mali-G925 (`v1.r49p1-03bet0`)** is physically verified on-device in this project; all other generations are classified from ARM architecture specifications, Mesa PanVK/Panfrost/Panthor sources, and `vulkan.gpuinfo.org` reports (**INFERRED / DEVICE TEST REQUIRED**).

---

## 1. Hardware Generation & Scheduling Taxonomy

| GPU Family | Architecture | Gen | Scheduling | Typical Android SoCs | Typical Stock Driver Era | Validation Status |
|---|---|---|---|---|---|---|
| **Mali-G925 / G725 / G625** | 5th Gen (DVS) | 2024 | **CSF** | Dimensity 9400 / 9400+ | `r49p1`–`r54+` (VK 1.3/1.4) | **CONFIRMED** (`G925` `r49p1` on Xiaomi 15T Pro) |
| **Mali-G720 / G620** | 5th Gen (DVS) | 2023 | **CSF** | Dimensity 9300 / 8300 | `r44p1`–`r52+` (VK 1.3) | **DEVICE TEST REQUIRED** |
| **Mali-G715 / G615** | Valhall Gen 4 | 2022 | **CSF** | Dimensity 9200 / 8200, Tensor G3/G4 | `r40p0`–`r54p3` (VK 1.3) | **DEVICE TEST REQUIRED** |
| **Mali-G710 / G610** | Valhall Gen 3 | 2021 | **CSF** | Dimensity 9000 / 8100 / 8000 | `r36p0`–`r47+` (VK 1.1–1.3) | **DEVICE TEST REQUIRED** |
| **Mali-G78 / G68** | Valhall Gen 2 | 2020 | **JM** | Exynos 2100/1080, Kirin 9000, Dimensity 1200/900 | `r26p0`–`r38+` (VK 1.1–1.3) | **DEVICE TEST REQUIRED** |
| **Mali-G77 / G57** | Valhall Gen 1 | 2019 | **JM** | Dimensity 1000/800/700, Exynos 990 | `r19p0`–`r34+` (VK 1.1–1.2) | **DEVICE TEST REQUIRED** |
| **Mali-G76 / G72 / G52 / G51** | Bifrost | 2016–2018 | **JM** | Kirin 980/970/810, Helio G80/G90/G99 | `r12p0`–`r32+` (VK 1.0–1.1) | **EXPLORATORY** (`VK 1.1` cap common) |
| **Mali-T880 / T760** | Midgard | 2014–2015 | **JM** | Exynos 7420/8890, Kirin 950 | `r7p0`–`r28p0` (VK 1.0) | **NOT FEASIBLE** (below min spec) |

---

## 2. Vulkan Capability Matrix by Generation

| Capability / Extension | MaliPeanutGPT Status | G925 (`r49p1` **CONFIRMED**) | G720 / G620 (5th Gen CSF) | G715 / G615 (Valhall CSF) | G710 / G610 (Valhall CSF) | G78 / G68 (Valhall JM) | G77 / G57 (Valhall JM) | G76 / G52 (Bifrost JM) |
|---|---|---|---|---|---|---|---|---|
| **Vulkan API Version** | **Hard Req: 1.3** (`vka_dev.c:163`) | `1.3.278` (**CONFIRMED**) | `1.3` | `1.3` | `1.1`–`1.3` (OEM dep.) | `1.1`–`1.3` (OEM dep.) | `1.1`–`1.2` | `1.0`–`1.1` |
| **Dynamic Rendering** | **Hard Req** (`vka_dev.c:299`) | Yes (buggy on `r49p1`) | Yes | Yes (`r44+`) | Conditional (VK 1.3) | Conditional | Rare on stock | **No** |
| **Classic Render Pass** | Default on Mali (`vka_draw.c:348`) | Yes | Yes | Yes | Yes | Yes | Yes | Yes |
| **`imagelessFramebuffer`** | Req for Classic RP (`vka_draw.c:350`) | Yes | Yes | Yes | Conditional (VK 1.2+) | Conditional | Often No (VK 1.1) | **No** |
| **Timeline Semaphores** | **Hard Req** (`vka_dev.c:299`) | Yes | Yes | Yes | Conditional (VK 1.2+) | Conditional | Often No | **No** |
| **`VK_KHR_push_descriptor`** | Optional for draws; **Req for GPU BCn/ASTC** | Yes (`32`) (**CONFIRMED**) | Yes | Usually Yes (`r40+`) | Varies by OEM | Varies by OEM | Often No | **No** |
| **`nullDescriptor` (`robustness2`)** | Fallback exists (except texel buf & LSFG) | **No** (**CONFIRMED**) | Usually No (`r49`) | No (`r44`), Yes on some `r49+`/PanVK | Usually No | No | No | No |
| **Buffer Device Address (`BDA`)** | Optional (`V.bda`) | Yes (**CONFIRMED**) | Yes | Yes | Conditional | Conditional | Rare | No |
| **Update-After-Bind (`V.uab`)** | Req for texture pool table (`vka_tex.c:4315`) | Yes (**CONFIRMED**) | Yes | Yes | Conditional (VK 1.2+) | Conditional | Rare | No |
| **Placed Maps / FD Alias** | Optional (`V.mali_staging` fallback) | **No** (**CONFIRMED**) | No (stock) | No (stock) | No (stock) | No (stock) | No (stock) | No |
| **`VK_EXT_external_memory_host`** | Probed (`vka_dev.c:486`) | **No** (`r49p1` **CONFIRMED**) | No (`r49`), Yes (`r54+`) | Yes on `r54p3` (Pixel 9) | No | No | No | No |
| **`HOST_CACHED` Memory Type** | Optional (`V.guest_type` / `M6G`) | Yes (`type 1: 0xb`) (**CONFIRMED**) | Yes | Yes | Usually Yes | Usually Yes | Varies | Varies |
| **`VK_EXT_memory_budget`** | Optional (`V.mem_budget`) | **No** (**CONFIRMED**) | Usually No (stock) | Usually No (stock) | No | No | No | No |
| **ASTC LDR** | Optional (`M9C`) | Yes (`4x4, 6x6, 8x8`) (**CONFIRMED**) | Yes | Yes | Yes | Yes | Yes | Yes |
| **Hardware BCn** | Emulated via CPU/GPU (`M9B`) | **No** (**CONFIRMED**) | No (stock) | No (stock) | No (stock) | No (stock) | No (stock) | No |
| **`shaderFloat16`** | Req for LSFG (`vka_framegen.c:84`) | Yes | Yes | Yes | Yes | Yes | Yes | Partial (`G76`+) |
| **Subgroup Size / Stages** | Adapted (`one-invocation` fallback) | `16`, Frag/CS only (no VS/GS) (**CONFIRMED**) | `16`, Frag/CS | `16`, Frag/CS | `16`, Frag/CS | `16` (Valhall) | `16` (Valhall) | `4` or `8` (Bifrost) |
| **Sparse Residency 2D** | Optional (`V.sparse_res`) | Check per device | Conditional | Conditional | Often No | No | No | No |

---

## 3. Realistic Minimum Supported Hardware & Driver Target

### 3.1 Current Hard Floor (M11 Baseline)
- **Minimum API**: Vulkan 1.3 (`timelineSemaphore` + `dynamicRendering` + `imagelessFramebuffer`).
- **Practical Hardware Floor Today**: **Valhall CSF (`Mali-G610 / G710 / G615 / G715 / G720 / G925`)** on Android 13/14+ stock drivers exposing Vulkan 1.3, plus late **Valhall JM (`Mali-G78 / G68`)** devices that received Vulkan 1.3 firmware updates.

### 3.2 Realistic Target Floor for Operation Legacy (M10B/M10C)
With targeted M10B/M10C fallbacks (removing the unused `dynamicRendering` hard gate when Classic RP runs, adding non-imageless `VkFramebuffer` cache, pooled descriptors for `vka_bc_gpu`/`vka_astc_gpu`, and `VkFence` fallback if `timelineSemaphore` is absent):
- **Recommended Minimum**: **Valhall Gen 1+ (`Mali-G57 / G77 / G68 / G78 / G610 / G710+`)** on **Vulkan 1.1+**, **6 GB+ RAM**, 64-bit ARM64.
- **Exploratory Only**: **Bifrost (`Mali-G76 / G52`)** — launch/menu feasible on Vulkan 1.1 if `VkRenderPass` + pooled descriptors are implemented, but severe bandwidth, `4/8`-wide subgroup, and RAM limitations make modern Switch 2 titles non-viable for full gameplay.
- **Out of Scope**: **Midgard (`Mali-T760 / T880`)** — lacks Vulkan 1.1+ features, FP16/compute throughput, and adequate RAM/bandwidth.
