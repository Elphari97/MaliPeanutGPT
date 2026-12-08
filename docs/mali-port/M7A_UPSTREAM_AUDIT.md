# M7A Upstream Audit — Peanuts Native 0.1.7 → 0.1.9 (`v0.1.9-1`)

**Date**: 2026-12-01  
**Branch**: `m7a-upstream-019-fullstack` (clean restart from verified baseline `89d89b63` / `m7a-recovery-baseline`)  
**Common Ancestor (Upstream 0.1.7)**: `719d4f7b6ffdf7c5ecb6b7b4dc1d488411ea5b10`  
**Target Upstream (`v0.1.9-1`)**: `21d8242068b92d51f3ba070b62ce483049c0f91a`  
**Verified Mali Baseline**: `89d89b63ae395dd6c7026756c9035d98166a74cf` (`release/v0.4-preview` = `mali-m6g-verified` `e97d8bfa` + `compatibility-lab v0.1` `723fe0b3` + `v0.4-preview` `89d89b63`)

---

## 1. Scope Overview

Between `719d4f7b` (0.1.7) and `21d82420` (0.1.9), upstream changed 1,115 files (+702,339 / -1,573,758 lines across game profiles, tools, runtime, Android app, and tests).  
Between `719d4f7b` (0.1.7) and `89d89b63` (MaliPeanutGPT baseline), 41 core non-profile files were modified or added (+4,611 / -431 lines).  
**Only 23 files overlap** between the MaliPeanutGPT baseline and upstream 0.1.9.

### Lessons from Failed Previous M7A Attempt
- The previous `m7a-upstream-019` attempt built with `-PnxPackEngine=fake`, which produces a **simulated** on-device packer rather than a working native on-device packer (`libpython3.14.so`, `libnxpack.so`, `libzbicdec.so`, `libcra.so`, `libdmsh_xlate.so`, `libSPIRV-Tools-shared.so`).
- This clean restart integrates upstream 0.1.9 **incrementally by subsystem** with explicit verification checkpoints at each stage.

---

## 2. Subsystem Classification

