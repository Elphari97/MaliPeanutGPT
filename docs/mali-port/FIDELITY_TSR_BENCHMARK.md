# Operation Fidelity — True Super Resolution Benchmark (`TSR-F`)

- **Device**: Xiaomi 15T Pro (Dimensity 9400+, Mali-G925-Immortalis MC12, stock Vulkan `1.3.278` `r49p1`)
- **Game**: EA SPORTS FC 27 (`0100C49025D3E000`, `FG=OFF`, `charging=0`)
- **Output Display**: `2276x1280` (letterboxed `16:9` on phone panel)

---

## Measured Device Runs (`2026-12-05`)

| Run | Render Scale | Input -> Output | SR Mode | FPS | `sr_gpu_ms` | `sr_cpu_ms` | Intermediate VRAM | Passes | Session Avg Power |
|---|---|---|---|---:|---:|---:|---:|---:|---:|
| `081947.log` | `1.0x` (Native) | `1280x720 -> 2276x1280` | `OFF` (`bypass=1`) | `60.0` | `0.00 ms` | `0.00 ms` | `0 KB` | `0` | `4.96 W` (15 samples) |
| `081621.log` | `0.75x` | `960x540 -> 2276x1280` | `OFF` / `FSR 1` / `SGSR 1` | `60.1–60.3` | `FSR1: 2.34–3.24 ms`, `SGSR1: 2.51 ms` | `0.09–0.35 ms` | `FSR1: 34,140 KB`, `SGSR1: 0 KB` | `2` / `1` | *(see `power-081621.csv`)* |
| `081810.log` | `0.5x` | `640x360 -> 2276x1280` | `OFF` / `FSR 1` / `SGSR 1` | `59.9–60.5` | `FSR1: 2.58–3.80 ms`, `SGSR1: 2.30–2.35 ms` | `0.07–0.13 ms` | `FSR1: 34,140 KB`, `SGSR1: 0 KB` | `2` / `1` | **`4.38 W`** (`80` samples, `chg=0`) |

- **Crashes**: `0` across all runs.
- **Note**: `081621` and `081810` were interactive switching sessions (`OFF <-> FSR 1 <-> SGSR 1`); `0.5x` at `~60 FPS` achieved `4.38 W` average power (`-1.08 W` vs `Native 60` `5.46 W` baseline).
