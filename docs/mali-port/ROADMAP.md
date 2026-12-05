# MaliPeanutGPT — Milestone Roadmap

Only execute the currently assigned milestone. Do not advance automatically without user confirmation.

## Milestone 0 — Initialization & Project Memory (DONE)
- **Goal**: Establish persistent project documentation (`AGENTS.md`, `docs/mali-port/*`), verify workspace/git state against historical notes, and verify build toolchain availability without modifying the Vulkan renderer.
- **Status**: Complete.

## Milestone 1 — Reproduce APK Build & Device Baseline Verification
- **Goal**: Build `Peanut Mali GPT` (`dev.nxnative.peanutmali.gpt`, `-PnxGames=0100C49025D3E000`) cleanly from `HEAD` (`aad5e71`), install on Xiaomi 15T Pro (no root), and verify exact runtime behavior and logs for EA SPORTS FC 27 (`0100C49025D3E000`).
- **Deliverables**:
  - Verified APK build instructions (Windows + `GRADLE_USER_HOME` / signing / `nxPackEngine` status).
  - Real device run log, `logcat`, Readiness output, and symptom confirmation (`DM_VK_MALI_STAGING=1` vs default).
  - Updated `STATE.md` distinguishing actual `HEAD` behavior from the older APK report.

## Milestone 2 — Mali-G925 Stock Driver Capability Probe & Zero-Copy Analysis
- **Goal**: Collect full Vulkan capability facts from Xiaomi 15T Pro's stock Mali-G925 driver (extensions, memory types, `VK_EXT_external_memory_host`, `VK_EXT_map_memory_placed`, `VK_KHR_external_memory_fd`, `AHardwareBuffer`, format properties, subgroup properties) and implement honest readiness reporting (`vka_readiness.c`) without faking capabilities.
- **Decision Gate**: Determine whether functional zero-copy memory is supported on stock Mali-G925 driver or whether Copy Mode (shadow/staging) is required.

## Milestone 3 — Correct Guest↔GPU Memory Architecture (Zero-Copy and/or Copy Mode)
- **Goal**: Fix memory synchronization root causes:
  - Resolve virtual/sparse pool addresses (`vka_gpu_addr_run` / `nvn_sparse_run`) before shadow sync (or zero-copy mapping).
  - Fix `vka_mali_sync_ro` cache indexing, size limits (>16 MiB), and synchronization.
  - Implement required GPU->CPU synchronization (`vka_mali_sync_from_gpu` / indirect / readback paths) where GPU writes are observed by CPU or sparse/virtual aliases.
  - Implement functional zero-copy if Milestone 2 proves hardware/driver support, with clean Copy Mode fallback.
- **Constraint**: Preserve Adreno/Turnip behavior (`mali_staging == 0` / non-Mali path unchanged).

## Milestone 4 — Root-Cause Graphics Fixes (Menus, Banners/Intro, Pitch, Players, Outlines)
- **Goal**: Using device logs, `DM_VK_*` diagnostics, and `DM_NVN_CAPTURE` / `nxreplay`, isolate and fix each verified rendering bug:
  - Missing menus & black/striped banners/intro graphics (check `bcrt` flush/update path, `mali_bc_dec`, linear pitch/stride, `copy_t2t`/`copy_bt`, UI render targets).
  - Invisible pitch, invisible players, outlines-only objects (check sparse buffer sync, indirect/MDI draws, descriptor bindings, subgroup 1-lane rewrites, depth/stencil copies, `prewarm`/PSO compilation).
- **Constraint**: Fix root causes, no silent skips or fake stubs.

## Milestone 5 — Complete Graphics Verification & Adreno Regression Audit
- **Goal**: Verify full match rendering on Xiaomi 15T Pro (menus, intro, banners, pitch, players, stadium, HUD) and verify Adreno/Turnip code paths remain clean and unaffected (`git diff` audit + unit tests).

## Milestone 9U — Upstream `v0.1.10-1` Integration (DONE, `m9u-0110-validated`)
- **Goal**: Integrate complete Peanuts Native `v0.1.10-1` (`ee7947e0`, `153/153` profiles, `libdmsh_spvn.so`, `libdmsh_rwspin.so`, `libunoodle.so`) while preserving all Mali optimizations and M9B-1/2/3 GPU BCn decoding.
- **Status**: Complete (`0.7-m9u-0110`, `E7C120F9...`).

