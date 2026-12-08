# IC-G19 Final Validation Report — Operation Infinity Castle

- **Date**: `2026-12-07`
- **APK**: `.mali-dev/artifacts/MaliPeanutGPT-0.21.1-icg19-clipemu-nativepack-debug.apk` (`SHA-256: A95CB7520864E576ACFCA2A9E8BD3A3AF0E4F7D6333317613418CC5F3EF9FDA8`, `153/153` profiles, `Generic host: True`)
- **Commit**: `8ee1d468d0b2` (`operation-hyrule-ii`)
- **Device**: Xiaomi 15T Pro (`Mali-G925-Immortalis MC12`, Stock Vulkan `1.3.278` `v1.r49p1-03bet0`)
- **Recommendation**: **READY TO CLOSE IC-G19 / OPERATION INFINITY CASTLE** (pending explicit Project Owner approval).

---

## 1. Gate-by-Gate Verdicts

| Gate | Title | Verdict | Duration / Frames | Key Metrics & Visual Confirmation | Log Reference |
|---|---|---|---|---|---|
| **Gate A** | EA SPORTS FC 27 (`0100C49025D3E000`) | **`PASS`** | `617.4s` (`35,400+` frames) | `clip-emu=0`, `TBUF_GW=0`, `FG=OFF`, `ASTC=1`, `FSR1`. **57.74 FPS** avg / **59.92 FPS** med (`p50=16.69 ms`, `GPU p50=11.82 ms`), `5.07 W` avg, `35.2→39.8°C`, `1723 MiB`, **0 crashes**. | `0100C49025D3E000-20261207-140310.log` |
| **Gate B** | Zelda BOTW (`01007EF00011E000`) | **`PASS`** | `369.2s` (`9,600+` frames) | Initial clean-install run (`142108.log`) lacked `DM_VK_MALI_PASS_DUP_NULL=1` (`on=0`, missing skin). With `DM_VK_MALI_PASS_DUP_NULL=1` (`142531.log`), `M11C dup_diag: on=1, dropped=128280/128280`, `classic_rp=1`, `clip-emu=0`, `TBUF_GW=0`. **24.51 FPS** gameplay avg, `2235 MiB`, **0 crashes**. | `01007EF00011E000-20261207-142531.log` |
| **Gate C** | Stray (`010075101EF84000`) | **`PASS`** | `324.3s` (`11,100+` frames) | `clip-emu=0`, `TBUF_GW=0 (0 hits)`, `classic_rp=1`, `ASTC=1`, `FG=OFF`. **29.65 FPS** gameplay avg (`GPU p50=31.91 ms`), `1103 MiB`, `38.4→41.4°C`, **0 crashes**, matches H2B baseline. | `010075101EF84000-20261207-144802.log` |
| **Gate D** | Demon Slayer 2 (`0100AD80208A8000`) | **`PASS`** | `D1: 61.0s`, `D2: 122.7s`, `D3: 97.1s` | **D1** (`TBUF_GW=0, FG=OFF`): `128/128` ok, user observed **flicker**. **D2** (`TBUF_GW=0, ZeroFG x2`): `256/256` ok, **less flicker**. **D3** (`TBUF_GW=1, ZeroFG x2`): `256/256` ok (`avg=0.27 ms`), `4` `tbuf gw` hits, `27.6→60.2 FPS` (`fg_pace 4/292/4/0`), **NO FLICKER** (user-confirmed), **0 crashes**. | `0100AD80208A8000-20261207-145502.log`, `-145647.log`, `-145909.log` |

---

## 2. Key Technical Findings

1. **Zero-Regression on Existing Titles**: `DM_VK_MALI_CLIP_EMU=0` (default) kept `[clip-emu] effective=0` across FC27, BOTW, Stray, and Hogwarts Legacy (`0` overhead, `0` crashes, `153/153` profiles preserved).
2. **ClipDistance Emulation Stability**: Across all 13 Demon Slayer 2 runs (`G19-R01..R10` + `D1..D3`), `pstate_fill()` achieved **100% PSO compilation success** (`128/128` in standard runs, `256/256` in extended D2/D3 runs, `0` failures, `0` refusals, `0` crashes).
3. **Root Cause of Demon Slayer 2 White-Screen Flicker (Solved by Gate D)**:
   - Gate D1 (`TBUF_GW=0, FG=OFF`) flickered; Gate D2 (`TBUF_GW=0, FG=ON`) flickered less; Gate D3 (`TBUF_GW=1, FG=ON`) **eliminated flicker completely**.
   - Unlike Stray/FC27 (where `TBUF_GW=1` caused read-in-place hazards), Demon Slayer 2's UE5.3.2 texel-buffer writes (`4` `tbuf gw` hits in D3) require `DM_VK_TBUF_GW=1` per-game so subsequent reads do not observe stale CPU memory. Keep `DM_VK_TBUF_GW=0` globally and set `DM_VK_TBUF_GW=1` per-game for Demon Slayer 2.

---

## 3. Remaining Known Limitations

1. **Bounded Scope**: `DM_VK_MALI_CLIP_EMU=1` supports static plane 0, single-sample, no GS/TCS/TES, no `CullDistance`, no `EarlyFragmentTests`.
2. **Nonfinite `NaN` ClipDistance**: Smooth-varying `NaN` values are not discarded on ARM Mali `r49p1` (`IC_G19A_SPIRV_LOWERING_REPORT.md`).
3. **Optional D4 Not Run**: `ASTC=1` + `ZeroFG x2` + `TBUF_GW=1` on Demon Slayer 2 was not tested in combination; `ASTC=0` is the validated D3 configuration.
4. **Adreno/Turnip Hardware**: Capability isolation verified by code audit (`vka_dev.c:346-350`); physical Adreno hardware unavailable (non-blocking).

---

## 4. Closure & Next-Phase Recommendation

All mandatory gates (**Gate A FC27**, **Gate B BOTW**, **Gate C Stray**, **Gate D Demon Slayer 2**) have **PASSED**.
- **Requesting Project Owner approval** to close **IC-G19 / Operation Infinity Castle** (and tag the validated checkpoint) before transitioning to **Operation Guardian** → **Community Preview**.
