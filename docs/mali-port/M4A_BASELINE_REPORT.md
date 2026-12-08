# Milestone 4A — Baseline Preservation & Validation Report

**Date**: 2026-11-26  
**Branch**: `mali-port-dev`  
**Checkpoint Commit**: `264e483` (`mali-port: checkpoint Milestones 2-3 + Phase 04 research before M4A`, on top of `3d42b0e`)  
**Target Device**: Xiaomi 15T Pro (MediaTek Dimensity 9400+, ARM Mali-G925, stock Vulkan driver `r49p1`)  
**Focus Title**: EA SPORTS FC 27 (`0100C49025D3E000`)

---

## 1. Baseline Preservation (Task 1)

All existing modifications, APKs, and research documentation from Milestones 2–3 and Phase 04 have been preserved cleanly without resetting, cleaning, deleting saves, or modifying upstream:

- **Git Checkpoint**: Commit `264e483` on branch `mali-port-dev` (20 files committed cleanly over `3d42b0e`). Working tree is clean prior to M4A documentation updates.
- **Preserved APKs in `.mali-dev/artifacts/`**:
  - `peanut-mali-gpt-0100C49025D3E000-baseline-3d42b0e-debug.apk` (17,063,894 bytes)
  - `peanut-mali-gpt-0100C49025D3E000-baseline-3d42b0e-dirty-debug.apk` (17,063,894 bytes)
  - `peanut-mali-gpt-0100C49025D3E000-milestone2-probe-3d42b0e-dirty-debug.apk` (30,403,826 bytes)
  - `peanut-mali-gpt-0100C49025D3E000-milestone3-sync-3d42b0e-dirty-debug.apk` (30,404,066 bytes)
  - `peanut-mali-gpt-0100C49025D3E000-milestone3-sync2-3d42b0e-dirty-debug.apk` (30,404,146 bytes, SHA-256 `6841A9B689101EAA222F37900760EE2FB79E7AD7D917401D9F9BBA7519E0A50A`)
- **Runtime Code Changes in M4A**: **None.** No files under `dm/gfx/vk_android/`, `dm/host/`, or `android/` were modified in Milestone 4A.

---

## 2. Validation of Phase 04 Research & A/B Switches (Task 2)

Every Peanuts function and environment switch referenced in [CROSS_PROJECT_RESEARCH.md](CROSS_PROJECT_RESEARCH.md) and the M4A A/B matrix has been verified in the current `264e483` checkout:

### 2.1 Environment Switches for A/B Diagnostics