## Milestone 9B-4 — Operation Alias: GPU BCn Alias Synchronization (DONE, `m9b4-gemini-validated` / `v0.7-alias-testing`)
- **Goal**: Ordered same-CB dirty-rect GPU/CPU/Auto BCn alias synchronization behind `DM_VK_MALI_BC_ALIAS=0`, explicit `HOST_READ` fallback barrier, `same_shape` Mali BCn format guard, per-game **BCn Alias (Experimental)** UI setting, and `4488x4488` synthetic + FC27 verification.
- **Status**: Complete (`0.7-alias-testing`, `A193AD9D...`, Drive ID `1zsmoad4Z5F0egfI5EcZ3kKuW7L0jBzNI`).

## Milestone 9C — Operation Texture Compression (IN PROGRESS)
- **M9C-A (`m9c-a-research`, DONE)**: Feasibility study & Lee Gao `bcn_layer` audit ([M9C_RESEARCH.md](M9C_RESEARCH.md)).
- **M9C-B (`m9c-b-capability`, DONE)**: Device ASTC LDR capability probe (`V.astc_ldr`, `V.astc_caps`), `DM_VK_MALI_TEX_OUTPUT=0`, and conservative `vka_astc_eligible()` ([M9C_ARCHITECTURE.md](M9C_ARCHITECTURE.md)).
- **M9C-C (`m9c-c-astc4x4-validated`, DONE)**: Standalone ASTC 4x4 GPU compute encoder (`vka_astc_gpu`) + independent software decode + Mali-G925 hardware sampling + timestamp benchmark (`20/20 PASS`, `fails=0`, [M9C_C_ENCODER_REPORT.md](M9C_C_ENCODER_REPORT.md)).
- **M9C-D (`m9c-d-astc4x4-smoke-validated`, DONE)**: Experimental ASTC 4x4 runtime integration behind `DM_VK_MALI_TEX_OUTPUT=0` (default), Legacy Alias OFF 7/7 fix (`mali_bc_alias_sync_locked`), `M9C-D astc_prof` instrumentation, and FC27 smoke validation (`-73.6%` peak BCn VRAM, [M9C_D_INTEGRATION_REPORT.md](M9C_D_INTEGRATION_REPORT.md)).
- **M9C-D+ (`m9c-d-extended-validated`, DONE)**: Extended ~7-min in-game FC27 A/B validation, CPU/GPU/Auto ASTC verification (`-358 MiB` process RAM, `-266.9 MB` BCn VRAM, neutral FPS, [M9C_D_EXTENDED_VALIDATION_REPORT.md](M9C_D_EXTENDED_VALIDATION_REPORT.md)).
- **M9C-D++ (`m9c-dpp-validated`, DONE)**: ASTC view/`copy_t2t`/fallback correctness, GPU-preserving demote, memory/telemetry fixes, `inline_reg[64]` stack-init alias fix (`7/7 PASS` across all 4 alias modes, `21/21` ASTC selftest), and FC27 full-match validation (`670.4s`, `58.48 FPS`, `5.65 W`, `35.3->39.6°C`, `0` ASTC `[RED]`s, `0` crashes).
- **M9C-E..K (DEFERRED)**: Sparse-pool ASTC, ASTC 6x6/8x8 encoders, cache evaluation, UI setting, and FC27 A/B/C/D benchmarks.
- **Goal**: Optional, opt-in BCn-to-ASTC LDR transcoding (4x4, 6x6, 8x8) for ARM Mali-G925 behind independent `Texture Output Format` setting (default Uncompressed/Legacy).
- **Status**: M9C-D++ closed (`m9c-dpp-validated`, `dbca7b24`); `DM_VK_MALI_TEX_OUTPUT=0` default.

