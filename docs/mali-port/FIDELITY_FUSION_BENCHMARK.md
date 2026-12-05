# Operation Fidelity — Fusion Benchmark (`GU-G`)

- **Device**: Xiaomi 15T Pro (Dimensity 9400+, Mali-G925-Immortalis MC12, stock Vulkan `1.3.278` `r49p1`)
- **Game**: EA SPORTS FC 27 (`0100C49025D3E000`, Handheld Mode `1280x720` base, ASTC 4x4)

---

## Measured Device Runs (`2026-12-05`)

| Run | Render | SR Target | SR Engine | FG Engine | Real -> Out FPS | `sr_gpu` | `fg_gpu` | `fg_pace` (1/2/3/4+) | SR VRAM | Power (`chg`) |
|---|---|---|---|---|---:|---:|---:|---|---:|---|
| `084614.log` | `1.0x` (`1280x720`) | `Screen` (`2276x1280`) | `SGSR 1` | `OFF` | `60.0–60.1` | `0.50–0.59 ms` | — | — | `0 KB` | *(mixed `chg=1..0`)* |
| `084752.log` | `0.75x` (`960x540`) | `Screen` (`2276x1280`) | `FSR 1` | `ZeroFG` (`30→60` / `40→60`) | `30.8 -> 59.7` / `38.8 -> 59.7` | `2.30 ms` | `3.20–4.72 ms` | — | `34,140 KB` | **`4.55 W`** (`70` rows, `chg=0`) |
| `090131.log` | `0.75x` (`960x540`) | `Game Native` (`1280x720`) | `FSR 1` | `ZeroFG` (`30→60`) | `29.6 -> 60.3` | `1.77 ms` | `5.75 ms` | `0/300/0/0` | `21,600 KB` | *(plugged `chg=1`)* |
| `090131.log` | `0.75x` (`960x540`) | `Screen` (`2276x1280`) | `FSR 1` | `ZeroFG` (`30→60`) | `30.6 -> 60.1` | `1.79 ms` | `5.53 ms` | `0/300/0/0` | `34,140 KB` | *(plugged `chg=1`)* |

---

## Key Findings & Pending Matrix Items

1. **`Game Native (1.0x)` Memory Savings**: `960x540 -> 1280x720` (`FSR 1`) uses `21,600 KB` intermediate VRAM vs `34,140 KB` for `Screen` (`2276x1280`) (`-12.5 MB`), while `SGSR 1` direct-to-screen uses `0 KB`.
2. **Fusion Stability**: `Render (0.75x) -> ZeroFG (960x540, out_fmt=64) -> FSR 1 (1280x720 / 2276x1280) -> Present` ran at **`60.1–60.3 FPS`** with **`drop=0`** and **`0/300/0/0`** vsync pacing (`0` crashes).
3. **Incomplete Matrix Cells**: Isolated 3-min `charging=0` power runs for `0.75x + Game Native + SGSR 1 + ZeroFG 30→60`, `0.5x + Game Native + SGSR 1 + ZeroFG 30→60`, `LSFG`, and `Docked Mode` remain unmeasured separately.
