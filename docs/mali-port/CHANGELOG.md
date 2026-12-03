# Changelog (Mali-G925 Port)

## `m9c-dpp-validated` — M9C-D++ ASTC Correctness, Alias Stack Fix & Full-Match Validation
- **ASTC Correctness & GPU-Preserving Demotion (`vka_tex.c`, `vka_exec.c`, `vka_astc_gpu.c/.h`)**: Fixed `view_of()` BCn view format selection for `mali_astc_out` images (root-cause fix replacing `image_view()` remap), added `vka_astc_gpu_decode_2d()` (`k_astc_sample_test_spv` via `ASTC_4x4_UNORM_BLOCK` view) so `vka_tex_demote_astc_locked()` preserves GPU-written content and runs `upload()` with Mali staging sync when uninitialized, handled both ASTC src and dst in `copy_t2t`, and routed `copy_bt` and `bc_sync_flush_locked` fallbacks through `vka_tex_demote_astc()`.
- **Memory & Telemetry Fixes (`vka_tex.c`)**: Fixed `g_img_bytes` double-count, removed duplicate `vka_bc_prof_mem_delta()`, fixed `g_m9c_fb` double-counting, and added `dem=` + `alloc_bytes`/`uncomp_bytes` demotion accounting.
- **Alias Regression Fix (`vka_tex.c`)**: Bisected `v0.7-alias-testing` (`06454afb`) vs `M9C-D++` and isolated uninitialized `bc_alias_reg_t inline_reg[64]` stack memory in `mali_bc_alias_ordered_locked()` (`memset(inline_reg, 0, sizeof inline_reg)`).
- **Device Validation (`0.8-m9c-dpp-test`, `BD454A87...`, `153/153`, Xiaomi 15T Pro)**: Alias `gpu`/`cpu`/`auto`/`off` all **7/7 PASS**, ASTC selftest **21/21 PASS** (`fails=0`). Full FC27 match (`670.4s`, `37,369+` frames, `1.0x`, `GPU BCn`, `Alias OFF`, `TEX_OUTPUT=1`, unplugged): **`58.48 FPS`** gameplay (`12.50 ms` GPU p50), **`5.65 W`** gameplay (`5.64 W` session), `35.3 -> 39.6°C`, `elig=2299 inel=3799 transcodes=5658 dem=4 saved=248.48MB`, `16` baseline `[RED]`s (**0** ASTC `[RED]`s), `0` crashes. `DM_VK_MALI_TEX_OUTPUT=0` remains default.

## `m9c-d-extended-validated` — M9C-D+ Extended ASTC 4x4 Validation
- **Regression & Decoder Matrix**: Verified `Legacy OFF` (`7/7 PASS`), `Alias ON` (`6/7 PASS`, pre-existing `4488x4488` `FAIL`), and `ASTC 4x4` across `CPU` (`1,332` calls), `GPU` (`1,332` calls), and `Auto` (`1,006 CPU + 326 GPU`) with `0` fallbacks.
- **FC27 60-Min In-Game A/B (`045825` vs `051141`, [M9C_D_EXTENDED_VALIDATION_REPORT.md](M9C_D_EXTENDED_VALIDATION_REPORT.md))**: Peak BCn VRAM `-266.9 MB` (`-18.6%`), process footprint `-358 MiB` (`-9.5%`), `267.70 MB` saved on `1,771` dense textures (`4,378` sparse excluded), neutral FPS (`58.55` vs `58.59 FPS`), `5.25 W` (`34.4->38.4°C`) vs `5.51 W` (`37.2->40.9°C`), `0` crashes, and 3 `[RED]` ASTC view/`copy_t2t` edge cases logged for `M9C-E`.

