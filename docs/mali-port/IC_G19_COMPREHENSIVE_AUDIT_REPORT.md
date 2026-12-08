# IC-G19 Comprehensive Multi-Run Technical Audit Report

- **Date**: `2026-12-07`
- **Scope**: Read-only audit of all IC-G19 (`0.21.1-icg19-clipemu`, commit `8ee1d468d0b2`) runs collected from Xiaomi 15T Pro (`IJKJ6PBY55PZRWWW`, Mali-G925-Immortalis MC12, Stock Vulkan `1.3.278` `v1.r49p1-03bet0`, `drv_id=9`, `0xc401000`).
- **Evidence Corpus**: `12` unique IC-G19 `.log` files (`10` Demon Slayer 2 `0100AD80208A8000`, `1` EA SPORTS FC 27 `0100C49025D3E000`, `1` Hogwarts Legacy `0100F7E00C70E000`), `12` matching 1 Hz PowerMonitor `.csv` files, and device `launcher.xml` / `games.xml` / `last-exit.txt` archived under `.mali-dev/diagnostics/ic-g19-audit/device/`. Zero duplicate `.log` files found.
- **Preservation**: `153/153` profiles and `Generic host: True` verified in `MaliPeanutGPT-0.21.1-icg19-clipemu-nativepack-debug.apk` (`A95CB7520864E576ACFCA2A9E8BD3A3AF0E4F7D6333317613418CC5F3EF9FDA8`).

---

## 1. Executive Summary

1. **Zero Crashes Across All 12 IC-G19 Runs**: All 10 Demon Slayer 2 runs (`G19-R01`..`G19-R10`) with `DM_VK_MALI_CLIP_EMU=1`, plus FC27 (`G19-R11`) and Hogwarts Legacy (`G19-R12`) with `DM_VK_MALI_CLIP_EMU=0`, completed with **0** `CRASH`, **0** `FATAL`, **0** `VK_ERROR`, and **0** `DEVICE_LOST` events.
2. **ClipDistance Lowering Matches IC-G18G-R Design**: In every Demon Slayer 2 run (`G19-R01`..`G19-R10`), `pstate_fill()` compiled **128/128** clip-writing PSOs (`ok=128 fail=0 refused=0`): `37–40` lowered VS modules, `1` synthesized discard-only FS (`206f0c6f284f21e1/0000000000000000`), and `114–117` prologue-injected FS modules. Cold `VkPipelineCache` compile (`G19-R01`) averaged `43.39 ms` (`max 400.46 ms`); warm cache runs (`G19-R02`..`G19-R10`) dropped to `0.12–0.37 ms` avg (`max 0.65–4.42 ms`, **>99% reduction**).
3. **Native vs Generated Performance**: Without Frame Generation (`G19-R01`, `G19-R10`), Demon Slayer 2 achieved **41.73 FPS** avg (`ASTC=1`, `BCn=GPU`) and **48.11 FPS** avg (`49.48` median, `ASTC=0`, `BCn=CPU`) during active 3D gameplay (`gpu>=12 ms`), confirming the Project Owner's observation of `~40+` native FPS. With `ZeroFG x2` and `DM_FPS_LIMIT=30`, native stayed locked around `28.7–29.8 FPS` and presented `58.7–61.6 FPS` (`drop=0`).
4. **Flicker Investigation**: Two Demon Slayer runs (`G19-R07`, `G19-R08`) explicitly set `DM_VK_TBUF_GW=1` and triggered **25** and **20** `tbuf gw:` hits respectively — a known Mali flicker mechanism (`ADR-007` / H2B). However, because per-run visual footage was not attached to each individual log, **we cannot establish definitive causality** between `TBUF_GW=1`, `ZeroFG`, or `ClipDistance` lowering and the user-reported white-screen flickering without a controlled A/B visual check.
5. **IC-G19 Closure Status**: **NOT YET READY FOR FULL CLOSURE.** FC27 only has a `37.2s` smoke run (`G19-R11`), while BOTW (`01007EF00011E000`) and Stray (`010075101EF84000`) have **0** runs on `0.21.1-icg19-clipemu`. `DM_VK_MALI_CLIP_EMU` MUST remain opt-in (`0` default).

---

## 2. Configuration Reconstruction & ENV Parsing Audit

### 2.1 ENV Parsing & Duplicate/Whitespace Findings

