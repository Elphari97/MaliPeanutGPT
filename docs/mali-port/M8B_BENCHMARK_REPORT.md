# M8B Integrated Benchmark Report — FC27 on Stock Mali-G925

- **Device**: Xiaomi 15T Pro (Dimensity 9400+, ARM Mali-G925 stock driver)
- **Title**: EA SPORTS FC 27 (`0100C49025D3E000`, v589824, `v-c1eff1d2d8c1`, 60 FPS cap, no `env.txt`)
- **Power Method**: Non-root `BatteryManager.BATTERY_PROPERTY_CURRENT_NOW` + `EXTRA_VOLTAGE` sampled at ~1 Hz with USB **disconnected** (`charging=0`).

## Cross-Build Comparison (Measured on Device)

| Build | Key Changes | Session Avg Power | Gameplay Power (>=45 FPS) | Peak Power | Gameplay FPS (win) | GPU p50 / p90 (ms) | Texture Prepare (`gw_up`) | Crashes |
|---|---|---|---|---|---|---|---|---|
| **RC1 (`03dc1b16`)** | 0.1.9 + M6G default | `N/A` (USB on) | `N/A` | `N/A` | `53.3–56.0` (10m drift) | `12.7–14.6 / 14.8–15.9` | `115.0s` (`30,900` prep) | `0` |
| **`0.6-m8b-diag1`** (`0.50x`) | Power CSV + `res-diag:` | `6.36 W` | `6.96 W` | `8.99 W` | `52.5–56.4` | `12.3–13.0 / 14.9–15.1` | `19.67s` (`6,300` prep) | `0` |
| **`0.6-m8b-1`** (`1.0x`) | `DM_VK_MALI_GW_ROW_OPT=1` | `6.43 W` | `7.01 W` | `8.74 W` | `53.7–59.8` | `13.4–14.7 / 15.1–16.3` | `7.40s` (`6,900` prep) | `0` |
| **`0.6-m8b-2`** (`1.0x`) | + `DM_VK_PUSH_DELTA=1` (Mali) | `6.11 W` | `6.54 W` | `9.22 W` | `50.2–57.5` | `12.4–13.3 / 14.3–16.3` | `20.14s` (`10,500` prep) | `0` |
| **`0.6-m8b-1b`** (`1.0x`) | + Row-scoped pending check | **`6.03 W`** | **`6.48 W`** | **`7.86 W`** | `50.5–59.2` | `13.5–14.6 / 14.8–16.3` | `11.18s` (`7,500` prep, `3.18 GB` saved) | `0` |
| **`0.6-m8b-1e`** (`1.0x`, `595s`) | `DM_DIRTY_CHUNK=1` + `M6G HOST_CACHED=1` | `N/A` | `5.91 W` (`>=40 FPS`) | `N/A` | `58.30` (`42.1` 1% low) | `12.58 / 14.67` (`18.47` p95) | `gw_up 2.3s`, `gw_sync 3.7s` | `0` |
| **`0.6-m8b-final`** (`1.0x`, `560s`) | + `MALI_BAR_OPT=1` + `MALI_TBDR_OPT=1` | `N/A` | `5.95 W` (`>=40 FPS`) | `N/A` | **`58.72`** (`43.5` 1% low) | **`12.31 / 14.01` (`15.26` p95)** | `bar_dedup 90,914`, `12` full bar/fr | `0` |

## Engineering Target Assessment

| Target | Goal | Current (`0.6-m8b-1b`) | Status |
|---|---|---|---|
| Sustained FPS | `58–60 FPS` | `55–59 FPS` (peaks `59.2–59.8 FPS`) | Partial |
| 1% Low FPS | `45–50 FPS` | `27–37 FPS` (transition `8.7`) | Partial |
| GPU Busy p50 / p90 | `10–11` / `<=13 ms` | `13.5–14.6` / `14.8–16.3 ms` | Needs GPU/res-scale work |
| Discharge Power | `~4.0 W` | **`6.48 W` gameplay (`6.03 W` avg)** | Improved `-0.5 W` (`-1.1 W` peak), not yet `4 W` |
| Sustained Battery Temp | `< 40°C` | `36.9 -> 37.6°C` (2m); `43.6°C` (10m RC1) | Short-run `<40°C`; 10m Gate H still warm |
| Stability | `0` crashes | **`0` crashes / `0` `SIGSEGV`** | **PASSED** |

## Pending Device Benchmarks

- **Gate G** (Manager Mode) & **Gate K** (Prepare Pause/Resume): **PENDING**.
- **M8B-0C CPU Affinity A/B** (`Auto` vs `Balanced` / `Efficiency` / `Performance`) and **M8B-0D Pitch-Edge Flicker (`DM_VK_NANSCAN=1`)**: **PENDING** user capture.