## `m9c-d-astc4x4-smoke-validated` — M9C-D Experimental ASTC 4x4 Runtime Integration (Gate 3)
- **Experimental ASTC 4x4 Pipeline (`vka_tex.c`, `vka_exec.c`, `vka.h`, `DM_VK_MALI_TEX_OUTPUT=0` default)**: Integrated `vka_astc_encode_and_copy()` into `upload_()` and `copy_bt()`, preserving `CPU/GPU/Auto` BCn decoder independence, zero CPU readback on GPU decode, `srgb_twin()`/`raw_unorm_twin()` ASTC support, and `M9C-B` eligibility exclusions.
- **Legacy Alias OFF Correctness Fix (`vka_tex.c` `mali_bc_alias_sync_locked`)**: Switched readback from separate `vcap_cb_begin()` to in-order `cb` + `vka_rp_bc_alias_readback(cb)` with `<= 16 MiB` row-band chunking and `vka_bc_decode_alias()` (**7/7 PASS** on `DM_VK_BC_ALIAS_TEST=1` with `DM_VK_MALI_BC_ALIAS=0`).
- **Instrumentation & Smoke Validation (`M9C-D astc_prof`, `0.8-m9c-d-test`, `FE5DE197...`, `153/153`)**: FC27 smoke test on Xiaomi 15T Pro reduced peak BCn VRAM by **`-73.6%`** (`286.7 -> 75.6 MB`), `1,467` ASTC transcodes (`169.39 MB` saved, `3.79 ms` CPU rec, `0` fallbacks, `60.01 FPS`, `0` crashes).

## `m9c-c-astc4x4-validated` — M9C-C Standalone GPU ASTC 4x4 Encoder (Gate 2)
- **Portable ASTC 4x4 Compute Shader (`dm/gfx/vk_android/astc_spv/astc_4x4.comp`, `astc_4x4_spv.h`)**: Adapted Lee Gao's MIT `bcn_layer` v3 AABB + `QUANT_16` + BISE trit packing to portable GLSL 450 (`OpCapability Shader` only) with non-4-aligned edge clamping and `src_stride_px` support (`glslc` + `spirv-opt` + `spirv-val` verified).
- **Standalone Encoder & Hardware/Software Selftest (`vka_astc_gpu.c/.h`, `astc_ref_dec.c/.h`, `astc_sample_test.comp`, `DM_VK_ASTC_TEST=1`)**: Added `vka_astc_gpu_encode_4x4()` and `vka_astc_gpu_selftest()` verifying independent software ASTC decode (`astc_decode_ldr`), Mali hardware ASTC TMU sampling (`texelFetch`), and GPU timestamp benchmarks (`64x64..4096x4096`).
- **Device Verification (`Xiaomi 15T Pro / Mali-G925`, `0100C49025D3E000-20261202-232115.log`)**: **20/20 PASS** (`fails=0`, `0` invalid blocks, `hwDiff <= 1`), `64x64` `0.068 ms` (`231.3 MB/s`) up to `4096x4096` `6.095 ms` (`10,501.0 MB/s`). `DM_VK_MALI_TEX_OUTPUT=0` leaves production texture paths unchanged.

## `0.7-alias-testing` — M9B-4 Internal Release: Alias Testing (`v0.7-alias-testing`)
- **Per-Game Settings UI (`Prefs.java`, `GameSettings.java`, `GameActivity.java`)**: Added **BCn Alias (Experimental)** (`OFF (Default)` -> `DM_VK_MALI_BC_ALIAS=0`, `ON` -> `DM_VK_MALI_BC_ALIAS=1`) immediately below **BCn Decoder**, preserving decoder independence and `env.txt` override priority.
- **Internal APK & Upload**: Built `MaliPeanutGPT-0.7 - Alias Testing.apk` (`dev.nxnative.peanutmali.m7a.fullstack`, `114,917,497` B, SHA-256 `A193AD9DA002170B71F939B4CAE28D51DDC41B558E7AC921B66E0557C8B42743`, `153/153` profiles/seeds, `verify_apk.py PASS`), uploaded to Google Drive `debug` (`1zsmoad4Z5F0egfI5EcZ3kKuW7L0jBzNI`).

