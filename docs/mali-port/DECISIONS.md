# Architectural Decisions & Checkpoints

## Decisions

### ADR-001: Authoritative Project Memory Location (`2026-11-26`)
- **Context**: `dm/tools/tests/test_docs.py` enforces a strict 1,500-word maximum on `AGENTS.md` (currently right at the limit) and validates relative links across Markdown files. Root files `PROJECT_CONTEXT.md` and `MALI_PLAN.md` contain legacy notes including unverified claims (e.g., wrong game title FC 24/25 instead of FC 27, external `build_test` path, pre-`d44b76a` test state).
- **Decision**: Keep `AGENTS.md` concise (`<= 1500` words) as the entry-point rulebook pointing to `docs/mali-port/`. Maintain detailed verified state, roadmap, and decisions under `docs/mali-port/`. Keep `PROJECT_CONTEXT.md` and `MALI_PLAN.md` untouched in the tree (rule: never delete existing working files) and mark them superseded in `docs/mali-port/README.md`.

### ADR-002: Software BCn Decoder License Check (`2026-11-26`)
- **Context**: `dm/peanuts/third_party/bc_decoder` (`bc_decoder.h`, `bc_decoder.cpp`) is already integrated in `android/host/CMakeLists.txt` via `vka_bc_dec.cpp`.
- **Verification**: Header states `SPDX-License-Identifier: MPL-2.0` (Skyline Team, derived from SwiftShader). `android/README.md` notes the default Android APK (with Lossless Scaling framegen `NX_LSFG=ON`) is distributed under `GPL-3.0-or-later`. MPL-2.0 files are compatible for use under the existing project structure; keep license headers intact.

### ADR-003: Preservation of Adreno/Turnip Path (`2026-11-26`)
- **Decision**: All Mali-specific fallbacks and staging/copy-mode paths remain strictly gated by capability checks or `V.mali_staging` (`DM_VK_MALI_STAGING=1`), leaving Adreno (`placed` / `fd_alias`) and Turnip paths functionally unaltered.

## Git Checkpoints

