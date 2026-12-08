# M9C-D+ — Extended ASTC 4x4 Validation Report

**Branch**: `m9c-operation-texture-compression`
**Baseline Checkpoint**: `c14b5597` (`tag: m9c-d-astc4x4-smoke-validated`)
**APK**: `MaliPeanutGPT-0.8-m9c-d-test-debug.apk` (`dev.nxnative.peanutmali.m9b4.test`, `129,121,349` B, SHA-256 `FE5DE197060B9CCC2D826B2EBB1E2078CFEA84F572DF056582A848F5B11945E2`, `153/153` profiles)
**Device**: Xiaomi 15T Pro (`2506BPN68G`), Dimensity 9400+, Mali-G925-Immortalis MC12 (`v1.r49p1-03bet0`), Stock Vulkan 1.3.278

---

## 1. M9B-4 Alias Regression Suite (4 Modes)

| Mode | `DM_VK_MALI_BC_ALIAS` | `DM_VK_MALI_BC_DECODE` | Result | Notes |
|---|---|---|---|---|
| **Legacy OFF** | `0` | `1` (GPU) | **7/7 PASS** | `same-CB draw PASS`, `4488x4488 synthetic atlas PASS`, `suite passed` |
| **Alias ON + CPU** | `1` | `0` (CPU) | **6/7 PASS** | `1..6 PASS`; `4488x4488 synthetic atlas FAIL` (pre-existing `mali_bc_alias_ordered_locked` behavior) |
| **Alias ON + GPU** | `1` | `1` (GPU) | **6/7 PASS** | `1..6 PASS`; `4488x4488 synthetic atlas FAIL` (pre-existing `mali_bc_alias_ordered_locked` behavior) |
| **Alias ON + Auto** | `1` | `2` (Auto) | **6/7 PASS** | `1..6 PASS`; `4488x4488 synthetic atlas FAIL` (pre-existing `mali_bc_alias_ordered_locked` behavior) |

---

## 2. ASTC 4x4 Decoder Independence (`DM_VK_MALI_TEX_OUTPUT=1`)

Short FC27 boot+menu runs (`prep=300`, `DM_VK_BC_PROF=1`):

| Decoder Mode | `cpu_calls` | `gpu_calls` | ASTC `elig` | ASTC `transcodes` | `alloc` vs `uncomp_est` | `saved` | Fallbacks (`scr`/`disp`) |
|---|---|---|---|---|---|---|---|
| **CPU (`mode=0`)** | `1,332` (`713.1 ms`) | `0` | `634` | `1,332` | `55.03 MB` / `216.70 MB` | `161.68 MB` | `0 / 0` |
| **GPU (`mode=1`)** | `0` | `1,332` (`361.4 ms` rec) | `634` | `1,332` | `55.03 MB` / `216.70 MB` | `161.68 MB` | `0 / 0` |
| **Auto (`mode=2`)** | `1,006` (`60.9 ms`) | `326` (`362.5 ms` rec) | `634` | `1,332` | `55.03 MB` / `216.70 MB` | `161.68 MB` | `0 / 0` |

---

## 3. Controlled FC27 60-Minute In-Game A/B Benchmark (LIV vs MUN, Anfield, Unplugged)

- **Settings**: `Native 1.0x`, `Balanced`, `60 FPS`, Stock Mali driver, `GPU BCn decoder` (`mode=1`), `Alias OFF` (`0`), `DM_VK_BC_PROF=1`.
- **Run A (`TEX_OUTPUT=0`)**: [0100C49025D3E000-20261203-045825.log](../../.mali-dev/m9c-checks/run_A/0100C49025D3E000-20261203-045825.log) (`417.0 s`, `23,100` frames)
- **Run B (`TEX_OUTPUT=1`)**: [0100C49025D3E000-20261203-051141.log](../../.mali-dev/m9c-checks/run_B/0100C49025D3E000-20261203-051141.log) (`437.9 s`, `23,700` frames)

