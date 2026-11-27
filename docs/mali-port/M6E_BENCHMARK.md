# M6E — Controlled A/B & 2-Match Verification Benchmark

- **Device**: Xiaomi 15T Pro (Dimensity 9400+, ARM Mali-G925-Immortalis MC12, stock Vulkan `1.3.278` `0xc401000`)
- **APK**: `peanut-mali-gpt-0100C49025D3E000-m6e-opt6-c345669-dirty-debug.apk` (`SHA-256: 90EDA56ECAD3F3E94267FF29387C612E60D1CAACD5B564AE3CC255F88BDB447F`)
- **FlowState Defaults Preserved**: `DM_VK_MALI_STAGING=1`, `HOST_CACHED=0`, `READBACK_OPT=1`, `OPT_SCOPE=0`, `ROBUST_ACCESS=1`, `FAULT_TRACE=0`

---

## 1. Selftest Results (`m6e-opt2`, `.mali-dev/logs/m6e/selftest_m6e_opt2.log`)

- **10/10 Mali selftests PASS** (`m5d` 5/5, `m6b` 2/2, `m6c readback-opt`, `m6d cross-frame-authority`, `m6e upload-opt` covering unchanged repeat, CPU write invalidation, GPU-auth preservation, pool reuse, and `UPLOAD_OPT=0` fallback): `graphics selftest returned 0: PASS`.
- Python unit tests (`test_android_games.py`, `test_vk_android_abi.py`): **9 passed, 6 skipped** (no C compiler / SPIRV-Tools on Windows).

---

## 2. Controlled Short A/B Gameplay (`m6e-opt6`, ~120 s Kick Off each)

| Metric | Config A (`UPLOAD_OPT=0`) | Config B6 (`UPLOAD_OPT=1`) | Delta |
|---|---|---|---|
| Log | `.mali-dev/logs/m6e/ab_configA_off.log` | `.mali-dev/logs/m6e/ab_configB6_on.log` | — |
| Frames (`pace` / `M5B`) | `~4,123` (`3,900` diag) | `~5,015` (`4,800` diag) | — |
| **`bytes_to_gpu` / frame** | `21.49 MB/f` (`83,812.14 MB`) | **`13.05 MB/f`** (`62,659.90 MB`) | **`-39.3%`** |
| `bytes_from_gpu` / frame | `0.312 MB/f` (`1,216.83 MB`) | **`0.212 MB/f`** (`1,016.03 MB`) | **`-32.1%`** |
| `M6E upload_opt` | Disabled | `2,726,565` hits, `16,911` dirty (`0.62%`), `326,685 MB` avoided | — |
| `M6D auth` CPU / frame | `0.49 ms/f` (`1,918.19 ms`) | **`0.32 ms/f`** (`1,521.31 ms`) | **`-34.7%`** |
| `Longframes` / 1k frames | `127.1 / 1k` (`524`) | **`111.7 / 1k`** (`560`) | **`-12.1%`** |
| `FPS` (avg / med) | `29.33 / 30.00` | `29.38 / 30.00` | Steady 30 cap |
| `GPU busy` p50 / p90 (med) | `20.15 / 29.00 ms` | `21.85 / 27.10 ms` | p90 `-1.90 ms` |
| `GROUP_ERROR_FATAL` (log + logcat) | `0` | `0` | **Clean** |

---

## 3. Final 2-Consecutive-Match Verification (`UPLOAD_OPT=1`)

Log: `.mali-dev/logs/m6e/m6e_2match_upload_opt1.log` (`~37,859` frames, 2 complete Kick Off matches + transitions + menu return).

| Metric | FlowState Baseline (`c345669`, 42,702 f) | M6E (`m6e-opt6`, `UPLOAD_OPT=1`, 37,859 f) | Delta vs FlowState |
|---|---|---|---|
| **`bytes_to_gpu` / frame** | `32.16 MB/f` (`1,370,093.50 MB`) | **`11.38 MB/f`** (`430,343.06 MB`) | **`-64.6%`** |
| **`bytes_from_gpu` / frame** | `0.800 MB/f` (`34,093.49 MB`) | **`0.212 MB/f`** (`8,005.26 MB`) | **`-73.5%`** |
| `M5C texprof` `gw_sync` / `gw_up` | `33,847 / 84,599 ms` (`42.9k` prep) | **`11,310 / 25,388 ms`** (`38.1k` prep) | **`-62% / -66%`** |
| `M6D auth` CPU / frame | `0.565 ms/f` (`24,062.75 ms`) | **`0.364 ms/f`** (`13,746.87 ms`) | **`-35.6%`** |
| `M6D auth` peak / evictions | `1,432 / 8,192` (`90.28 MB`), `0` evict | `1,745 / 8,192` (`99.29 MB`), `0` evict | Bounded |
| `Longframes` / 1k frames | `116.3 / 1k` | **`103.6 / 1k`** (`3,924`) | **`-10.9%`** |
| `FPS` (avg / med) | `29.16 / 30.00` | `28.82 / 30.00` (end `30.1`, thermal `0`) | Steady 30 cap |
| `memory maps` | — | `10,110 / 65,530` (`15%`, 4 KiB pages) | Bounded |
| `GROUP_ERROR_FATAL` / `MTK_SUPPRESS` / `fence-stall` / `OOM` | `0 / 0 / 0 / 0` | **`0 / 0 / 0 / 0`** | **PASS** |

- **Verdict**: **PASS** (`DM_VK_MALI_UPLOAD_OPT` remains default `0` until explicit user approval to flip).
- **Remaining Bottlenecks for M6F**: `dirty_scan` (`54.9 s` per `38.1k` prepares) and `VERTEX` (`~11.5 GB`) / `TEX_UP` (`~5.6 GB`) remain outside `UPLOAD_OPT=1` scope.
