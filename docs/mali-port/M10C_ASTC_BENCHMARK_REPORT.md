# M10C-5 — ASTC 4x4 A/B Benchmark Report (Gate F)

**Date**: `2026-12-04`  
**APK**: `MaliPeanutGPT-0.8-m10c-texture-control-debug.apk` (`dev.nxnative.peanutmali.m9b4.test`, SHA-256 `D4A508A8...`)  
**Device**: Xiaomi 15T Pro (`2506BPN68G`, Dimensity 9400+, `Mali-G925-Immortalis MC12`, `v1.r49p1-03bet0`)  
**Title**: EA SPORTS FC 27 (`0100C49025D3E000`), `1.0x`, `60 FPS`, `FG OFF`, `BCn Alias = OFF` (`0`), `Classic RP = 1`, `HOST_CACHED = 1`, `DM_VK_BC_PROF = 1`.

---

## 1. Controlled A / B / C Comparison

| Metric | Case A (`CPU + Uncompressed`) | Case B (`GPU + Uncompressed`) | Case C (`GPU + ASTC 4x4`) |
|---|---|---|---|
| **Log** | `142549.log` (`325s`, `19,006` fr) | `143436.log` (`500s`, `29,594` fr) | `145031.log` (`735s`, `41,868` fr) |
| **`[mali-diag] effective`** | `bc=0, alias=0, tex=0, astc_active=0` | `bc=1, alias=0, tex=0, astc_active=0` | `bc=1, alias=0, tex=1, astc_active=1` |
| **Gameplay Avg FPS (`>=45`)** | `59.39 FPS` (`n=302`) | **`59.51 FPS`** (`n=470`) | `59.03 FPS` (`n=633`) |
| **Gameplay 1% Low** | `46.11 FPS` | **`47.27 FPS`** | `47.19 FPS` |
| **Session Avg FPS / Pace Med** | `57.58` / `60.00 FPS` | `57.86` / `59.90 FPS` | `55.38` / `59.80 FPS` |
| **GPU Busy `p50 / p90`** | `12.60 / 14.20 ms` | `12.70 / 14.50 ms` | `12.80 / 14.10 ms` |
| **Replay Recording (med)** | `10.75 ms` | `13.15 ms` | `13.90 ms` |
| **Unplugged Power / Energy** | `6.16 W` / `103.8 mJ/fr` (`n=325`) | `6.02 W` / `101.2 mJ/fr` (`n=496`) | **`5.68 W`** / **`96.3 mJ/fr`** (`n=735`) |
| **Battery Temp (`start -> end`)** | `35.6 -> 39.2°C` | `38.6 -> 42.8°C` | `39.1 -> 44.0°C` |
| **BCn Decode Calls / Time** | `39,000` CPU (`4,487.7 ms`, `s16=5`) | `43,859` GPU (`413.0 ms` rec, `s16=0`) | `47,134` GPU (`615.9 ms` rec, `s16=0`) |
| **BCn VRAM (`cur / peak`)** | `1,429.9 / 1,454.0 MB` | `1,421.4 / 1,463.2 MB` | **`1,158.9 / 1,159.5 MB`** (**`-20.8%` peak**) |
| **ASTC `elig / inel / transcodes`** | — | — | `2,208 / 4,493 / 5,504` (`saved 245.61 MB`) |
| **Crashes / Visual Errors** | `0` / `0` | `0` / `0` | `0` / `0` |

*(Case D `CPU + ASTC 4x4` was previously verified in M9C-D+ `1,332` transcodes / `0` fallbacks; not re-run in M10C.)*

---

## 2. Key Analysis

1. **Memory**: `ASTC 4x4` reduced peak BCn VRAM by **`303.7 MB` (`-20.8%`)** (`1,463.2 -> 1,159.5 MB`), saving **`245.61 MB` (`-74.5%`)** on `2,208` eligible dense textures (`84.20 MB` vs `329.81 MB`). `4,486` sparse-pool textures remain ineligible (`use=4,486`).
2. **Performance & Power**:
   - `GPU + Uncompressed` (Case B) eliminated all `4.49 s` of CPU BCn decode stalls (`s16=5 -> 0`) and achieved the highest 1% low (`47.27 FPS`).
   - `GPU + ASTC 4x4` (Case C) maintained **`59.03 FPS`** (`47.19` 1% low) and measured **`5.68 W`** (`96.3 mJ/frame`, `-5.6%` vs Case B `6.02 W`) across a 12-minute unplugged match despite starting at `39.1°C`.
3. **Repeated BCn / ASTC Work (Operation 4W Candidate)**:
   - `rep=23,736..28,251` BCn decodes reflect recurring `copy_bt` / dynamic `sparse` pool updates; `rep=414` ASTC transcodes (`7.5%` of `5,504`) are a valid future **Operation 4W** deduplication target.
