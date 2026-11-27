# M6F.5 — Controlled A/B & Extended Validation Benchmark

## 1. Test Environment

- **Device**: Xiaomi 15T Pro (Dimensity 9400+, ARM Mali-G925-Immortalis MC12, Android 17 / SDK 37, stock Vulkan `1.3.278`).
- **Title**: EA SPORTS FC 27 (`0100C49025D3E000`).
- **Baseline Flags**: `DM_VK_MALI_STAGING=1`, `DM_VK_MALI_HOST_CACHED=0`, `DM_VK_MALI_READBACK_OPT=1`, `DM_VK_MALI_OPT_SCOPE=0`, `DM_VK_MALI_ROBUST_ACCESS=1`, `DM_VK_MALI_FAULT_TRACE=0`, `DM_VK_MALI_UPLOAD_OPT=1`.

## 2. Selftest Verification (`m6f-arch2`)

- `selftest_arch2.log` (`Settings → Graphics selftest`): **11/11 Mali selftests PASS** (`m5d` 5 + `m6b` 2 + `m6c` + `m6d` + `m6e` + `m6f`).

## 3. Controlled A/B Benchmark (Short Matched Kick Off Windows)

| Metric (Active Gameplay `draws >= 200`) | Config A (`ARCH_OPT=0`) | Config B1 (`m6f-arch`, `cp=0, chunk=0`) | Config B2 (`m6f-arch2`, `cp=0, chunk=150`) |
|---|---:|---:|---:|
| Active windows / frames | `28` / `~4,206` | `33` / `~4,810` | `23` / `~3,394` |
| FPS (active avg) | `29.26` | `28.95` | `29.21` |
| Longframes / 1000 active | `112.7` (`474`) | `106.2` (`511`) | **`102.2` (`347`, `-9.3%`)** |
| GPU busy p50 / p90 (ms) | `19.08 / 29.83` | `21.67 / 30.13` | `19.38 / 29.70` |
| RecToGPU p50 / p90 (ms) | `26.61 / 35.16` | `35.61 / 45.44` | `31.26 / 41.70` |
| Recording total (ms/f) | `12.24` | `13.40` | `14.00` |
| Draws / frame | `492.1` | `490.1` | `507.6` |
| Passes / frame | `47.3` | `42.3` | **`41.8` (`-11.6%`)** |
| Submits / frame | `3.99` | `1.26` | `3.15` |
| `pass_splits_avoided` | `0` | `23,801` | `6,817` |
| Thermal status / headroom min | `0` / `0.23` | `0` / `0.31` | **`0` / `0.33`** |
| GPU fatal / MTK suppress / stalls | `0 / 0 / 0` | `0 / 0 / 0` | `0 / 0 / 0` |

## 4. Two-Match Extended Validation (`m6f-arch2`, `ARCH_OPT=1`)

Log: `m6f_2match_arch_opt1.log` (`234` windows, `34,265` frames, `220` active windows):
- **Stability & Faults**: `0 GROUP_ERROR_FATAL`, `0 MTK_SUPPRESS_DEVICE_LOST`, `0 VK_ERROR_DEVICE_LOST`, `0 fence stall`, `0 OOM`.
- **Thermal**: `Thermal Status: 0`, `headroom min 0.36`, post-run HAL `SKIN=43.0°C`, `BATTERY=43.0°C`, `GPU=52.65°C`.
- **Render-Pass & Sync**: `64,029` mid-pass splits avoided; `42.0` passes/frame (vs M6E `52.0`), `2.85` submits/frame, `92.0` part_submits/frame, `81.9` barriers/frame.
- **Timings**: `FPS avg 29.20`, `GPU busy p50/p90 16.25/22.60 ms`, `RecToGPU p50/p90 30.24/36.44 ms`, `recording 13.63 ms/f`, `longframes 114.7/1k` (user noted late-session 1% low/stutter with warm `43.0°C` skin and an unspecified minor user tweak).
- **Bandwidth & Metadata**: `bytes_to_gpu 13.16 MB/frame` (`450,790.39 MB` total, M6E avoided `2,613,623.56 MB`), `bytes_from_gpu 0.181 MB/frame` (`6,211.04 MB` total), `M6D auth` peak `1,702 / 8,192` (`0` evictions).

## 5. Decision Gate

- `DM_VK_MALI_ARCH_OPT` remains **default `0`** (`m6f-overdrive`), preserving FlowState production defaults. No `v0.3-Overdrive` release is issued.