## Milestone 11 — Operation Hyrule: Shared Renderer Correctness (DONE / FROZEN, `m11-operation-hyrule-complete`)
- **M11A (DONE)**: Diagnostic baseline & root-cause isolation for BOTW (`01007EF00011E000`) and Stray (`010075101EF84000`), preserving FC27 (`m9c-dpp-validated`). See [M11A_BASELINE_REPORT.md](M11A_BASELINE_REPORT.md).
- **M11B (`m11b-bcrt-validated`, DONE)**: Fixed `bcrt_attach()` / `bcrt_flush()` for Mali-decoded BCn render targets (`addr_fail` `4 -> 0`, `sh->img -> im->img` via `vka_bc_gpu_dispatch`); ruled out GPU BCn decode (`BC_DECODE=0` identical) and `tid == 0` placeholders; FC27 short regression clean (full match pending); BOTW dark 3D scene remains open ([M11B_BCRT_REPORT.md](M11B_BCRT_REPORT.md)).
- **M11R (DONE)**: External Mali Architecture Research (`BOTWRecompAndroid` @ `f148bf57`, `TOTKDroid` @ `a6a30458`, `xendroid-mali` @ `79439d17`). Identified **P0** `pass_dup_null` duplicate color-attachment deduplication for BOTW G-buffer black silhouettes, **P1** LSFG 1x1 `c->blank` (`!null_desc`) and `slin` software linear filter, and **P2** Operation 4W TBDR/cache candidates. See [M11R_RESEARCH_REPORT.md](M11R_RESEARCH_REPORT.md) and [M11R_HANDOVER.md](M11R_HANDOVER.md).
- **M11C (`m11c-gbuf-validated`, DONE)**: Confirmed BOTW G-buffer duplicate color slots `(1,2)` (`0x38`) and `(3,4)` (`0x25`); implemented `DM_VK_MALI_PASS_DUP_NULL=0/1` (`vka_draw.c`); restored Shrine & Great Plateau 3D rendering without flicker (`99,576/99,576` duplicate slots dropped, `0` crashes); FC27 Kick Off quick regression clean (`59.9–60.0 fps`, `0` dup hits) ([M11C_GBUFFER_REPORT.md](M11C_GBUFFER_REPORT.md)).
- **M11D (`m11d-classic-rp-validated`, DONE)**: Cross-game baseline (`Demon Slayer` `0100AD80208A8000` suspected memory-pressure crash unresolved; `Stray` `30.5–32.4 fps` clean) + isolated BOTW Tree Branch -> `+` -> back-out NaN/overexposure to Mali `r49p1` Dynamic Rendering; defaulted `vka_classic_rp()` to `1` on Mali (`DM_VK_CLASSIC_RP=0/1` preserved). See [M11D_CROSS_GAME_BASELINE.md](M11D_CROSS_GAME_BASELINE.md), [M11D_BOTW_REPORT.md](M11D_BOTW_REPORT.md), and [M11_CLOSEOUT_REPORT.md](M11_CLOSEOUT_REPORT.md).

## Milestone 10U — Upstream `v0.1.11-1` Synchronization (DONE, `m10u-0111-validated`)
- **Goal**: Integrate Peanuts Native `v0.1.11-1` (`663e598b`, crash diagnostics/`errors.tsv`, off-main shader update check, memory-efficient builds, Android 12 fixes, CRT LCD3x/Dot matrix) over `m10a-research-complete` while preserving all M2–M11 Mali fixes. See [M10U_UPSTREAM_REPORT.md](M10U_UPSTREAM_REPORT.md).

