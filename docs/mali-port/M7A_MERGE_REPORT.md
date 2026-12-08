# M7A Merge Report — Clean Incremental Integration of Peanuts Native 0.1.9

**Date**: 2026-12-01  
**Branch**: `m7a-upstream-019-fullstack`  
**Base**: `89d89b63` (`m7a-recovery-baseline` / `release/v0.4-preview`)  
**Upstream Target**: `21d82420` (`v0.1.9-1`)  
**Common Ancestor**: `719d4f7b` (Peanuts Native 0.1.7)

---

## 1. Integration Strategy

Instead of a bulk merge or reusing any code from the failed `m7a-upstream-019` branch, upstream `v0.1.9-1` (`21d82420`) was integrated **incrementally across 8 checkpoints**:

1. **Audit**: Diffed `719d4f7b..21d82420` and `719d4f7b..89d89b63` (`M7A_UPSTREAM_AUDIT.md`, `M7A_MALI_FEATURE_MATRIX.md`).
2. **Build system & importer**: Integrated `dm/third_party/`, `dm/peanuts/`, `android/ondevice/`, `dm/games/`, `peanuts/`, `android/app/gradle.properties`, and `android/host/CMakeLists.txt` (preserving `bc_decoder` / `vka_bc_dec.cpp` and FC27 `vk_prewarm.bin`). Verified with `test_android_games.py` (3/3 passed).
3. **Preparation pipeline**: Integrated `dm/tools/` and `scripts/pack_android.py`.
4. **Shader translator & Shader Update**: Integrated `dm/gfx/tools/` (including `dmsh_xlate_bin`, `dmsh_chain.lock`, `vk_android_upgrade.py`) and chain headers (`dmsh_chain.h`, `dmsh_chain_vk.h`, `dmsh_abi_vk.h`, `vka_abi_compat.h`). Verified with `dmsh_chain.py --check` and `test_vk_android_abi.py`.
5. **Native runtime & Vulkan backend**: Integrated `dm/host/`, `dm/gfx/nvn/`, `dm/gfx/tex/`, and `dm/gfx/vk_android/` (preserving `hle_codec_video.c`, `nvn_mtl.h` `mtl_pool_set_cpu_no_access`, `hle_nvn.c` M6G telemetry, and all M4–M6G `vk_android` Mali paths). Removed 10 obsolete host/test files deleted in 0.1.9 (`dkb_wide.c`, `mkw_wide.c`, `mtf_size.c`, `oot_wide.c`, `pkp_aspect.c`, and `t_*.c`). Verified by compiling `libnxhost.so` for FC27 (`0100C49025D3E000`) with NDK `28.2.13676358`.
6. **FC27 60 FPS unlock**: Restored `e7dd1e26ca35d3bdacbe6aee17965760` (`v589824` / `1.8e.50bc`) frame regulator entry in `dm/host/hle_fpslock.c` alongside 0.1.9 `dm_thermal_capped()` and `dm_fps_cap_get()`. Verified incremental `libnxhost.so` build.
7. **Android frontend & APK packaging**: Integrated `android/app/` (120+ Java files, resources, `peanuts/` overlay, `jvmtest/`) and resolved 3-way merges in `build.gradle` and `GameActivity.java`. Built `MaliPeanutGPT-M7A-019-FullStack-debug.apk` (`dev.nxnative.peanutmali.m7a.fullstack`).

---

## 2. Conflict Resolution Summary

| File | Conflicts | Resolution |
|---|---|---|
| `dm/gfx/vk_android/vka.h` | 1 | Kept both Mali `vka_tex_gw_*` / `vka_mali_*` declarations and 0.1.9 `vka_tex_gw_part()`. |
| `dm/gfx/vk_android/vka_draw.c` | 1 | Kept `vka_m5c_step_end(g_cb, 0)` followed by 0.1.9 stage-scoped `vka_barrier_stages(...)`. |
| `dm/gfx/vk_android/vka_tex.c` | 3 | Merged `mali_synced` + `queued` in `gw_t`; kept `redo_add_locked` + 0.1.9 `vka_tex_b2t_mirror`; combined `im->mali_bc_dec` with `im->par` and bounds checks in region-write fallback. |
| `android/app/build.gradle` | 2 | Added `-PnxFullPackageId` support (defaulting to `dev.nxnative.peanutmali.gpt` / `dev.nxnative.peanutmali.$nxAppId`) while keeping 0.1.9 `minSdk nxMinSdk` (31) and `NX_PROFILES` `String.join` comment. |
| `android/app/src/main/java/dev/nxnative/android/GameActivity.java` | 1 | Preserved `Prefs.maliBackendEnv(...)` injection and adopted 0.1.9 removal of `Prefs.xboxButtons` (keeping Advanced switches). |
| `dm/gfx/vk_android/vka_mem.c` | 0 (semantic) | Added `if (!V.mali_staging) return 0;` guard to `vka_mali_upload_opt_on()` so PanVK/Adreno/Turnip never activate shadow upload opt. |
| `dm/gfx/vk_android/vka_readiness.c` | 0 (semantic) | Updated `memory.maliStaging` probe to reflect ARM Mali auto-detection (`!placed_ok && !fd_alias && drv_id == VK_DRIVER_ID_ARM_PROPRIETARY`) in addition to `DM_VK_MALI_STAGING`. |
