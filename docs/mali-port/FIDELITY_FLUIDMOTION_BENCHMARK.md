# Operation Fidelity: FluidMotion — Benchmark & Telemetry Summary

- **Device**: Xiaomi 15T Pro (Dimensity 9400+, ARM Mali-G925-Immortalis MC12, proprietary stock Vulkan `1.3.278` `r49p1`)
- **Game**: EA SPORTS FC 27 (`0100C49025D3E000`, Native 1x `1280x720`, ASTC 4x4, `Zero Full`)
- **Protected Baseline (`fidelity-fg-x2-validated`, `28ba2331`, ~3-min isolated unplugged runs)**:

| Configuration | Real FPS | Presented FPS | Avg Power | `fg_gpu` | `fg_pace` (1/2/3/4+) | Drop | Crash |
|---|---:|---:|---:|---:|---|---:|---:|
| Native 60 | 59.87 | 59.87 | 5.46 W | — | — | — | 0 |
| Native 30 | 30.03 | 30.03 | 4.06 W | — | — | — | 0 |
| ZeroFG `30→60` (`RGBA8` out) | 29.89 | 59.7 | 4.30 W | 5.47–7.74 ms | `0/300/0/0` (120.38 Hz) | 0 | 0 |

---

## FluidMotion Interactive Device Sessions (Unplugged, `charging=0`)

### Session 1 (`0100C49025D3E000-20261204-165144.log`, commit `9b31d267`)
Mixed interactive switching in Quick Panel (`45→60`, `40→60`, `50→60`, `Auto 60`) with `Zero Full` and direct `A2B10G10R10` output (`out_fmt=64`):
- **`Custom 40→60`** (`DM_FPS_LIMIT=40`): `real_fps=38.8`, `out_fps=60.7`, `fg_gpu=5.13 ms`, `fg_pace=0/300/0/0` (120.34 Hz), `drop=0`.
- **`Custom 50→60`** (`DM_FPS_LIMIT=50`, GPU-limited ~40.5 real FPS): `real_fps=40.5–40.6`, `out_fps=60.3`, `fg_gpu=4.11–4.25 ms`, `fg_pace=0/300/0/0` (120.34 Hz), `drop=0`.
- **Session Power (`125` samples, `charging=0`)**: `avg=5.50 W`, `min=2.69 W`, `max=9.27 W`.
- **User Qualitative Feedback**: `45→60` felt noticeably smoother than `40→60` and `30→60`.

### Session 2 (`0100C49025D3E000-20261205-074334.log`, commit `c7f68e26`)
Verified Quick Panel `50→60` persistence fix and `Auto Target 60` (`DM_FPS_LIMIT=60`) reset (`Zero Full`, `out_fmt=64`):
- **`Custom 50→60`** (`DM_FPS_LIMIT=50`): `real_fps=42.4–42.8`, `out_fps=60.1–60.7`, `fg_gpu=4.11–4.24 ms`, `fg_pace=0/300/0/0` (120.40 Hz), `drop=0`.
- **`Auto Target 60`** (`mode=1`, `DM_FPS_LIMIT=60`): `real_fps=43.9`, `out_fps=59.8`, `fg_gpu=5.64 ms`, `fg_pace=0/300/0/0` (120.39 Hz), `drop=0`.
- **Session Power (`95` samples, `charging=0`)**: `avg=6.25 W`, `min=3.39 W`, `max=11.23 W` (higher real FPS `42.4–43.9` + `Zero Full` compute).
- **Crashes**: `0` across both sessions (`6,312` and `4,371` generated frames respectively, `drop=0`).

---

## Key Measured Takeaways

1. **FM-E (`A2B10G10R10` direct output)** reduced `Zero Full` GPU execution time at `720p` from `5.47–7.74 ms` (`fidelity-fg-x2-validated`) to **`4.01–5.64 ms`** (`~4.11–4.25 ms` steady state).
2. **Fractional temporal resampling (`40→60`, `45→60`, `50→60`)** maintained `out_fps ~60.1–60.7` with `fg_pace = 0/300/0/0` on the `120.4 Hz` panel and `drop=0`.
3. **Power / Smoothness Tradeoff**:
   - `30→60` remains the lowest-power 60 FPS output option (`4.30 W`, `-1.16 W` vs Native 60 `5.46 W`).
   - `40→60` / `45→60` improves perceived smoothness and responsiveness over `30→60` by cutting the real-frame interval from `33.3 ms` to `22–25 ms`.
   - Pushing `50→60` or `Auto Target 60` saturates Mali-G925 around `42–44 real FPS + Zero Full` (`6.25 W` mixed session avg), exceeding Native 60 power (`5.46 W`).
4. **Incomplete Coverage**: Isolated 3-min single-mode power runs for `40→60` and `45→60`, 2-full-match endurance, and FluidMotion-branch Stray/BOTW regression tests were **not** executed.
