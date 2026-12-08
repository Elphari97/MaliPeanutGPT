# M11R — External Mali Architecture Research Report

**Research Date**: `2026-12-03`  
**MaliPeanutGPT Checkpoint**: Branch `m11-operation-hyrule`, Commit `af0b5b39` (Tag `m11b-bcrt-validated`, clean working tree)  
**Target Hardware**: Xiaomi 15T Pro (Dimensity 9400+, ARM Mali-G925-Immortalis MC12, Stock Vulkan `1.3.278` `v1.r49p1-03bet0`)  
**External Checkout Location**: `D:\mali-m11r-research\` (isolated outside `<REPO_ROOT>`)

---

## 1. Executive Summary

M11R investigated three external open-source Android/Mali projects to identify proven solutions for MaliPeanutGPT's active **M11 BOTW rendering blocker**, **Operation 4W** efficiency target, **LSFG frame generation**, and **multi-Mali driver compatibility**:

| Priority | Repository | Branch / Commit SHA | License | Scope |
|---|---|---|---|---|
| 1 | `mamcjr/BOTWRecompAndroid` | `main` / `f148bf57d87e4b691399c439107983f44be663e2` | **MIT** (LSFG subdir `GPL-3.0-or-later`) | Primary: BOTW correctness, Copy Mode, TBDR efficiency, LSFG |
| 2 | `mamcjr/TOTKDroid` | `main` / `a6a30458da0df048dbadca91caba64627f0e1257` | **MIT** (LSFG subdir `GPL-3.0-or-later`) | Secondary: Mali r42-r47 errata, TBDR opt, texture cache, AHB/host-import |
| 3 | `DEGROUCHO/xendroid-mali` | `main` / `79439d178f3de54bca601fb11c37334dde666b50` | **BSD-3-Clause** | Preliminary: Older Mali (`r44p1`) driver compatibility & RT-shortcut errata |

### Key Conclusions

1. **Highest-Priority BOTW Correctness Discovery (P0)**:
   - `BOTWRecompAndroid` (`runtime/nvn/vulkan/exec.c`, `begin_pass()` L2674–2687 & `draw_()` L8575; `docs/ANALISE-DRIVER-PADRAO-2026-10-21.md` L186–197) documented and fixed the exact symptom currently observed in MaliPeanutGPT (`M11A`/`M11B`): **Link and world geometry rendering as pitch-black silhouettes while blue fog, particles, depth, and HUD render normally**.
   - **Root Cause**: BOTW's G-buffer binds the **same image** to two color attachment slots in the same render pass (albedo `f0x38` in slots 1 & 2; normals `f0x25` in slots 3 & 4) while writing only one slot per pair via channel write mask (`f0f0f0ff`). On tile-based GPUs (Qualcomm stock & ARM Mali TBDR), each slot holds its own tile copy and both store back at pass end; the masked/unwritten slot stores stale/zero tile data last, erasing albedo and normals.
   - **Gap Verified in MaliPeanutGPT**: `dm/gfx/vk_android/vka_draw.c` (`rp_begin()`, L795–837) has **no duplicate `imageView` slot deduplication** (`pass_dup_null` equivalent).
2. **Additional BOTW Correctness Candidates (P1)**:
   - **Software linear filtering (`slin`)** (`BOTWRecompAndroid` commit `a106b0c`): Mali-G925 lacks `VK_FORMAT_FEATURE_SAMPLED_IMAGE_FILTER_LINEAR_BIT` on `R16G16B16A16_UNORM` (NVN `0x2a`); nearest fallback smears BOTW water clipmap heightfields.
   - **Non-BCn CPU-backed RT upload before `LOAD_OP_LOAD`** (`BOTWRecompAndroid` commit `7077d56`): M11B fixed this for `bcrt_attach`, but non-BCn CPU-backed write-back RTs still need verification.
3. **Areas Where MaliPeanutGPT Is Already Ahead or Equivalent**:
   - **Memory (`HOST_CACHED` + `DM_DIRTY_CHUNK=1`)**: MaliPeanutGPT's M8B-1e (`5.93 W`, `58.99 FPS`) already solves Copy Mode CPU->GPU sync overhead more cleanly than `BOTWRecompAndroid`'s `gcopy_mode` + `wt_frun` SIGSEGV tracker.
   - **Texture Pipeline (`M9B` GPU BCn + `M9C` GPU ASTC 4x4)**: MaliPeanutGPT is architecturally ahead of both `BOTWRecompAndroid` and `TOTKDroid` (which use CPU 4-thread BCn decode and only analytic BC1->ASTC 4x4).
   - **Already Present in MaliPeanutGPT**: Narrow 8/16-bit integer RT masking (`M4B`), host-signalled timeline probe (`vka_dev.c:586-634`), `ADPF` + `AWorkDuration` GPU reporting (`vka_perf.c`), `VK_EXT_vertex_input_dynamic_state`, depth feedback keep-pass (`vka_dloop.h`), narrow compute barriers (`vka_gbar.h`), and classic `VkRenderPass` (`DM_VK_CLASSIC_RP`).
4. **Frame Generation (P1, Deferred Post-M11C)**:
   - `MaliPeanutGPT` (`vka_framegen.c:85`) rejects LSFG when `!V.null_desc`. Both `BOTWRecompAndroid` (`e3ccd7a`) and `TOTKDroid` (`980eacd`) prove LSFG runs on Mali without `nullDescriptor` by binding a 1x1 `R16G16B16A16_SFLOAT` blank image (`c->blank`).
5. **Operation 4W Candidates (P2)**:
   - `nlclear` (`vkCmdClearAttachments` -> `LOAD_OP_CLEAR`), `depth_none_on` (read-only depth `STORE_OP_NONE`), `LARECOMP_DETACH` (undrawn color slot omission), `LARECOMP_BARRIER_FRAG` (fragment-only pass barriers), `O(1) views_forget`, `TexContentCache`, and pre-rotated swapchain (`TOTKDroid` `7fa2ed6`).

---

## 2. Repository Provenance & Licensing

| Repository | URL | Commit SHA | License | Third-Party Restrictions |
|---|---|---|---|---|
| `BOTWRecompAndroid` | `https://github.com/mamcjr/BOTWRecompAndroid` | `f148bf57d87e4b691399c439107983f44be663e2` | MIT | `runtime/nvn/vulkan/lsfg/` is `GPL-3.0-or-later`; `Lossless.dll` is user-supplied proprietary |
| `TOTKDroid` | `https://github.com/mamcjr/TOTKDroid` | `a6a30458da0df048dbadca91caba64627f0e1257` | MIT | `runtime/nvn/vulkan/lsfg/` is `GPL-3.0-or-later`; `Lossless.dll` is user-supplied proprietary |
| `xendroid-mali` | `https://github.com/DEGROUCHO/xendroid-mali` | `79439d178f3de54bca601fb11c37334dde666b50` | BSD-3-Clause | Standard attribution & no-endorsement clause; Xenia third-party deps keep own licenses |