## `0.7-m9b4-gemini-rc1` — M9B-4 Operation Alias: GPU BCn Alias Synchronization (`m9b4-gemini-validated`)
- **Ordered GPU/CPU/Auto Alias Sync (`vka_tex.c`, `vka_bc_alias.h`, `vka_bc_dec.cpp`, `vka_exec.c`, `vka_draw.c`)**: Added `mali_bc_alias_ordered_locked()` behind `DM_VK_MALI_BC_ALIAS=0` (default OFF) with `vka_bc_alias_clip()` dirty-rect geometry, `vka_bc_gpu_dispatch()` batching, WAW overlap barriers, explicit `TRANSFER_WRITE -> HOST_READ` fallback (`vka_rp_bc_alias_readback`), and bindless pool matching.
- **Mali Texture-Cache Aliasing Guard (`vka_tex.c`)**: Added `nvn_bc_unorm_key()` to `same_shape()` preventing cross-format reuse (`BC3` vs `BC7` over shared guest memory).
- **Verification (`0.7-m9b4-gemini-rc1`, `49028D6D...`, `153/153` profiles)**: GPU, CPU (`DM_VK_BAR_SCOPED=0`), and Auto (`min_px=65536`) selftests all **7/7 PASS** (`failures=0`); FC27 Alias OFF/ON (`57.56 -> 57.85 FPS`, `5.78 -> 5.79 W`, `0` regressions).

## `0.7-m9u-0110` — M9U Upstream Peanuts Native `v0.1.10-1` Integration (`m9u-0110-validated`)
- **Full Upstream `v0.1.10-1` (`ee7947e0`)**: Integrated all `153/153` game profiles/seeds, `NspDirect` stage 2, `vka_ub_defer.h`, `gwf` bloom filter, `zrt_attach`, `vka_imgdecl.h`, `vka_sparse_plain.h`, `bc_sync_flush_locked()` dirty-rect BC alias sync, `PN_LOCK_SPIN` (off by default), and rebuilt native packer libraries (`libdmsh_spvn.so`, `libdmsh_rwspin.so`, `libunoodle.so`, `DMSH_VK_CHAIN` `67daf7a35f16`).
- **Mali & M9B-3 Preservation**: Preserved all M5–M8B Mali optimizations, `Experimental Mali Support` dialog, `CPU/GPU/Auto` BCn decoder, `upload_()` / `upload_sparse_parts()` / `copy_bt()` GPU BCn, and M9B-3 global `VkMemoryBarrier`.
- **Verified Full Match (`593.1s`, `GPU` mode, `1.0x`, `Balanced`, unplugged, `153/153` profiles)**: `58.95 FPS` gameplay (`46.84` 1% low), `56.02 FPS` session (`p99` `32.53 ms`), GPU busy `11.95 ms` p50, `5.93 W` (`100.6 mJ/frame`), `39,288` GPU BCn calls (`362.6 ms` `gpu_rec`, `0` fallbacks), `0` crashes.

## `0.6-m8b-final` — M8B Final Mali GPU Bandwidth & Barrier Optimization (`DM_VK_MALI_BAR_OPT=1`, `DM_VK_MALI_TBDR_OPT=1`)
- **Barrier Deduplication & Scoping (`vka_exec.c`, `vka_draw.c`, `DM_VK_MALI_BAR_OPT=1`)**: Eliminated redundant post-pass `OP_BARRIER` full barriers (`bar_dedup = 90,914`), scoped transfer post-barriers (`OP_CLEAR_BUF`, `OP_COPY_B2B`, `copy_bt`, `copy_t2t`) to `VK_PIPELINE_STAGE_TRANSFER_BIT -> ALL_COMMANDS`, and omitted spurious `COLOR_ATTACHMENT_OUTPUT` stages on depth-only pass ends.
- **TBDR Clear-Ahead `STORE_OP_DONT_CARE` (`vka_exec.c`, `vka_draw.c`, `DM_VK_MALI_TBDR_OPT=1`)**: Added bounded lookahead to mark attachments `STORE_OP_DONT_CARE` when whole-target cleared immediately after a dynamic pass (`0` hits on FC27, zero regressions).
- **Verified Full Match (`560s`, Native `1.0x`, `Balanced`, `35.7°C` start, `87/87` profiles)**: Full barriers/frame **`34 -> 12` (`-64.7%`)**, GPU busy `p50` `12.58 -> 12.31 ms`, GPU busy `p95` **`18.47 -> 15.26 ms` (`-17.4%`)**, gameplay FPS **`58.30 -> 58.72`** (`1% low` `42.1 -> 43.5`), all-run FPS `55.18 -> 56.54`, `5.95 W` (`101.3 mJ/frame`), peak battery temp `42.2 -> 41.7°C`, `0` crashes.