| Metric | Run A (`TEX_OUTPUT=0`, Uncompressed) | Run B (`TEX_OUTPUT=1`, ASTC 4x4) | Delta / Assessment |
|---|---|---|---|
| **Gameplay Avg FPS (`>=45fps` win)** | `58.55 FPS` (`69` win) | `58.59 FPS` (`70` win) | `+0.04 FPS` (identical) |
| **Gameplay 1% Low / p99 (`>=45fps`)** | `30.76 FPS` / `29.52 ms` | `28.75 FPS` / `31.98 ms` | `-2.01 FPS` / `+2.46 ms` |
| **Session Cumulative FPS / 1% Low** | `55.13 FPS` / `10.09` | `54.23 FPS` / `9.30` | `-0.90 FPS` |
| **Gameplay `>40ms` Hitches / 1k** | `2.85` (`59 / 20,699`) | `3.86` (`81 / 20,999`) | `+1.01 / 1k` |
| **GPU Busy (`med_p50` / `med_p95`)** | `12.49 ms` / `13.94 ms` | `12.54 ms` / `13.92 ms` | Identical |
| **CPU Replay Recording (final win)** | `10.52 ms` (`18.63 us/draw`) | `14.17 ms` (`27.09 us/draw`) | Higher in Run B final window |
| **BCn VRAM (`mem_cur` / `mem_peak`)** | `1,431.0 MB` / `1,436.1 MB` | `1,114.5 MB` / `1,169.2 MB` | **`-316.5 MB` / `-266.9 MB` (`-18.6%`)** |
| **Total Process Footprint** | `3,777 MiB` | `3,419 MiB` | **`-358 MiB` (`-9.5%`)** |
| **ASTC `elig` / `inel`** | `0` / `0` | `1,771` / `4,378` (`use=8,740`) | `71.2%` excluded (sparse pools) |
| **ASTC Transcodes / `rep` / Temp Peak** | `0` | `4,603` / `410` / `20.00 MB` | `rec=10.16 ms`, `sync=1.99 ms`, `0` scr/disp fb |
| **ASTC `alloc` vs `uncomp_est`** | — | `91.51 MB` vs `359.22 MB` | **`267.70 MB` saved (`-74.5%` on eligible)** |
| **Gameplay Power (`>=40fps`)** | `5.25 W` (`89.5 mJ/frame`) | `5.51 W` (`93.8 mJ/frame`) | `+0.26 W` (confounded by start temp) |
| **Battery Temp (`start -> peak`)** | `34.4°C -> 38.4°C` | `37.2°C -> 40.9°C` | Run B started `+2.8°C` warmer |
| **`[RED]` Lines** | `16` | `19` (`+3` ASTC view/copy) | Needs view-list / `copy_t2t` guard |
| **Visual Rendering** | Clean (Run A screenshots) | Clean (`hình ảnh ko lỗi`) | `0` crashes, `0` visual glitches |

---

## 4. Honest Engineering Assessment

1. **Memory**: ASTC 4x4 delivers a **real, verified `-358 MiB` (`-9.5%`) total process footprint reduction** and **`-266.9 MB` (`-18.6%`) peak BCn VRAM reduction** (`267.70 MB` saved on `1,771` eligible dense textures). Total savings are bounded because **`71.2%` (`4,378`) of match BCn textures live in sparse pools**, which are currently excluded.
2. **Visual Quality & Stability**: `0` crashes, `0` ASTC encoder fallbacks, and clean visual output across 60 in-game minutes. However, extended validation uncovered **3 new `[RED]` warnings**:
   - `VkFormat 158` (`ASTC_4x4_SRGB`) and `157` (`ASTC_4x4_UNORM`) requested uncompressed `RGBA8` (`43`/`37`) views (safely viewed in own ASTC format).
   - `copy_t2t` (`0x46 -> 0x46`) into `VkFormat 158` (`ASTC_4x4_SRGB`) cannot blit directly and fell back to draw warning.
3. **Performance & Power**: Gameplay FPS (`58.55` vs `58.59 FPS`) and GPU busy (`12.49` vs `12.54 ms`) are **neutral**. Run B showed `+0.26 W` (`5.51 W` vs `5.25 W`), which is **confounded by starting `+2.8°C` warmer** (`37.2°C` vs `34.4°C`, peaking `40.9°C`), but demonstrates that **dense-only ASTC 4x4 alone does not produce an automatic power win** in FC27 without also addressing sparse textures and higher compression ratios (`6x6`/`8x8`) or temperature-matched retesting.
4. **Next Gate Recommendation**:
   - Fix the 3 ASTC view-format / `copy_t2t` `[RED]` edge cases before enabling ASTC 4x4 broadly.
   - Keep `DM_VK_MALI_TEX_OUTPUT=0` by default until authorized to proceed to `M9C-E..I` (sparse-pool ASTC / 6x6 / 8x8 / UI).
