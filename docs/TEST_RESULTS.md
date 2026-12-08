# MaliPeanutGPT — Verified Test & Experiment Results (PASS & FAIL)

Primary Hardware: **Xiaomi 15T Pro** (Dimensity 9400+, **ARM Immortalis-G925 MC12**, Stock Vulkan `1.3.278` `v1.r49p1-03bet0.4505ac1771886c7c25f13653ad4cdff7`), unless otherwise noted.

---

## 1. Bringup, Memory & FC27 Performance (`M1`–`M8B`)

| Exp ID | Date | Question / Hypothesis | Commit / APK | Driver & ENV | Result | Key Metrics / Signature | Interpretation & Next Action |
|---|---|---|---|---|---|---|---|
| **M1** | 2026-11-26 | Baseline FC27 behavior on stock Mali | `3d42b0e` / `0.1-bringup` | Stock `r49p1`, `DM_VK_MALI_STAGING=1` | **FAIL** *(SUPERSEDED)* | 2D radar/HUD only; black pitch/players; `GROUP_ERROR_FATAL status(0x250002c2)` | Virtual pools missed `sg_find`; `vka_mali_sync_from_gpu` had 0 callers. |
| **M2** | 2026-11-26 | Can stock Mali `r49p1` use zero-copy placed maps? | `3d42b0e` / `milestone2-probe` | Stock `r49p1` | **FAIL** *(Decision Gate)* | `vkMapMemory2` mismatched; export `-8`; no `external_memory_host` | Proved Copy Mode (`DM_VK_MALI_STAGING=1`) is mandatory on stock Mali. |
| **M3** | 2026-11-26 | Does resolving `vpool` + `sync_from_gpu` cure MMU faults? | `73a77b1` / `milestone3-sync2` | Stock `r49p1`, `STAGING=1` | **PARTIAL** *(SUPERSEDED)* | `0x250002c2` eliminated (1,608+ frames); 3D rooms back; menus/pitch still broken | Fixed memory sync; isolated texture/tbuf rendering bugs to M4. |
| **M4B/C** | 2026-11-26 | Do integer RT & `mali_bc_dec` fixes restore UI/skin? | `07c9fa6` / `m4c-verified` | Stock `r49p1`, `PSO_ASYNC=0` | **PASS** *(UI/Skin)* | Menu text, logos, player skin/knees restored; `4918.1 ms` load stall | Isolated load stall & `bytes_to_gpu` overhead to M5. |
| **M5D** | 2026-11-27 | Deterministic shadow memory & `tbuf` lifetime selftest | `ee86deb` / `mali-m5d-verified` | Stock `r49p1` | **PASS** | `5/5` `mali_mem_lifetime_selftest` PASS; `0` crashes | Fixed `retire_view/img` `+1` and `g_gw` interval subtraction. |
| **M5E** | 2026-11-27 | Long-session FC27 stability baseline | `mali-m5e-verified` | Stock `r49p1`, 30 FPS | **PASS** | `10/10` cold starts; `19.3 min` (`28,826+` frames), `0` crashes | Established stable 30 FPS baseline before M6–M8B optimization. |
| **M8B-1e** | 2026-12-01 | `DM_DIRTY_CHUNK=1` + `M6G HOST_CACHED=1` on FC27 | `0.6-m8b-1e` | Stock `r49p1`, `1.0x` | **PASS** | `595s`: `58.99 FPS` (`46.1` 1% low), `5.93 W`, `gw_sync -90.4%`, `0` crashes | Eliminated `HOST_COHERENT` CPU readback bottleneck. |

---

## 2. Texture Compression, Operation Hyrule, Eclipse & Fidelity

| Exp ID | Date | Question / Hypothesis | Commit / APK | Driver & ENV | Result | Key Metrics / Signature |
|---|---|---|---|---|---|---|
| **M9B-4** | 2026-12-02 | Ordered BCn Alias sync (`CPU`/`GPU`/`Auto`) | `m9b4-gemini-validated` | Stock `r49p1`, `BC_ALIAS=1` | **PASS** | `7/7` selftests PASS; FC27 `57.85 FPS`, `5.79 W` (`4488x4488` synthetic) |
| **M9C-C** | 2026-12-02 | Standalone ASTC 4×4 GPU compute encoder | `391be4b5` / `m9c-c` | Stock `r49p1` | **PASS** | `20/20` PASS (`fails=0`, `hwDiff <= 1`, `4096x4096` `6.095 ms`) |
| **M9C-D++** | 2026-12-03 | Full-match FC27 with `ASTC=1` + `inline_reg` fix | `dbca7b24` / `m9c-dpp` | Stock `r49p1`, `TEX_OUTPUT=1` | **PASS** | `670.4s`: `58.48 FPS`, `5.65 W`, `saved=248.48 MB`, `0` ASTC `[RED]`s, `21/21` selftest |
| **M11C** | 2026-12-03 | BOTW G-buffer duplicate slot deduplication | `m11c-gbuf-validated` | Stock `r49p1`, `PASS_DUP_NULL=1` | **PASS** | `99,576/99,576` slots dropped; Shrine/Plateau 3D restored; `0` crashes |
| **M11D** | 2026-12-03 | BOTW `+` menu NaN/cyan/black flicker under Dynamic RP | `m11d-classic-rp` | Stock `r49p1`, `CLASSIC_RP=1` | **PASS** | `3/3` clean; defaulted `vka_classic_rp()=1` on Mali |
| **H2A** | 2026-12-05 | BOTW Link feet-sinking (`vka_tex_writeback` `g_gw`) | `h2a-writeback-validated` | Stock `r49p1`, `WB_MALI_SYNC=1` | **PASS** | A-B-A verified (`=0` sinks, `=1` fixed, force-close repeat `=0` sinks) |
| **H2B** | 2026-12-05 | Stray & FC27 lighting flicker (`TBUF_GW=0` default) | `h2b-eclipse-validated` | Stock `r49p1`, `TBUF_GW=0` | **PASS** | Eliminated Stray/FC27 lighting flicker |
| **Fidelity F1** | 2026-12-04 | ZeroFG Fixed x2 on FC27 (`DM_VK_FG_GRID=1`) | `28ba2331` / `fidelity-fg-x2` | Stock `r49p1`, `FG_ENGINE=2` | **PASS** | `29.89 → 59.7 FPS` presented, `4.30 W` (`-1.16 W` vs Native 60), `drop=0` |