## `0.6-m8b-1e` — M8B-1e Memory Traffic & Readback Optimization (`DM_DIRTY_CHUNK=1` + `M6G HOST_CACHED=1`)
- **64-Page Chunk Dirty Summary (`nvn_dirty.c`, `DM_DIRTY_CHUNK=1`)**: Added per-64-page `cgen` array on `range_t` for O(1) clean-chunk skips inside large shared pools (`app_pool`), cutting `dirty_scan` `scan_only` by `-40.0%` (`1,009.8 -> 606.4 ms / 1k prepares`).
- **M6G `HOST_CACHED` Default (`Prefs.java`)**: Enabled `DM_VK_MALI_HOST_CACHED=1` for `MALI_BACKEND_M6G` (leaving `FlowState` / `Basic Mali` at `0`), cutting full-match (`595s`) `gw_sync` by **`-90.4%`** (`38.7s -> 3.7s`), `gw_up` by **`-89.7%`** (`22.6s -> 2.3s`), `bytes_to_gpu` by **`-50.4%`**, `bytes_from_gpu` by **`-67.8%`**, CPU `recording` p50 to **`13.90 ms`**, and achieving **`58.99 FPS`** (`46.1` 1% low, **`5.93 W`**, **`100.5 mJ/frame`**, `0` crashes).

## `0.6-m8b-1d` — M8B-1d Dirty Scan & GPU-Write Sync Optimization (`DM_VK_MALI_PREP_OPT=1`)
- **`nvn_dirty.c` `max_gen` + `vka_tex.c` `DM_VK_MALI_PREP_OPT=1`**: Added per-`range_t` atomic `max_gen` early exit in `nvn_dirty_since_span()` / `nvn_dirty_bounds_since()`, skipped redundant `vka_mali_sync_to_gpu()` / `mprotect` in `from_gw` row-slice uploads, and filtered non-tracked static images before `img_pool_dead()` in `dirty_scan`.
- **Verified Full Match (`705s`, Native `1.0x`, `Balanced`, `87/87` profiles)**: `dirty_scan` `-8.8%` per 1k prepares (`1,435 -> 1,309 ms`), gameplay power **`6.36 -> 6.01 W`** (`5.73 W` session, **`104.9 mJ/frame`**), `57.27 FPS` (`46.7` 1% low, `15.80 ms` rec p50, `0` crashes).

## `0.6-m8b-1c` — M8B-1c Row-Slice Pending GPU-Write Upload (`DM_VK_MALI_GW_ROW_OPT2=1`)
- **Row-Slice `gw_content_slice()` (`vka_tex.c`, `vka_ctl.c`, `docs/env_switches.tsv`)**: Added `DM_VK_MALI_GW_ROW_OPT2=1` (default `1` when `V.mali_staging` and `DM_VK_MALI_GW_ROW_OPT` are active) so partial row uploads proceed even when pending `g_gw` writes exist in the same buffer/row span, plus per-reason miss counters (`op`, `kn`, `seq`, `full`, `oth`) in `M5C texprof`.
- **Verified Full Match (`595s`, Native `1.0x`, `Balanced`, `87/87` profiles)**: `gw_row_opt` hits `90,545` (`81,425` `opt2`, `573.8 GB` saved), `gw_up` `-75.5%` (`79.0s -> 19.4s`), CPU `recording` p50 `17.40 -> 15.40 ms`, sustained FPS **`54.74 -> 58.18 FPS`** (`46.5` 1% low, `6.36 W`, `0` crashes).

## `0.6-m8b-2b` — M8B-2b Stage Writes Optimization (`DM_VK_MALI_SW_CACHE=1`)
- **Submission-Scoped Buffer Descriptor Cache (`vka_draw.c`, `vka_tex.c`, `vka_mem.c`, `vka.h`, `vka_ctl.c`, `docs/env_switches.tsv`)**: Added `DM_VK_MALI_SW_CACHE=1` (default `1` on `V.mali_staging`) caching `ubo_desc()` and `ssbo_desc()` results per submission keyed by `(addr, size, storage, sub, gw_epoch, iv_gen, seg_gen, ub_seq)` while preserving `vka_tex_gw_opaque()` on `DMSH_VK_BF_RW` SSBOs.
- **Verified on Xiaomi 15T Pro (`1.0x`, `87/87` profiles)**: `sw_cache 65%` hit (`806,218/1,246,188`), `stage_writes` reduced `6.05 -> 4.64 us/draw` (`-23.3%`), `draw path` reduced `14.78 -> 12.26 us/draw` (`-17.1%`), `59.10 FPS` avg (`47.3` 1% low), `6.57 W`, `0` crashes.