| Variable | Verified File & Line(s) | Behavior in Current Source | Restart Required? |
|---|---|---|---|
| `DM_VK_CLASSIC_RP` | [vka_draw.c](../../dm/gfx/vk_android/vka_draw.c#L330-L331) (also `vka_draw.c:723`, `vka_pso.c:516`, `vka.h:97,614`) | `static int on = -1;` reads `getenv("DM_VK_CLASSIC_RP")`, enabled when `want && V.imageless`. `V.imageless` maps to `f12.imagelessFramebuffer` (core Vulkan 1.2, supported on Mali-G925). | **Yes** (`static` cached on first call) |
| `DM_VK_PSO_ASYNC` | [vka_pso.c](../../dm/gfx/vk_android/vka_pso.c#L1476-L1479), [vka_ctl.c](../../dm/gfx/vk_android/vka_ctl.c#L66) | `VKA_ENV("DM_VK_PSO_ASYNC", 0)` clamped to `[0, 4]`. Setting `0` disables background PSO worker threads and compiles pipelines synchronously on the frame path. | **Yes** (listed in `vka_ctl.c` restart-only table) |
| `DM_VK_WORKER` | [vka_worker.c](../../dm/gfx/vk_android/vka_worker.c#L55), [vka_ctl.c](../../dm/gfx/vk_android/vka_ctl.c#L64) | `g_on = !e || atoi(e)`. Setting `0` disables the async command replay worker and replays NVN commands inline on the submitting thread. | **Yes** (listed in `vka_ctl.c` restart-only table) |
| `DM_VK_ENC` | [vka_enc.c](../../dm/gfx/vk_android/vka_enc.c#L515), `vka.h:652` | `!VKA_ENV("DM_VK_ENC", 1)` bypasses encoder-thread recording and records Vulkan commands directly on the replay thread. | Live or Restart (restart recommended for clean A/B comparison) |

### 2.2 Key Peanuts Mechanisms Verified in Source

- **Sampler / Border Color Fallback**: `sampler_of()` at [vka_tex.c:3327](../../dm/gfx/vk_android/vka_tex.c#L3327) and `borderColor` handling at [vka_tex.c:3343](../../dm/gfx/vk_android/vka_tex.c#L3343).
- **Null Descriptor / Placeholder Resources**: `g_zero`, `g_sink`, `g_support` at [vka_draw.c:148-152](../../dm/gfx/vk_android/vka_draw.c#L148-L152); `placeholder()` at [vka_draw.c:176-179](../../dm/gfx/vk_android/vka_draw.c#L176-L179).
- **Block-Compressed Render Target (BCRT) Shadowing**: `bc[8]` state at [vka_draw.c:212](../../dm/gfx/vk_android/vka_draw.c#L212), `bcrt_attach()` at [vka_draw.c:495](../../dm/gfx/vk_android/vka_draw.c#L495), `bcrt_flush()` at [vka_draw.c:525](../../dm/gfx/vk_android/vka_draw.c#L525).
- **GMEM Map & Sink Pointer**: `gmem_map()` at [vka_draw.c:1362-1368](../../dm/gfx/vk_android/vka_draw.c#L1362-L1368), `vka_mem_sink()` at [vka_mem.c:1018](../../dm/gfx/vk_android/vka_mem.c#L1018).
- **Subgroup Single-Lane & Quad Shuffle Rewrites**: `single_lane()` / `vka_spv_subgroup_single()` at [vka_shader.c:368-377](../../dm/gfx/vk_android/vka_shader.c#L368-L377), `quad_shfl()` at [vka_shader.c:393-411](../../dm/gfx/vk_android/vka_shader.c#L393-L411), `vka_spv_fold_spec()` at [vka_shader.c:619-639](../../dm/gfx/vk_android/vka_shader.c#L619-L639).

### 2.3 Investigation of `dm/tools/tests/test_docs.py` Failure

Running `python -m unittest discover -s dm/tools/tests -p "test_docs.py" -v` runs **11 tests**: **10 pass**, **1 fails** (`test_relative_links_and_anchors_resolve` with **39 errors**).

**Root cause (not hidden or disabled)**: All 39 link errors are pre-existing upstream-to-fork documentation reorganization artifacts outside `docs/mali-port/`:
1. `docs/banana-native-README.md` (28 errors): Originally lived at repository root (`.github/README.md` or `README.md`) and still uses root-relative paths such as `docs/players/about.md`, `docs/guides/getting-started.md`, `dm/games/README.md#games`, `android/README.md`, `LICENSE`. Because the file now lives inside `docs/`, `test_docs.py` resolves them relative to `docs/` (e.g. `docs/docs/players/about.md`).
2. `docs/guides/README.md`, `docs/nxnative.md`, and `docs/players/{about,features,history,how-it-works,performance,videos}.md` (9 errors): Point to `../../.github/README.md` / `../.github/README.md`, which no longer exists after upstream's README was moved to `docs/banana-native-README.md`.
3. `docs/banana-native-README.github.md:105` and `docs/players/about.md:34` (2 errors): Reference `README.md#licence-and-credits`, a heading no longer present in `README.md`.

`docs/mali-port/` has **0** link or anchor errors.

---

## 3. Shader Library Audit (Task 3)

- **Expected by current APK / host**:
  - `DMSH_VK_CHAIN = "c679ddfbc5db"` ([dm/gfx/nvn/dmsh_chain_vk.h:4](../../dm/gfx/nvn/dmsh_chain_vk.h#L4))
  - `DMSH_VK_ABI = "3d4e8bb1e1e8"` ([dm/gfx/nvn/dmsh_chain_vk.h:5](../../dm/gfx/nvn/dmsh_chain_vk.h#L5))
- **Actual on phone in latest Milestone 3 log** (`0100C49025D3E000-20261126-144727.log:109-113`):
  - Loaded `v-e084efc69b46` (`7883 shaders, 9153 modules, 112.5 MB`, `ABI 3d4e8bb1e1e8`).
  - Host logged mismatch warning because `e084efc69b46 != c679ddfbc5db`, even though the `ABI` (`3d4e8bb1e1e8`) matched.
- **Why this matters**: An ABI match only guarantees the binary header/descriptor layout is readable; it does **not** guarantee identical SPIR-V codegen (`vk_android_spv.py` / `dmsh_xlate_bin`) between `e084efc69b46` and `c679ddfbc5db`.
- **Official Update Path** ([android/SHADERS.md](../../android/SHADERS.md)):
  - The game `.nup` (`EA SPORTS FC 27.nup`) and pack folder (`0100C49025D3E000-work/android-pack`) reside on the phone, not in `<REPO_ROOT>`.
  - Per `android/SHADERS.md` (*Delta updates* / *Play while it runs*), running the **in-app shader update** inside the Android launcher compiles/updates the `shaders/v-c679ddfbc5db` directory in-place inside the pack **without deleting `shaders/v-e084efc69b46`**, preserving the old library for rollback and A0 vs A1 comparison (backing up `v-e084efc69b46` beforehand is still recommended).

---

## 4. Next Step Gate

Proceed to manual phone execution of [M4A_AB_TEST_MATRIX.md](M4A_AB_TEST_MATRIX.md) (`A0` through `A5`). **Do not start Milestone 4B** until A0–A5 logs and screenshots are collected and analyzed.
