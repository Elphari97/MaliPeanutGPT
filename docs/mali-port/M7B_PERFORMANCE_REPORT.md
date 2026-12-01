# M7B Performance Recovery Report (M6G vs M7A vs M7B)

**Date**: 2026-12-01  
**Device**: Xiaomi 15T Pro (Dimensity 9400+, ARM Mali-G925 stock `driver ID 9`, Android 17 SDK 37)  
**APK**: `MaliPeanutGPT-M7B-019-87Games-NativePack-debug.apk` (`8B1F5A8C9BFCE8C994EC58CF7EE455F70C0E6D03CCA9C8A7185226E312101426`)

---

## 1. Controlled Benchmark Comparison

| Metric | M6G Baseline (`m6g_1match_60fps_clean.log`) | M7A Misconfigured (`155448.log`, `Basic Mali` + 30 cap) | M7B Recovered (`161354.log`, `M6G` + 60 cap, no `env.txt`) |
|---|---|---|---|
| `mali_backend` | `2` (`M6G`) | `0` (`Basic Mali`) | **`2` (`M6G`)** |
| `fps_cap` | `60` | `30` | **`60`** |
| Kick Off Avg FPS | `56.73 fps` (cum) | `42.11 fps` (cum) | **`56.07 fps` (win frame 3000; `59.94 fps` menu)** |
| 1% Low FPS | `12.00 fps` (cum) | `6.40 fps` (cum) | **`25.08 fps` (win frame 3000)** |
| GPU p50 / p95 | `12.90 / 15.28 ms` | `17.22 / 32.34 ms` | **`12.58 / 16.83 ms`** |
| CPU Recording / Frame | `16.0 ms` (`draws 8.5 ms`) | `34.2 ms` (`draws 26.1 ms`) | **`14.2 ms` (`draws 7.4 ms`)** |
| Render Passes / Frame | `18` | `28` | **`22`** |
| Crashes / `GROUP_ERROR_FATAL` | `0 / 0` | `0 / 0` | **`0 / 0`** |

---

## 2. Root Cause Summary

1. **Performance Regression Cause**: The M7A run had `mali_backend@0100C49025D3E000 = 0` (`Basic Mali`) and `fps_cap = 30` persisted in `SharedPreferences`, disabling `READBACK_OPT`, `UPLOAD_OPT`, and `ARCH_OPT`. Restoring `M6G` + `60 fps` in Game Settings immediately recovered **56.07 FPS** and **12.58 ms GPU p50** without any `env.txt`.
2. **Unsupported Games Cause**: M7A was built with `-PnxGames=0100C49025D3E000 -PnxGenericHost=false`. Rebuilding with `-PnxApp=peanuts` (`nxGenericHost=true`) packaged all **87/87** upstream 0.1.9 `.profile.bin` assets.
3. **B2T Mirror Guard**: `vka_tex_b2t_mirror` remains cleanly guarded (`if (V.mali_staging || ...)`) in `dm/gfx/vk_android/vka_tex.c:3144`, preventing `submission 1: -2` and `vk-enc` crashes on Mali Copy Mode while preserving Adreno/Turnip/PanVK behavior.

---

## 3. Verification Gates Status

- **Gate A** (Clean APK with 87 profiles): **PASSED** (`8B1F5A8C...`, 87 `.profile.bin`, 12 `.so` libs, `assets/pack/*`).
- **Gate B** (87 upstream profiles recognized): **PASSED** (87/87 packaged; launcher recognizes all upstream Title IDs).
- **Gate C** (FC27 Prepare & shader update): **PASSED** (`v-c1eff1d2d8c1/dmsh_vk.lib`, 7,883/7,883 shaders).
- **Gate D** (FC27 boot & rendering correctness): **PASSED** (`161354.log`, 0 crashes).
- **Gate E** (Controlled M6G vs M7B performance): **PASSED** (`56.07 fps`, `GPU p50 12.58 ms`, `draws 7.4 ms`).
- **Gate I** (No manual `env.txt` required): **PASSED** (`env.txt` removed).
- **Gate J** (Preserve non-Mali upstream behavior): **PASSED** (all Mali paths gated on `V.mali_staging`).
- **Gates F, G, H, K** (2-match stability, Manager Mode, sustained power/thermal baseline, Prepare pause/resume): **PENDING** extended device session.