## Milestone 10 — Operation Legacy: Broad Mali GPU Compatibility (M10A DONE, M10B PENDING APPROVAL)
- **M10A (DONE)**: Research & Architecture Audit targeting Mali-G925/G725/G625, G720/G620, G715/G615, G710/G610, G78/G68, G77/G57, and G76/G72/G52/G51 (exploratory), plus Mesa PanVK, Dolphin, PPSSPP, ANGLE, Khronos Vulkan-Samples, and ZeroFG (`0` production code changes). Deliverables: [M10A_ARCHITECTURE_AUDIT.md](M10A_ARCHITECTURE_AUDIT.md), [M10A_GPU_CAPABILITY_MATRIX.md](M10A_GPU_CAPABILITY_MATRIX.md), [M10A_DRIVER_ERRATA.md](M10A_DRIVER_ERRATA.md), [M10A_MULTI_REPO_RESEARCH.md](M10A_MULTI_REPO_RESEARCH.md), [M10A_MEMORY_EFFICIENCY.md](M10A_MEMORY_EFFICIENCY.md), [M10A_ADAPTIVE_BACKEND_DESIGN.md](M10A_ADAPTIVE_BACKEND_DESIGN.md), [M10A_COMMUNITY_TEST_PLAN.md](M10A_COMMUNITY_TEST_PLAN.md), [M10A_FG_READINESS.md](M10A_FG_READINESS.md), and [M10A_IMPLEMENTATION_PLAN.md](M10A_IMPLEMENTATION_PLAN.md).
- **M10B (DONE, `m10b-validated`)**: Implemented M10B-0..4 (`vka_drv_info` + `[mali-diag]`, audited VK 1.1/1.2/1.3 checks + conventional `VkFramebuffer` fallback, `Auto/Compatibility/Balanced/Performance` + PanVK policy paths, and readiness failure diagnostics). Validated on Xiaomi 15T Pro: FC27 2 full matches (`59.41–59.51 FPS`, `5.32–6.28 W`, `0` crashes), Stray (`30.10 FPS`, `0` crashes), BOTW clean ([M10B_IMPLEMENTATION_REPORT.md](M10B_IMPLEMENTATION_REPORT.md)).
- **M10C (VALIDATED — `m10c-validated`)**: Adaptive backend refinement & per-game Texture Control (`M10C-0..6`: `Texture Output` UI Uncompressed/ASTC 4x4, deterministic env precedence + `[mali-diag] effective:`, conventional `VkFramebuffer` audit + validation, ARM prop vs PanVK policy refinement, and FC27 ASTC A/B/C benchmark). See [M10C_IMPLEMENTATION_PLAN.md](M10C_IMPLEMENTATION_PLAN.md) & [M10C_IMPLEMENTATION_REPORT.md](M10C_IMPLEMENTATION_REPORT.md).
- **M10D–M10E (PLANNED)**: Community device validation across older Mali GPUs (`G57/G68/G78/G610/G710/G615/G715/G720`) & PanVK, stabilization, and release prep.

## Operation Fidelity (Phase 1 Fixed x2 VALIDATED — `fidelity-fg-x2-validated`; FluidMotion FM-A/B/E/G DONE)
- **Operation Fidelity FG Phase 1 — ZeroFG Fixed x2 (VALIDATED, `28ba2331`)**: Integrated `hy300leosquizz-ctrl/ZeroFG` (`1.2.2` `9a0616a`, `Apache-2.0 OR GPL-2.0-or-later`) as `vka_zerofg.cpp` + `vka_framegen.c` router (`OFF / LSFG / ZeroFG`), `DM_VK_FG_GRID=1` 120 Hz pacing (`0/300/0/0`), per-game UI, compact HUD, and live `SidePanel` controls. FC27 controlled unplugged (~3 min): `4.30 W` (`-1.16 W` vs Native 60 `5.46 W`), `drop=0`, `0` crashes. See [FIDELITY_FG_IMPLEMENTATION_REPORT.md](FIDELITY_FG_IMPLEMENTATION_REPORT.md) & [FIDELITY_FG_BENCHMARK_REPORT.md](FIDELITY_FG_BENCHMARK_REPORT.md).
- **Operation Fidelity: FluidMotion (`operation-fidelity-fluidmotion`, `c7f68e26`)**:
  - **FM-A (`cf348e7b`), FM-B (`9b31d267`, `c7f68e26`), FM-E (`9b31d267`), FM-G (`9b31d267`, `c7f68e26`) (DONE)**: Motion/latency audit ([FM_A_MOTION_LATENCY_AUDIT.md](FM_A_MOTION_LATENCY_AUDIT.md)), `Custom Base / Target` (`40→60`, `45→60`, `50→60`) with timestamp-driven fractional temporal resampling, direct `A2B10G10R10` output (`fg_gpu` reduced from `5.47–7.74 ms` to `4.01–5.64 ms`), Unified FG UI & live Quick Panel (`SidePanel`) with `Auto Target 60`. See [FIDELITY_FLUIDMOTION_REPORT.md](FIDELITY_FLUIDMOTION_REPORT.md), [FIDELITY_FLUIDMOTION_BENCHMARK.md](FIDELITY_FLUIDMOTION_BENCHMARK.md), and [FIDELITY_FLUIDMOTION_KNOWN_ISSUES.md](FIDELITY_FLUIDMOTION_KNOWN_ISSUES.md).
  - **FM-F (`Zero Adaptive`), FM-H (`Fixed x3/x4`, `90/120/144 FPS`), & Isolated Endurance (DEFERRED)**.