| Commit | Branch | Milestone | Summary | Verification |
|---|---|---|---|---|
| `aad5e71` | `exp-gpt` | Baseline | Independent `dev.nxnative.peanutmali.gpt` (`Peanut Mali GPT`) identity over `52f0934` | `git diff` verified |
| `3d42b0e` | `mali-port-dev` | Phase 01 | Preservation audit, `.gitignore` rules, `AGENTS.md`, and `docs/mali-port/` baseline checkpoint | `test_docs.py`, `test_android_games.py`, `test_vk_android_abi.py` |
| `73a77b1` | `mali-port-dev` | M3–M5B | Copy Mode sync fixes, `vpool` resolution, `mali_bc_dec` fixes, M5B counters | Device verified on Xiaomi 15T Pro |
| `5dcfa78` | `mali-port-dev` | M5C | Playable alpha checkpoint: `DM_VK_MALI_TEX_SHADOW_SYNC=1` default, `tbuf` recovery, `vka_nan_pass` `R.cf[i]` float filter, stall watch | `215559.log` (30 fps Kick Off), unit tests pass, `m5c-verified` APK (`0781AA33...`) |
| `mali-m5d-verified` (`ee86deb`) | `mali-port-dev` | M5D | Shadow memory correctness (`vka_tex_gw_sync_cpu_to_gpu`, `mali_synced`, `vpool` aliasing, `g_hole` guard), `vka_tbuf.c` `+ 1` lifetime fix, 5/5 deterministic selftests | `0100C49025D3E000-20261127-084756.log` (5/5 `m5d` PASS, 0 crash, 0 `GROUP_ERROR_FATAL`), clean APK `85980D29...` |
| `mali-m5e-verified` | `mali-port-dev` | M5E | Playable baseline: 10x cold startups, Handheld/Docked + Pause/Resume, and 19.3-minute 2-match session (`28,826+` frames) | `085949.log`: 0 crashes, 0 `GROUP_ERROR_FATAL`, 0 timeouts, 0 OOM |
| `89d89b63` | `release/v0.4-preview` | M7A base | `m7a-recovery-baseline` (`mali-m6g-verified` + `compatibility-lab v0.1` + `v0.4-preview`) | Preserved untouched |
| `4f43f89f` (`m7a-019-source-checkpoint`) | `m7a-upstream-019-fullstack` | M7A (source) | Clean incremental Peanuts Native `0.1.9` (`21d82420`) integration over `89d89b63` (`-PnxPackEngine=fake`) | 177 tests OK, `libnxhost.so` compiled |
| `3bd1c640` (`m7b-baseline-checkpoint`) | `m7a-upstream-019-fullstack` | M7A (native-pack) | `.NET 10.0.114` + `nxPackStage` + genuine `-PnxPackEngine=native` APK (`F08AC1FA...`, 52.1 MiB) + `Job.read` FUSE retry + `vka_tex_b2t_mirror` Mali guard | Gates A, B, C, E PASSED on Xiaomi 15T Pro |
| `de2fa073` (`m7b-019-recovered-build` / `m7c-baseline-checkpoint`) | `m7a-upstream-019-fullstack` | M7B (87-game + perf) | Generic-host 87-profile NativePack APK (`8B1F5A8C...`, 97.3 MiB); recovered M6G 60 FPS (`56.07 fps`, `GPU p50 12.58 ms`, 0 crash, no `env.txt`) | Gates A–E, I, J PASSED; Gates F–H, K PENDING |
| `03dc1b16` (`m7c-v0.5-preview-rc1` / `m8b-baseline-checkpoint`) | `m7a-upstream-019-fullstack` | M7C + M8A | Smart M6G/FlowState default (`Prefs.java`), startup effective config log (`GameActivity.java`, `vka_dev.c`), dynamic 87-title safeguard (`build.gradle`), `v0.5-preview-rc1` APK (`E5EE527B...`), `M8A_DEEP_SCAN_REPORT.md` | Build/APK/16 unit tests PASSED; Gate F PARTIAL (43.6°C), Gate H OBSERVED, G/K PENDING |
| `c141e586` (`m8b-diag1`) | `m7a-upstream-019-fullstack` | M8B Diagnostic | `PowerMonitor.java` (~1 Hz BatteryManager + CSV) & Watt overlay, `res-diag:` (`vka_resscale.inc`), runtime `CpuAffinity.java` + JNI, `M8B_LIGHTING_FLICKER_REPORT.md`; APK `1C85485B...` (`94,775,034` B) | Verified on Xiaomi 15T Pro: `6.96 W` gameplay (`8.99 W` peak), `0.5x` `2/19.2` passes |
| `a7eb4248` (`m8b-integrated-v1` / `m8b-0b2-baseline`) | `m7a-upstream-019-fullstack` | M8B Efficiency | `DM_VK_MALI_GW_ROW_OPT=1` (row-scoped `g_gw` upload, `3.18 GB` saved) + `DM_VK_PUSH_DELTA=1` on Mali (`21–25%` descriptors); APK `07D72169...` | Verified on Xiaomi 15T Pro: **`6.48 W` gameplay (`7.86 W` peak)**, `6.03 W` avg, `55–59 FPS`, `0` crashes |
| *(M8B-0B2)* (`m8b-0b2c`) | `m7a-upstream-019-fullstack` | M8B-0B2 | `DM_VK_MALI_RS_RECOVER=1`: defer heuristic `rt_storage`, tentative `IMAGE` RT scale, `rs_fetch_fix` scale-up; APK `50473017...` | Verified at `0.5x`: `18` images scaled, `0` fetch-mix `1280x720` drops, `55.5–59.6 FPS`, `0` crashes; `RS_WHY_STORAGE` (`f1163`) documented |
| *(M8B-0B3)* (`0.6-m8b-0b3`) | `m7a-upstream-019-fullstack` | M8B-0B3 | `DM_VK_MALI_RS_COMPUTE=1`: keep scaled `STORAGE_IMAGE` for Fragment Shaders writing `gl_FragCoord.xy` (`b21cec9dae1e20f8`), retain `RS_WHY_STORAGE` fallback for compute/unscaled passes; APK `827F41F4...` | Verified `1.0x/0.75x/0.5x`: `14.0–14.2/19` passes scaled, `67.7%`/`44.7%` pixel area, GPU p95 `-2.56/-4.13 ms`, `6.24 W` at `0.5x`, `0` crashes |
| *(M8B-0B3R)* (`0.6-m8b-0b3r`) | `m7a-upstream-019-fullstack` | M8B-0B3R | Restored `87/87` upstream `0.1.9` profiles + `libnxhost.so` + native packer; enforced `peanuts/release-titles.txt` check on all builds unless `-PnxDevSingleGame=true`; added `dm/tools/verify_apk.py`; APK `26851A1D...` | `verify_apk.py` PASS (`87/87`), `test_android_games.py` 3/3, `test_vk_android_abi.py` 6/6 (7 skipped), installed on Xiaomi 15T Pro |
| *(M8B-2b)* (`0.6-m8b-2b`) | `m7a-upstream-019-fullstack` | M8B-2b | `DM_VK_MALI_SW_CACHE=1`: submission-scoped UBO/SSBO descriptor cache (`vka_draw.c`, `vka_tex_gw_epoch`, `vka_mali_iv_gen`); APK `735BF1D6...` (`87/87` profiles) | Verified at `1.0x`: `sw_cache 65%` hit, `stage_writes` `6.05 -> 4.64 us` (`-23.3%`), `draw path -17.1%`, `59.10 FPS`, `6.57 W`, `0` crashes |
| *(M8B-1c)* (`0.6-m8b-1c`) | `m7a-upstream-019-fullstack` | M8B-1c | `DM_VK_MALI_GW_ROW_OPT2=1`: row-slice `gw_content_slice()` + `upload_rows_tracked_ovr()` (`vka_tex.c`); APK `A943C72E...` (`87/87` profiles) | Full match (`595s`, `1.0x`, `Bal`): `gw_row_opt` `90,545` hits (`573.8 GB` saved), `gw_up -75.5%`, `rec p50 15.40 ms`, **`58.18 FPS`** (`46.5` 1% low), `0` crashes |