## `0.6-m8b-0b3r` — M8B-0B3R Full Game Profile Restoration & Build Safeguards
- **Full-Profile Safeguards (`android/app/build.gradle`, `scripts/mali_build.ps1`, `dm/tools/verify_apk.py`, `GameActivity.java`)**: Closed the loophole where builds without `-PnxApp=peanuts` defaulted `nxGenericHost` to `false` and skipped the `peanuts/release-titles.txt` inventory check. Full-profile generic-host builds (`87/87` `.profile.bin` + `.seed`, `libnxhost.so`, native packer) are now enforced by default; single-game dev builds require explicit `-PnxDevSingleGame=true` / `-SingleGameDev` and archive separately. Added `dm/tools/verify_apk.py` and `BuildConfig.NX_PROFILE_COUNT` / `NX_MILESTONE` startup logging.
- **Verified APK**: `MaliPeanutGPT-0.6-m8b-0b3r-debug.apk` (`94,793,798` B, SHA-256 `26851A1D...`, `87/87` profiles, `libnxhost.so`, native packer) installed on Xiaomi 15T Pro (`dev.nxnative.peanutmali.m7a.fullstack`).

## `0.6-m8b-0b3` — M8B-0B3 Compute/Fragment-Aware Resolution Scaling
- **Fragment-Aware Scaled `STORAGE_IMAGE` (`vka_draw.c`, `vka_tex.c`, `vka.h`, `DM_VK_MALI_RS_COMPUTE=1`)**: Identified Fragment Shader `b21cec9dae1e20f8` (`OpImageWrite` at `gl_FragCoord.xy`) as the root cause of `serial 525` (`f1163`) and `serial 7437` (`f3455`) `RS_WHY_STORAGE` downgrades. Added `rs_fs_storage_ok()` and `vka_tex_rs_storage_keep()` so compatible Fragment Shader storage bindings upgrade in place at the scaled framebuffer dimensions (`960x540` at `0.75x`, `640x360` at `0.5x`) while preserving `RS_WHY_STORAGE` fallback for compute/unscaled passes.
- **Verified `1.0x / 0.75x / 0.5x` on FC27**: `14.0–14.2 / 19` passes scaled (`0.0` forced 1x, `0` pass-mix drops), `67.7%` (`0.75x`) / `44.7%` (`0.5x`) pixel area, GPU p95 reduced from `18.35 ms` to `15.79 ms` (`0.75x`) / `14.22 ms` (`0.5x`), GPU p50 `9.81–10.74 ms` (cold `0.5x`) / `11.41 ms` (warm `39.2°C`), `6.24 W` (`0.5x`), `0` crashes, `M8B-1b` and `M8B-2` preserved.

## `0.6-m8b-0b2c` — M8B-0B2 Resolution Scale Recovery (`m8b-0b2c`)
- **Deferred Heuristic `rt_storage` (`vka_tex.c:604`, `DM_VK_MALI_RS_RECOVER=1`)**: Stopped pre-attaching `VK_IMAGE_USAGE_STORAGE_BIT` to `>=960x540` render targets lacking `NVN_TEXTURE_FLAGS_IMAGE` when `DM_RES_SCALE` is active, letting `img_storage_upgrade()` handle real storage binds lazily.
- **Tentative `NVN_TEXTURE_FLAGS_IMAGE` Scaling (`vka_tex.c:682`, `vka_resscale.inc:67`)**: Strips `STORAGE_BIT` on scaled images (`g_rswant`) and relies on `RS_WHY_STORAGE` fallback only for genuine compute storage targets.
- **`rs_fetch_fix` Scale-Up (`vka_draw.c:1968`)**: Scales compatible unscaled 2D fetch inputs before triggering `RS_WHY_FETCH_MIX`, eliminating `1280x720` fetch-mix downgrades (`shader 39bdc5e3e01d0de5`).
- **Extended `res-diag:` (`vka_resscale.inc:179`)**: Reports `scaled_passes`, `unscaled_passes`, `forced_1x_passes`, `scaled_rt`, `deny_entries`, and `pixel_area_pct`.