| Subsystem | Upstream 0.1.9 Changes | Classification | Notes |
|---|---|---|---|
| **Build system & dependencies** | `android/app/build.gradle`, `android/app/gradle.properties`, `android/host/CMakeLists.txt`, `peanuts/scripts/prepare_pc_translator.py` | **Dependency / Build-system** | `NX_PROFILES` uses `String.join` (already adopted in `89d89b63`), `nxPackStage` requires native on-device libs (`libpython3.14.so`, `libnxpack.so`, `libzbicdec.so`, `libcra.so`, `libdmsh_xlate.so`, `libSPIRV-Tools-shared.so`). `CMakeLists.txt` adds `peanuts_rt` + must retain `bc_decoder` / `vka_bc_dec.cpp`. |
| **Game importer** | `dm/peanuts/import/` (`nx_nca.c`, `nximport.c`, `nximport_cli.c`, `CMakeLists.txt`, `tests/xci_test.c`, `nup_meta_test.c`, etc.) | **Game preparation (Safe upstream)** | Adds XCI/NCZ/NUP metadata fixes and tests. No Mali conflicts. |
| **Desktop & on-device preparation** | `scripts/pack_android.py`, `peanuts/scripts/peanuts_build.py`, `peanuts/scripts/incremental-check.py`, `peanuts/scripts/icons.py`, `android/ondevice/build.sh` | **Game preparation** | Adds incremental build checks, build queue, thermal-aware preparation, and `ShaderUpgrade`. |
| **Shader translator & Shader Update** | `dm/gfx/nvn/dmsh_chain.h`, `dmsh_chain_vk.h`, `dmsh_abi_vk.h`, `dm/gfx/tools/dmsh_chain.lock`, `dmsh_xlate_bin/Ryujinx.Graphics.Shader.dll`, `vk_android_build.py`, `vk_android_spv.py`, `vk_android_upgrade.py`, `vka_abi_compat.h` | **Shader compatibility** | `DMSH_CHAIN`, `DMSH_VK_CHAIN`, and `DMSH_VK_ABI` updated in 0.1.9. `vk_android_upgrade.py` handles shader update/upgrade checks. |
| **NVN front & command arena** | `dm/gfx/nvn/hle_nvn.c`, `nvn_cmdarena.h`, `nvn_dirty.c`, `nvn_obj.h`, `nvn_capture.c` | **Mali-sensitive / FC27-sensitive** | Adds `nvn_cmdarena.h` and thermal cap hooks. Must preserve `mtl_pool_set_cpu_no_access` and M6G `m6g_smooth_*` telemetry in `hle_nvn.c`. |
| **Vulkan backend (`dm/gfx/vk_android/`)** | `vka.h`, `vka_dev.c`, `vka_draw.c`, `vka_exec.c`, `vka_mem.c`, `vka_present.c`, `vka_pso.c`, `vka_shader.c`, `vka_tbuf.c`, `vka_tex.c`, `vka_perf.c`, `vka_framegen.c`, `vka_fg_pace.h`, `vka_present_crt.h`, `vka_texcontent.h`, `vka_treg.h` | **Mali-sensitive** | Major overlap (10 files). Upstream 0.1.9 adds texture content tracking (`vka_texcontent.h`), `vka_treg.h`, CRT filter (`vka_present_crt.h`), `vka_fg_pace.h`, `dm_thermal_now` / `vka_floor_period_ns`. Must carefully merge all M4–M6G Mali paths (`mali_staging`, `vpool`, `bc_dec`, `readback_opt`, `upload_opt`, `arch_opt`, `robust_access`). |
| **Host & FC27 60 FPS unlock** | `dm/host/hle_fpslock.c`, `dm/host/hle_codec_video.c` | **FC27-sensitive** | `hle_fpslock.c` adds `dm_thermal_capped()` and `dm_fps_cap_get()`; must preserve FC27 `v589824` (`e7dd1e26ca35d3bdacbe6aee17965760`) entry. `hle_codec_video.c` preserves `0xff000000u` video init. |
| **Game profiles** | `dm/games/`, `peanuts/games.json`, `peanuts/games.tsv`, `peanuts/release-titles.txt` | **Safe upstream / FC27-sensitive** | FC27 (`0100C49025D3E000`) `game.tsv` is identical between `89d89b63` and `21d82420`. `vk_prewarm.bin` in `89d89b63` vs `21d82420` must be checked. |
| **Android frontend** | `android/app/src/main/java/dev/nxnative/android/*`, `android/app/src/main/res/*`, `android/app/src/peanuts/*`, `android/app/src/jvmtest/*` | **Game preparation / Mali-sensitive** | Adds Smooth Experience, Developer View, BuildQueue, ShaderUpgrade, KnownDrivers, InGamePanel, UserSaves. Must preserve MaliPeanutGPT branding (`dev.nxnative.peanutmali.m7a` for M7A test APK), `Prefs.maliBackend`, `GameSettings` Mali backend selector, `SelftestActivity`. |
| **Compatibility Lab tools** | `dm/gfx/tools/shader_split.py`, `ttdat.py`, `vbf.py` | **Obsolete local workaround (upstreamed)** | `compatibility-lab v0.1` (`723fe0b3`) backported `ttdat.py`, `rdhs_shaders`/`fzlc_shaders`, and `vbf.py` LZ4 from upstream. Upstream 0.1.9 already includes them. |

---

## 3. Overlap File Matrix (23 Files)

1. `android/app/build.gradle`
2. `android/app/gradle.properties`
3. `android/app/src/main/java/dev/nxnative/android/GameActivity.java`
4. `android/app/src/main/java/dev/nxnative/android/GameSettings.java`
5. `android/app/src/main/java/dev/nxnative/android/Prefs.java`
6. `android/host/CMakeLists.txt`
7. `dm/gfx/nvn/hle_nvn.c`
8. `dm/gfx/tools/shader_split.py`
9. `dm/gfx/tools/ttdat.py`
10. `dm/gfx/tools/vbf.py`
11. `dm/gfx/vk_android/vka.h`
12. `dm/gfx/vk_android/vka_dev.c`
13. `dm/gfx/vk_android/vka_draw.c`
14. `dm/gfx/vk_android/vka_exec.c`
15. `dm/gfx/vk_android/vka_mem.c`
16. `dm/gfx/vk_android/vka_present.c`
17. `dm/gfx/vk_android/vka_pso.c`
18. `dm/gfx/vk_android/vka_shader.c`
19. `dm/gfx/vk_android/vka_tbuf.c`
20. `dm/gfx/vk_android/vka_tex.c`
21. `dm/host/hle_fpslock.c`
22. `dm/tools/tests/test_android_games.py`
23. `peanuts/release-titles.txt`