- **Operation Fidelity: True Super Resolution (`operation-fidelity-superresolution`, `ef3e6af3`)**:
  - **TSR-A..E, G (DONE)**: Spatial GPU SR (`FSR 1 EASU+RCAS`, `SGSR 1 1-Pass`, `OFF` default), `1.0x` Native bypass, `VkQueryPool` GPU/CPU telemetry (`[mali-diag] sr:`), unified Game Settings + Quick Panel UI, and Combined FG+SR architecture ([FIDELITY_TSR_RESEARCH.md](FIDELITY_TSR_RESEARCH.md), [FIDELITY_TSR_REPORT.md](FIDELITY_TSR_REPORT.md), [FIDELITY_TSR_BENCHMARK.md](FIDELITY_TSR_BENCHMARK.md), [FIDELITY_TSR_KNOWN_ISSUES.md](FIDELITY_TSR_KNOWN_ISSUES.md), [FIDELITY_COMBINED_ARCHITECTURE.md](FIDELITY_COMBINED_ARCHITECTURE.md)).
- **Operation Fidelity: Graphics Unification (`operation-fidelity-unification`, `f60eb250`)**:
  - **GU-A..G (DONE)**: `Game Native (1.0x)` vs `Screen` SR target, `1.0x` SR support, unified `Graphics` tab, legacy `Upscaler`/duplicate `ResScale` UI removal, Quick Settings `Render/SR/Out` readout, and verified `Render -> ZeroFG -> SR -> Present` Fusion ([FIDELITY_GRAPHICS_UNIFICATION_REPORT.md](FIDELITY_GRAPHICS_UNIFICATION_REPORT.md), [FIDELITY_FUSION_BENCHMARK.md](FIDELITY_FUSION_BENCHMARK.md)).
- **Operation Fidelity SR — True Resolution Upscaling (DEFERRED)**: Render internally at `0.75x`/`0.5x` and reconstruct to `1x` output (auditing `FSR`, `SGSR`, `NDSR`, `DM_RES_SCALE`, and HUD/text preservation; primary future target: FC27 `0.75x -> 1x` at real `60 FPS` without FG).

## Operation Hyrule II (H2A DONE — `h2a-writeback-validated`, H2B DONE — `h2b-eclipse-validated`)
- **H2A — Geometry & Terrain Correctness (`h2a-writeback-validated`, DONE)**:
  - Fixed BOTW Link feet-sinking on grassy terrain by registering `vka_tex_writeback()` linear RT copy-backs in `g_gw` when `V.mali_staging` is enabled (`DM_VK_WB_MALI_SYNC=1` default, `=0` diagnostic override retained). Verified A-B-A on Xiaomi 15T Pro (grass, rock, grass-rock transition, jump/land, force-close repeat).
  - Finalized ZeroFG as the sole active FG engine (removed LSFG from Quick Settings & per-game Graphics UI, migrated legacy LSFG prefs to `FG_OFF`, retained dormant LSFG backend source, preserved SR & FG+SR).
  - See [H2A_FINAL_REPORT.md](H2A_FINAL_REPORT.md).
- **H2B — Operation Eclipse (`h2b-eclipse-validated`, DONE)**:
  - Defaulted `DM_VK_TBUF_GW=0` on Mali (`tbuf_gw_on()` in `vka_draw.c`), eliminating lighting flicker on Stray and FC27 (visually validated by user; BOTW regression & perf tracked separately). See [H2B_FINAL_REPORT.md](H2B_FINAL_REPORT.md).

## Operation Infinity Castle (IC-A CURRENT)
- **IC-A (IN PROGRESS)**: Demon Slayer — The Hinokami Chronicles 2 (`0100AD80208A8000`) crash (`SIGSEGV` in `libGLES_mali.so`) and memory-pressure investigation.

## Operation 4W (PLANNED — Deferred Optimization Candidates)
- **Goal**: FC27 native `1x`, sustained `60 FPS`, `~4 W`, `< 40°C`. Deferred candidates: BCn/ASTC decode/transcode deduplication, texture lifetime & cache reuse, memory bandwidth reduction, GPU/CPU scheduling & affinity, hardware counter profiling, render-pass optimization (`nlclear`, `depth_none_on`, `DETACH`), readback/upload reduction, and `xendroid-mali` research.

## Milestone 6 — Performance & Memory Optimization
- **Goal**: Only after complete graphics are restored: optimize memory type selection (`HOST_CACHED`), incremental/dirty-tracked sync instead of redundant `memcpy`, BCn decode caching/threading, and frame pacing on Dimensity 9400+ / Mali-G925.