## `0.6-m8b-1b` — M8B-1/2 Operation Efficiency (`m8b-integrated-v1`)
- **M8B-1 / 1b (`DM_VK_MALI_GW_ROW_OPT=1`, `vka_tex.c`)**: Added row-range GPU-write re-upload fast path with row-scoped pending checks (`420` hits saving `3,177.3 MB` in ~2 min at `7,500` prepares).
- **M8B-2 (`DM_VK_PUSH_DELTA=1`, `vka_draw.c`)**: Enabled incremental push descriptor updates on `V.mali_staging` (`21–25%` descriptors written, reducing gameplay discharge power from `7.01 W` to **`6.48 W`**, peak **`7.86 W`**, `0` crashes).
- **M8B-3..6 Audits (`M8B_OPTIMIZATION_REPORT.md`, `M8B_BENCHMARK_REPORT.md`)**: Verified `DM_VK_BAR_KEEP=1` (`13/16` kept), `DM_VK_PASS_KEEP=1`, `DM_VK_ENC_BATCH=4096` (`2–3` real `vkQueueSubmit`/frame).

## `0.6-m8b-diag1` — M8B-0A..0D Diagnostic Baseline (`m8b-diag1`)
- **M8B-0A Power Monitoring & Watt Overlay (`PowerMonitor.java`, `Overlay.java`, `Hud.java`, `HudSettings.java`)**: Added 1 Hz non-root `BatteryManager` discharge power telemetry (OEM validation, charging vs discharging separation, rolling 5s/30s/session/peak W, timestamp-integrated `Wh` and `mJ/frame`, CSV session log) and in-app `Compact (Watt)` / `Full (Detailed)` overlay modes.
- **M8B-0B Resolution Scale Diagnostics (`vka_resscale.inc`, `GameActivity.java`)**: Added `res-diag:` logging (`requested_scale`, `effective_scale`, extents, scaled/excluded RT counts, `reason_for_scale_override`) and traced why Frostbite storage/fetch-mix passes can lock `g_rs_deny` shapes at `1x`.
- **M8B-0C CPU Affinity Controls (`nxlaunch.c`, `Native.java`, `CpuAffinity.java`, `GameSettings.java`)**: Added runtime `/sys/devices/system/cpu/` + `sched_getaffinity` topology discovery (no hardcoded IDs), per-game `Auto` / `Performance` / `Balanced` / `Efficiency` / `Custom cores...` UI, and safe fallback to `Auto`.
- **M8B-0D Lighting Flicker Audit (`M8B_LIGHTING_FLICKER_REPORT.md`)**: Documented pitch-edge lighting flicker hypotheses and `DM_VK_NANSCAN` / `DM_VK_TILED_WB` diagnostic plan.

## `v0.5-preview-rc1` — M7C Release Stabilization & M8A Deep Scan (`m7c-v0.5-preview-rc1`)
- **Smart Mali Backend Selection (`Prefs.java`)**: Defaults FC27 (`0100C49025D3E000`) on verified Mali-G925 stock to **M6G** (`MALI_BACKEND_M6G`), other Mali GPUs/titles to **FlowState** (`MALI_BACKEND_FLOWSTATE`), keeps **Basic Mali** as compatibility fallback, and preserves explicit user preferences.
- **Startup Effective Config Logging (`GameActivity.java`, `vka_dev.c`)**: Logs `mali-config` and `[vk] mali-effective` (`staging`, `robust`, `readback_opt`, `upload_opt`, `arch_opt`, `b2t_mirror`, `enc`, `worker`) at startup.
- **Dynamic Upstream Profile Safeguard (`android/app/build.gradle`)**: Validates `nxGames` dynamically against `peanuts/release-titles.txt` (`87` titles) and requires `nxGenericHost=true` for `peanuts` / release builds unless `-PnxDevSingleGame=true` is explicitly passed.
- **M8A Operation Deep Scan (`M8A_DEEP_SCAN_REPORT.md`)**: Classified steady-gameplay long frames (`25–33.33 ms`: `57.2%` in M7B, `60.5%` in M6G; `0` shader-compile stutters in M7B), segmented CPU/GPU workloads, and ranked Top-3 M8B optimization targets (`texture prepare 5.5 ms`, `draw path sets/VB 11.67 us`, `GPU p95 16.83 ms` / `39 passes` / `71 barriers`).