- **Trailing Whitespace**: **0** trailing/leading whitespace issues were found in any `[nxlaunch] env` line across all 12 logs.
- **Duplicate ENV Keys**:
  - `G19-R03` (`115221`) & `G19-R04` (`115519`): `DM_VK_FSR_SHARP` appeared twice (`0.25` then `0.50`) and `DM_FPS_LIMIT` appeared twice (`60` then `30`).
  - `G19-R05`..`G19-R09`: `DM_FPS_LIMIT` appeared twice (`30` then `30`).
  - `G19-R11` (FC27): `DM_VK_FSR_SHARP` appeared twice (`0.25` then `0.50`).
  - **Mechanism**: Android launcher `setenv(..., 1)` overwrites earlier entries, so the later Extra Env / UI value (`30`, `0.50`) took effect.
- **Live `SidePanel` Mutations**:
  - `G19-R02` (`115018`): Launched with `ZeroFG=OFF` and `SR=OFF`, then toggled `ZeroFG` ON (`engine=2`), OFF (`engine=0`), ON (`engine=2`), and `SR` to `FSR1 (sharp=0.50)` mid-session.
  - `G19-R04` (`115519`): Launched with `FSR1`, toggled `SR` to `OFF` mid-session.
  - `G19-R12` (`122918`): Launched with `ZeroFG=OFF` (`DM_FG_ENGINE=0`), toggled `ZeroFG` ON (`engine=2`) mid-session.
- **`DM_VK_MALI_CLIP_EMU` & `DM_VK_TBUF_GW` Parsing**:
  - `vka_dev.c:348-350`: Reads `getenv("DM_VK_MALI_CLIP_EMU")` once at device creation (`atoi(ce) > 0 || !strcmp(ce, "true")`, default `0`, restart-only).
  - `vka_draw.c:1904-1907`: `tbuf_gw_on()` defaults to `0` on `VK_DRIVER_ID_ARM_PROPRIETARY || V.mali_staging`, overridden by `VKA_ENV("DM_VK_TBUF_GW", def)`.

### 2.2 Per-Run Reconstructed Configuration

All 12 runs executed on `Mali-G925-Immortalis MC12` (`1.3.278`, `drv_id=9`, `v1.r49p1-03bet0`), `DM_VK_MALI_POLICY=perf`, `DM_VK_MALI_HOST_CACHED=1`, `DM_VK_PSO_ASYNC=2`, `DM_VK_MALI_STAGING=1`, `DM_VK_NDSR=4`.

| Run | Title | `CLIP_EMU` (req/eff) | `TBUF_GW` (req/eff/hits) | `ZeroFG` (launch → live) | `SR` (launch → live) | `FPS_LIMIT` | `BCn` / `Alias` / `ASTC` | `RP` |
|---|---|---|---|---|---|---|---|---|
| `G19-R01` | DS2 | `1 / 1` | `unset / 0 (0)` | `OFF` | `OFF` | `unset` | `GPU(1) / ON(1) / ASTC(1)` | `Classic(1)` |
| `G19-R02` | DS2 | `1 / 1` | `unset / 0 (0)` | `OFF → ON/OFF/ON` | `OFF → FSR1` | `60` | `GPU(1) / ON(1) / OFF(0)` | `Classic(1)` |
| `G19-R03` | DS2 | `1 / 1` | `unset / 0 (0)` | `ZeroFG x2` | `FSR1 (0.50)` | `60→30` | `GPU(1) / OFF(0) / OFF(0)` | `Classic(1)` |
| `G19-R04` | DS2 | `1 / 1` | `0 / 0 (0)` | `ZeroFG x2` | `FSR1 → OFF` | `60→30` | `GPU(1) / ON(1) / OFF(0)` | `Classic(1)` |
| `G19-R05` | DS2 | `1 / 1` | `0 / 0 (0)` | `ZeroFG x2` | `OFF` | `30` | `Auto(2) / OFF(0) / OFF(0)` | `Classic(1)` |
| `G19-R06` | DS2 | `1 / 1` | `0 / 0 (0)` | `ZeroFG x2` | `OFF` | `30` | `CPU(0) / OFF(0) / OFF(0)` | `Classic(1)` |
| `G19-R07` | DS2 | `1 / 1` | `1 / 1 (25)` | `ZeroFG x2` | `OFF` | `30` | `CPU(0) / OFF(0) / OFF(0)` | `Classic(1)` |
| `G19-R08` | DS2 | `1 / 1` | `1 / 1 (20)` | `ZeroFG x2` | `OFF` | `30` | `CPU(0) / OFF(0) / OFF(0)` | `Classic(1)` |
| `G19-R09` | DS2 | `1 / 1` | `0 / 0 (0)` | `ZeroFG x2` | `OFF` | `30` | `CPU(0) / OFF(0) / OFF(0)` | `Classic(1)` |
| `G19-R10` | DS2 | `1 / 1` | `0 / 0 (0)` | `OFF` | `OFF` | `60` | `CPU(0) / OFF(0) / OFF(0)` | `Classic(1)` |
| `G19-R11` | FC27 | `unset(0) / 0` | `unset / 0 (0)` | `ZeroFG x2` | `OFF` | `target 60` | `GPU(1) / ON(1) / ASTC(1)` | `Classic(1)` |
| `G19-R12` | HL | `unset(0) / 0` | `1 / 1 (32)` | `OFF → ZeroFG x2` | `OFF` | `60` | `GPU(1) / ON(1) / ASTC(1)` | `Dynamic(0)` |

