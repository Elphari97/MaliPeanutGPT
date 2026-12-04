# Operation Fidelity Phase 1 — Controlled FC27 & Regression Benchmark Report

- **Date**: `2026-12-04`
- **Device**: Xiaomi 15T Pro (Dimensity 9400+, Mali-G925 Immortalis MC12, ARM proprietary `r49p1`, Vulkan `1.3.278`, `120.38 Hz` panel)
- **Build**: `MaliPeanutGPT-0.9-fidelity-zerofg-debug.apk` (`47deec88`, SHA-256 `B95B87CA3B39DB18608B100841FAB0D81283FE528629C5A7F8CC10C6ED358B73`)
- **Conditions**: Device unplugged (`charging=0`), FC27 native `1x` (`1280x720`), `ASTC 4x4`, `BCn Decoder = GPU`, `BCn Alias = OFF`, `Mali Policy = Performance`.
- **Measurement Scope Note**: Per user time constraint, each FC27 run was ~3 minutes (~2,877–3,394 frames) rather than 2 full 10-minute matches.

---

## 1. FC27 Controlled Comparison (Unplugged, `charging=0`)

| Metric | Native 60 FPS (`FG OFF`) | Native 30 FPS (`FG OFF`) | ZeroFG x2 (`Zero Full`, `30->60`) |
|---|---|---|---|
| **Log ID** | `163052` | `162905` | `162659` |
| **Real FPS (CSV med / avg)** | `59.87` / `56.79` | `30.03` / `35.89` | `29.89` / `29.46` |
| **Presented Output FPS** | `59.87` (`59.1` pace) | `30.03` (`30.0` pace) | `59.7` (`real=2722, gen=2721, drop=0`) |
| **Real Frame Time `p50 / p90 / p95 / p99` (ms)** | `16.70 / 23.16 / 27.07 / 42.77` | `33.30 / 33.79 / 42.19 / 45.46` | `33.24 / 36.66 / 40.51 / 49.65` |
| **Display Refresh Pacing (`fg_pace 1/2/3/4+`)** | N/A | N/A | `0/300/0/0` (steady), `0/299/1/0`, `3/294/2/1` |
| **GPU Busy `p50 / p90` (ms)** | `12.01 / 15.05` | `14.28 / 18.54` | `14.27 / 18.79` |
| **FG GPU Execution Time** | N/A | N/A | `7.74 ms` (`Zero Full`; `2.65–3.30 ms` in `ReallyZero` `162008`) |
| **Average Power (W)** | **`5.46 W`** (`n=60`) | **`4.06 W`** (`n=80`) | **`4.30 W`** (`n=105`) |
| **Peak Power (W)** | `8.65 W` | `6.66 W` | `7.21 W` |
| **Energy / Real Frame** | `91.2 mJ` | `135.2 mJ` | `146.0 mJ` |
| **Energy / Displayed Frame** | `91.2 mJ` | `135.2 mJ` | **`72.9 mJ`** |
| **Battery Temp Progression (°C)** | `37.0 -> 38.1°C` | `35.9 -> 37.0°C` | **`35.9 -> 35.9°C`** |
| **Crashes** | `0` | `0` | `0` |

### Key Conclusions
1. **Power & Thermal**: `ZeroFG x2` reduced average device power by **`-1.16 W` (`-21.2%`)** compared to Native 60 FPS (`4.30 W` vs `5.46 W`), adding only `+0.24 W` over Native 30 FPS (`4.06 W`), and held battery temperature flat at `35.9°C`.
2. **Display Pacing**: `DM_VK_FG_GRID=1` + 4ms gen deadline headroom achieved **`0/300/0/0`** exact 2-refresh (`16.6 ms`) pacing on the `120.38 Hz` panel with **`drop=0`**.
3. **Visual & Latency Trade-off**: As expected for bidirectional 30->60 FPS interpolation, `ZeroFG x2` adds ~1–1.5 real-frame intervals (~33–50 ms estimated display latency; not hardware photon-measured) and exhibits minor micro-warping on fast 30 Hz camera pans compared to native 60 FPS rendering. User perception confirmed reduced stuttering over initial build, though not identical to native 60 FPS.

---

## 2. Compatibility Regression (Gates D & F, `FG OFF`, `charging=0`)

| Game | Log ID | Result | Power / Temp | Crashes |
|---|---|---|---|---|
| **Stray** | `163215` | Median `30.02 FPS`, `gpu_busy p50=14.34 ms`, `ASTC 4x4` active | `4.13 W`, `38.4°C` | `0` |
| **BOTW** | `163310` | Median `26.85 FPS` (`avg=37.29`), M11C `dup_diag on=1` (`8046/8046` dropped, `both_active=0`), `ASTC 4x4` active | `4.00 W`, `38.4°C` | `0` |