---

## 3. Operation Infinity Castle (`IC-A`–`IC-G19`), Hogwarts & Guardian

| Exp ID | Date | Question / Hypothesis | Driver & ENV | Result | Key Metrics / Crash Signature |
|---|---|---|---|---|---|
| **IC-A..IC-G8** | 2026-12-05 | Do ASTC, RAM Saver, `CS_LANE=0`, `PSO_ASYNC=0`, `PREWARM=0`, `PCACHE_NULL=1`, `VS_NOPAD=1`, `PSO_NO_FEEDBACK=1`, `VIN_DYN=0` fix Demon Slayer 2? | Stock `r49p1` | **FAIL** *(All 9)* | Identical `SIGSEGV (11)` at `libGLES_mali.so+0x1f810f0` (`addr=0x18`) on `206f0c6f284f21e1` (`stageCount=1`). |
| **IC-G10/G11B** | 2026-12-05 | Does `DM_VK_VS_NOCLIP=1` resolve DS2? | Stock `r49p1` | **FAIL** | First pipeline compiled (6.2 ms), next pair crashed; 9th removed store was live runtime `ClipDistance[0]`. |
| **IC-G14** | 2026-12-05 | Compare Stock `r49p1`, Faux123, Zenith Blue, PanVK kbase | Faux123 / Zenith / PanVK | **PARTIAL** | Faux123 reached gameplay; Zenith Blue hit `VK_ERROR_INVALID_EXTERNAL_HANDLE`; PanVK reached menu (`58.2 FPS`). |
| **IC-G15** | 2026-12-05 | First prototype VS `ClipDistance` lowering | Offline `spirv-val` | **FAIL** *(SUPERSEDED)* | Failed `OpEntryPoint` validation (`Uniform %19`) after assembler upgraded SPIR-V 1.3 → 1.6. |
| **IC-G18V** | 2026-12-06 | Independent exact-rational CPU oracle + 22 driver runs | Stock `r49p1`, PanVK, Faux123 | **PASS** *(Oracle)* | Proved PanVK & Faux123 lower native Clip/Cull to FS discard (`F_N_early` FAIL, `Da==Ea`); `S_E` 5/5 PASS on stock `r49p1`. |
| **IC-G18G-R** | 2026-12-07 | Final Blade: `128,449` DS2 shader scan + real probe + coupled PrePass/BasePass | Stock `r49p1` | **PASS** | `M1/M2/M3a/S1` `SIGSEGV 2/2`; lowered `M4/S3` `VK_SUCCESS 2/2`; `0/300` coupled errors on 5 finite cases (`nan_vert` FAIL documented). |
| **IC-G19 Gate A** | 2026-12-07 | FC27 regression on `ic-g19-validated` | Stock `r49p1`, `0.75x`, `ASTC=1`, `FSR1`, `FG=OFF` | **PASS** | `617.4s`: **57.74 FPS** avg / **59.92 FPS** med, **5.07 W**, `0` crashes. |
| **IC-G19 Gate B** | 2026-12-07 | BOTW regression on `ic-g19-validated` | Stock `r49p1`, `PASS_DUP_NULL=1`, `CLASSIC_RP=1` | **PASS** | `369.2s`: **24.51 FPS** avg, `128,280/128,280` G-buffer slots dropped, `0` crashes. |
| **IC-G19 Gate C** | 2026-12-07 | Stray regression on `ic-g19-validated` | Stock `r49p1`, `TBUF_GW=0`, `ASTC=1` | **PASS** | `324.3s`: **29.65 FPS** avg, `1103 MiB`, `0` crashes. |
| **IC-G19 Gate D1/D2/D3** | 2026-12-07 | Demon Slayer 2 with `CLIP_EMU=1` | Stock `r49p1`, `CLIP_EMU=1`, `CLASSIC_RP=1` | **PASS (D3)** / **PARTIAL (D1/D2)** | D1 (`TBUF_GW=0, FG=OFF`) & D2 (`TBUF_GW=0, ZeroFG x2`) compiled `128/256` PSOs cleanly but flickered; **D3** (`TBUF_GW=1, ZeroFG x2`) **eliminated flicker** (`~27.6 → 60.2 FPS`, `256/256` PSOs, `0` crashes). |
| **HL-R1 / Guardian** | 2026-12-07 | Hogwarts Legacy `Classic RP=ON` vs `OFF` | Stock `r49p1`, `CLASSIC_RP=0` | **PARTIAL** | `Classic RP=ON` crashed (`SIGSEGV libGLES_mali.so+0x92ca30`) in `0.9/0.11/0.20`; `CLASSIC_RP=0` ran `40.3s` (`35.69 FPS` / `62.6` FG) and exposed `Extra env` precedence bug, fixed in `Prefs.clearEnvKey()`. |