---

## 3. ClipDistance Emulation Evaluation (`G19-R01`..`G19-R10`)

- **Activation**: `native_clip=0 (adv=0 en=0 max=0) env=1 effective=1` in all 10 Demon Slayer 2 runs; `env=0 effective=0` in FC27 (`G19-R11`) and Hogwarts Legacy (`G19-R12`).
- **Pipeline & Shader Lowering**:
  - `pso ok=128 fail=0 refused=0` across **all 10 runs** (`1,280` total clip-PSO builds with **0** failures and **0** fail-closed refusals).
  - Lowered VS count: `37–40`; synthesized FS (`ns=1`): `1` (`206f0c6f284f21e1/0000000000000000`); prologue-injected FS: `114–117`.
  - Module cache hits/misses: `hit=98..104 / miss=152..158` (~39% hit rate).
  - Overhead: Cold `VkPipelineCache` (`G19-R01`) `avg=43.39 ms`, `max=400.46 ms`; Warm `VkPipelineCache` (`G19-R02`..`G19-R10`) `avg=0.12–0.37 ms`, `max=0.65–4.42 ms`.
- **Comparison to IC-G18G-R Research**: Production behavior matches the validated IC-G18G-R prototype (`Location 17`, `mask=0x1`, single synthesized FS for `206f0c6f284f21e1`, prologue discard for `ns=2`, zero `vka_gkey` regressions). However, gameplay stability alone does not prove pixel-exact rendering equivalence for nonfinite `NaN` smooth-varying edge cases (documented limitation in `IC_G19A_SPIRV_LOWERING_REPORT.md`).

---

## 4. Independent Flicker Investigation

The Project Owner reported white-screen flickering in some runs alongside successful gameplay. Logs alone cannot confirm or deny visual flicker, so we evaluate candidate causes strictly from runtime evidence:

1. **`DM_VK_TBUF_GW=1` (Strongest Verified Suspect)**:
   - `G19-R07` (`121611`) and `G19-R08` (`122036`) explicitly enabled `DM_VK_TBUF_GW=1` and logged **25** and **20** `tbuf gw:` hits (e.g., `shader 8b35e938c50afcab`, `d22362df2c58f097`), which `ADR-007` (H2B) previously proved causes lighting/screen flicker on Mali.
   - `G19-R01..R06`, `G19-R09`, `G19-R10` ran with `TBUF_GW=0` (`0` hits).
2. **`ZeroFG` (`G19-R02`..`R09`, `R12`)**:
   - Notice `G19-R03`..`R09` logged `fg_gpu=-1.00ms` (timestamp query not recorded), whereas `G19-R02` (`2.34–2.40 ms`), `G19-R11` (`3.16 ms`), and `G19-R12` (`2.45 ms`) logged valid `fg_gpu`. ZeroFG pacing had `drop=0` across all runs, with `120 Hz` refresh distribution `1/2/3/4+` mostly in `2x` (`251–281 / 300` frames). Whether ZeroFG contributed to white-screen flicker requires a controlled `ZeroFG ON vs OFF` visual A/B with `TBUF_GW=0` (`G19-R09` vs `G19-R10`).
3. **`ClipDistance` Emulation (`DM_VK_MALI_CLIP_EMU=1`)**:
   - Active identically in all 10 Demon Slayer runs (`128/128` ok); cannot explain why flicker occurred only in *some* runs unless scene-dependent.
4. **ENV Parsing / Whitespace**: Ruled out (`0` whitespace errors; `DM_FPS_LIMIT` / `DM_VK_FSR_SHARP` duplicates resolved deterministically to the last entry).