## `de2fa073` — M7B Performance Recovery & 87-Game Integration (`m7b-019-recovered-build`)
- Integrated all `87/87` Peanuts Native `0.1.9` game profiles with genuine on-device `nxpack` (`7,883/7,883` FC27 shaders `v-c1eff1d2d8c1`, `Job.read` FUSE `EIO` retry, `vka_tex_b2t_mirror` guarded for `V.mali_staging`).
- Recovered FC27 Kick Off 60 FPS performance (`56.07 FPS avg`, `25.08 FPS 1% low`, `GPU p50 12.58 ms`, `0` crashes, no `env.txt`).

## Milestone 5D Verified (`mali-m5d-verified`)
- **Resource Lifetime (`vka_tbuf.c`)**: Fixed premature destruction in `retire_view()` and `retire_img()` (`vka_fence_last()` -> `vka_fence_last() + 1`) so evicted buffer-texture views/images are never destroyed mid-submission.
- **Shadow Memory Correctness (`vka_tex.c`, `vka_mem.c`, `vka_draw.c`, `vka_exec.c`, `vka_tbuf.c`)**:
  - Added `vka_tex_gw_sync_cpu_to_gpu()` to subtract active `g_gw` intervals and sync only uncovered CPU sub-ranges on partial overlaps; fixed missing `g_gw` guard and 16 MiB clamp in `inst_ib()`.
  - Added `gw_t.mali_synced` and `vka_tex_gw_sync_done()` on fence waits (`mtl_wait`, `mtl_wait_acq`, `mtl_finish`, `copy_bt`) so `vka_tex_prepare()` never overwrites newer CPU writes.
  - Added `g_hole` guard in `mali_sync_dir()`, physical-range invalidation in `vka_mali_sync_invalidate_range()`, physical-range recording for virtual-pool writes in `gw_add()`, and `vka_tex_gw_drop_pool_range()` in `mtl_pool_del()`.
- **Deterministic Selftests (`vka_selftest.c`)**: Added `mali_mem_lifetime_selftest()` (5/5 `PASS` on Xiaomi 15T Pro in `0100C49025D3E000-20261127-084756.log`).

## `142a753` — Milestone 5C.2–5C.4 (Texture Prepare, GW Coalescing & BCn Readback Batching)
- Added `M5C texprof` per-resource top-reupload tracker and `vka_tex_prepare()` phase timers.
- Coalesced retired `g_gw` ranges before `vka_mali_sync_from_gpu()` in `vka_tex_prepare()`.
- Replaced redundant `vka_mali_sync_to_gpu()` in `upload_rows_tracked()` / `upload_bands_tracked()` with `vka_mali_sync_invalidate_range()`.
- Added `vka_tex_gw_pending_fence()` so `copy_bt` skips waits for completed fences and avoids splitting `g_cb` for earlier submissions.

## `0e7d38b` — Milestone 5C.1 (Zero-Overhead Stall Timestamping)
- Added per-slot `g_stall_qp` pass/dispatch GPU timestamping (`DM_VK_M5C_STALL_TS=1`), dumping Top 12 slowest steps when a part exceeds `200 ms`.

## `ec54222` — Milestone 5B Verified (`mali-m5b-verified`)
- Replaced hash-based RO sync cache with sorted disjoint coalesced intervals (`g_mali_ivs`), reducing `bytes_to_gpu` by 5.65x (`58.6 GB` -> `10.4 GB` at f1200) and `vertex buffers+dynamic` by 10x (`35.9–47.1` -> `3.35–4.01 us/draw`).
- Replaced mid-frame `vka_queue_idle()` in `copy_bt` with dependency-specific `VkFence` readback (`g_readback_fence`).

## `07c9fa6` — Milestone 4C Verified (`mali-m4c-verified`)
- Restored FC 27 menu text, UI, team logos, player skin, faces, hands, and knees on stock Mali-G925 (`DM_VK_MALI_STAGING=1`, `DM_VK_PSO_ASYNC=0`).