*Note*: MaliPeanutGPT already ships `lsfg/` under `GPL-3.0-or-later` (`NX_LSFG=ON`, `ADR-002`). All MIT and BSD-3-Clause algorithmic patterns studied in M11R are license-compatible when properly attributed in `NOTICE`/docs.

---

## 3. Research Track Summaries

- **Track A (BOTW Correctness)**: See [M11R_BOTW_FIX_CANDIDATES.md](M11R_BOTW_FIX_CANDIDATES.md). Top candidate: `pass_dup_null` duplicate color-slot deduplication (`P0`).
- **Track B (Memory Architecture)**: MaliPeanutGPT's `DM_VK_MALI_HOST_CACHED=1` + `DM_DIRTY_CHUNK=1` already outperforms naive Copy Mode; `gcopy_back_changed` (8-byte CAS writeback, `97f14f2`) and `MADV_PAGEOUT` (`dec8130`) are documented as `P2`/`P3` candidates. `TOTKDroid` `host_import` (`9e4dc19`) is inapplicable to Mali-G925 `r49p1` (lacks `VK_EXT_external_memory_host`).
- **Track C (Texture Pipeline)**: MaliPeanutGPT's GPU BCn + GPU ASTC 4x4 pipeline is ahead of external projects. `O(1) views_forget` (`06be247`) and `TexContentCache` (`84feb47` + `6ac18c2`) are `P2` candidates for reducing CPU texture-prepare overhead.
- **Track D (Operation 4W)**: See [M11R_OPERATION_4W_CANDIDATES.md](M11R_OPERATION_4W_CANDIDATES.md).
- **Track E (Frame Generation)**: See [M11R_FRAMEGEN_RESEARCH.md](M11R_FRAMEGEN_RESEARCH.md).
- **Track F (Driver Compatibility)**: See [M11R_DRIVER_COMPATIBILITY_NOTES.md](M11R_DRIVER_COMPATIBILITY_NOTES.md).