---

## 5. Detailed Performance, Memory, Thermal & Power Analysis

*(Native FPS and Generated/Presented FPS are reported strictly separately. Gameplay segments are isolated from PowerMonitor CSVs using `gpu_busy_ms >= 12.0 ms` for DS2/HL and `>= 4.0 ms` for FC27, cross-checked against `[nvn] timing up to frame N` 300-frame windows.)*

- **Best Native Performance (Demon Slayer 2)**:
  - **`G19-R10`** (`FG=OFF`, `BCn=CPU`, `Alias=0`, `ASTC=0`, `TBUF_GW=0`, `FPS_LIMIT=60`): **48.11 FPS** avg / **49.48 FPS** med (`ft_med=20.21 ms`, `gpu_avg=17.93 ms` in gameplay; `p90=58.95 FPS`), `6.49 W` avg (`9.87 W` max), `37.8°C`, `images 2103 MiB` (`2825 MiB` total).
  - **`G19-R01`** (`FG=OFF`, `BCn=GPU`, `Alias=1`, `ASTC=1`, `TBUF_GW=0`): **41.73 FPS** avg / **41.64 FPS** med (`ft_med=23.52 ms`, `gpu_avg=16.42 ms`), `5.24 W` avg, `39.6°C`, **`images 1002 MiB`** (`1942 MiB` total — **~52% lower image VRAM** than `ASTC=0`!).
- **Best Paced / Power-Efficient 60 FPS Presented (Demon Slayer 2)**:
  - **`G19-R09`** (`ZeroFG x2`, `FPS_LIMIT=30`, `TBUF_GW=0`, `BCn=CPU`, `ASTC=0`): **29.44 FPS** native gameplay → `45.6–60 FPS` presented (`fg_pace 1/2/3/4+ = 5/279/13/3`), **`4.71 W` avg**, `37.1°C`.
  - **`G19-R05`** (`ZeroFG x2`, `FPS_LIMIT=30`, `TBUF_GW=0`, `BCn=Auto`, `ASTC=0`): **29.32 FPS** native gameplay (`30.8 real_fps` → **`61.6 out_fps`**), `5.51 W` avg, `35.0–35.9°C`.
- **Memory Pressure Observation**:
  - With `ASTC=0` (`G19-R02`..`R10`), Demon Slayer 2 consumed `2097–2212 MiB` for images (`2821–2983 MiB` total); in `G19-R07` (`93.1s`), `MemAvailable` dropped to **`1083 MiB`**, triggering background pipeline compile throttling (`1 at once (was 4)`). With `ASTC=1` (`G19-R01`), images dropped to **`1002 MiB`** (`1942 MiB` total).
- **FC27 (`G19-R11`)**: `37.2s`, `58.46 FPS` native gameplay (`59.4 real_fps` → **`119.8 out_fps`** with `ZeroFG x2`, `fg_gpu=3.16 ms`, `drop=0`, `fg_pace 299/1/0/0`), `GPU p50 6.08 ms`, `707 MiB` total, `6.03 W` avg, `41.2–41.5°C`.
- **Hogwarts Legacy (`G19-R12`)**: `40.3s`, `35.69 FPS` native gameplay (`30.8 real_fps` → `62.6 out_fps` with `ZeroFG x2` toggled ON), `1024 MiB` total, `5.50 W` avg, `38.2–38.7°C`.

---

## 6. Regression & Release Readiness Assessment

- **FC27 (`0100C49025D3E000`)**: Short `37.2s` smoke test passed (`0` crashes, `clip-emu effective=0`), but **a full-match regression run is still required** before closing IC-G19.
- **Hogwarts Legacy (`0100F7E00C70E000`)**: `40.3s` compatibility run passed (`0` crashes, `clip-emu effective=0`).
- **Zelda BOTW (`01007EF00011E000`) & Stray (`010075101EF84000`)**: **UNTESTED** on `0.21.1-icg19-clipemu` (`0` logs).
- **153/153 Profiles**: Preserved in APK (`verify_apk.py PASS`) and `launcher.xml` per-game configs preserved.
- **Recommendations**:
  1. **Do NOT close IC-G19 yet** (pending FC27 full-match regression, BOTW/Stray regression, and controlled visual flicker check).
  2. **Keep `DM_VK_MALI_CLIP_EMU=0` by default** (experimental, opt-in per-game for Demon Slayer 2).
  3. **Do NOT begin Operation Guardian** until IC-G19 gates pass.
