# M7A Mali Feature Matrix

**Date**: 2026-12-01  
**Baseline**: `89d89b63` (`m7a-recovery-baseline`)  
**Target**: Upstream Peanuts Native 0.1.9 (`21d82420`)

Every validated MaliPeanutGPT feature from M4–M6G and `compatibility-lab` is inventoried below with its disposition for the `m7a-upstream-019-fullstack` integration.

| Feature / Milestone | Env / Flag | Baseline Implementation Files | Disposition for 0.1.9 | Regression Risk |
|---|---|---|---|---|
| **Mali Staging / Copy Mode (M4–M5)** | `DM_VK_MALI_STAGING` (auto-enabled on ARM Mali when `!placed && !fd_alias`) | `vka.h`, `vka_dev.c`, `vka_mem.c`, `vka_draw.c`, `vka_exec.c`, `vka_tex.c`, `vka_tbuf.c` | **Adapt to 0.1.9** — preserve `V.mali_staging`, shadow buffer `place()`, `vka_mali_sync_ro/to_gpu/from_gpu`, `vpool` resolution, and `!vka_tex_gw_since` guards. | **High** — `vka_tex.c` & `vka_pso.c` changed significantly in 0.1.9. |
| **Software BCn Decoder (M4)** | `mali_bc_dec` / `DM_VK_MALI_TEX_SHADOW_SYNC=1` | `vka_bc_dec.h`, `vka_bc_dec.cpp`, `dm/peanuts/third_party/bc_decoder/*`, `vka_tex.c`, `vka_exec.c`, `android/host/CMakeLists.txt` | **Preserved + Adapted** — keep `bc_decoder` in `CMakeLists.txt` and `upload_*` / `copy_bt` BCn decode hooks in `vka_tex.c` / `vka_exec.c`. | **Medium** — verify against 0.1.9 `vka_texcontent.h` / `vka_tex.c` changes. |
| **Narrow Integer RT & Format List (M4B)** | `VKFL_MAX = 8`, `vka_fmtlist.h` | `vka_fmtlist.h`, `vka_tex.c`, `vka_spvpatch.c`, `vka_shader.c` | **Preserved unchanged** — no conflicts in `vka_fmtlist.h` or `vka_spvpatch.*`; verify `vka_shader.c` hooks. | **Low** |
| **Depth Plane Copy & Color Draw (M4C)** | `T2T_DEPTH_PLANE`, `T2T_COLOR_DRAW` | `vka_t2tpath.h`, `vka_exec.c` | **Preserved + Adapted** — keep `vka_t2tpath.h` and `vka_exec.c` dispatch. | **Low** |
| **NaN-Scan Format-Alias Filter (M5C)** | `DM_VK_NANSCAN` | `vka_draw.c` | **Adapt to 0.1.9** — keep `R.cf[i]` float-format filter. | **Low** |
| **Video Decoder Init `0xff000000u` (M5C)** | N/A | `dm/host/hle_codec_video.c` | **Preserved unchanged** — no upstream 0.1.9 changes to `hle_codec_video.c`. | **Low** |
| **GPU-Auth Readback Opt (M6C/M6D)** | `DM_VK_MALI_READBACK_OPT=1` (default) | `vka_tex.c`, `vka_draw.c`, `vka_exec.c`, `vka_mem.c`, `hle_nvn.c`, `nvn_mtl.h` | **Adapt to 0.1.9** — preserve `mtl_pool_set_cpu_no_access`, `mali_gw_sync_spans_locked`, `DM_VK_MALI_FENCE_READBACK`, `DM_VK_MALI_BATCH_READBACK`. | **High** — must not break 0.1.9 `vka_tex.c` content tracking. |
| **Robust Buffer Access (M6D-V)** | `DM_VK_MALI_ROBUST_ACCESS=1` | `vka_dev.c`, `Prefs.java` | **Preserved + Adapted** — keep `f2.features.robustBufferAccess` enablement on Mali staging. | **Low** |
| **Dirty-Tracked RO Upload Opt (M6E)** | `DM_VK_MALI_UPLOAD_OPT=1` | `vka_mem.c`, `vka_draw.c`, `vka_tbuf.c`, `vka.h` | **Adapt to 0.1.9** — guard `vka_mali_upload_opt_on()` with `if (!V.mali_staging) return 0;` so PanVK/Adreno/Turnip are unaffected. | **Medium** |
| **TBDR Mid-Pass Split Avoidance (M6F)** | `DM_VK_MALI_ARCH_OPT=1` | `vka_exec.c`, `vka_mem.c`, `vka.h` | **Adapt to 0.1.9** — preserve `arch_opt` in `vka_exec.c` and `vka_mem.c`. | **Medium** |
| **HOST_CACHED Staging Path (M6B)** | `DM_VK_MALI_HOST_CACHED=0` (default 0) | `vka_mem.c` | **Preserved unchanged** — keep opt-in path. | **Low** |
| **FC27 `v589824` 60 FPS Unlock (M6G)** | `fps_target` / `GameSettings` | `dm/host/hle_fpslock.c`, `dm/gfx/nvn/hle_nvn.c` | **Preserved + Adapted** — preserve `e7dd1e26ca35d3bdacbe6aee17965760` lock entry in `hle_fpslock.c` and `m6g_smooth_*` telemetry in `hle_nvn.c`; integrate 0.1.9 `dm_thermal_capped()` and `dm_fps_cap_get()`. | **Low** |
| **Mali Readiness & Selftest** | `SelftestActivity`, `vka_readiness.c`, `vka_selftest.c` | `vka_readiness.c`, `vka_selftest.c`, `selftest/*`, `vka_selftest_rt_spv.h`, `SelftestActivity.java` | **Preserved + Adapted** — update `vka_readiness.c` to report `maliStaging=1` on both explicit env and Mali auto-detection. | **Low** |
| **Mali Backend Profile Selector** | `Prefs.maliBackend`, `GameSettings` | `Prefs.java`, `GameSettings.java` | **Adapt to 0.1.9** — merge into 0.1.9 `Prefs.java` / `GameSettings.java` UI without breaking new 0.1.9 settings. | **Medium** |
| **Compatibility Lab Loaders** | `ttdat.py`, `rdhs_shaders`, `fzlc_shaders`, `vbf.py` | `dm/gfx/tools/` | **Replaced by upstream 0.1.9** — upstream 0.1.9 already contains these exact features. | **Low** |
