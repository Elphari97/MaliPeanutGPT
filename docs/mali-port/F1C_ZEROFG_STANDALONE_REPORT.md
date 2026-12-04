# F1C — Standalone ZeroFG Prototype Report (Mali-G925)

- **Date**: `2026-12-04`
- **Branch**: `operation-fidelity-fg`
- **Device**: Xiaomi 15T Pro (Dimensity 9400+, ARM Mali-G925 Immortalis MC12, stock `r49p1`, Vulkan `1.3.278`)
- **Prototype**: `.mali-dev/f1c_proto/main.cpp` linked against `zerofg::zerofg` (`9a0616a`, `ZEROFG_PREBUILT_SHADERS=ON`), executed natively on-device at `/data/local/tmp/zerofg_mali_proto`.
- **Gate B Verdict**: **PASS** — shader compilation, pipeline creation, compute dispatch, barriers, GPU timestamp queries, readback correctness, and resource lifetimes all succeeded with **0** crashes and **0** device losses.

---

## 1. Runtime Hardware & Format Verification

- **Vulkan API**: `1.3.278` (`timestampPeriod = 76.9231 ns`)
- **Subgroups**: `size=16, min=16, max=16, stages=0x3f30, ops=0x6ff`
- **Device Features**: `synchronization2=1`, `shaderStorageImageExtendedFormats=1`, `shaderFloat16=1`, `maintenance4=1`
- **Format Optimal Tiling (`0x7dd83`)**: `R16_SFLOAT`, `R16G16_SFLOAT`, `R16G16B16A16_SFLOAT`, `R8G8B8A8_UNORM`, and `A2B10G10R10_UNORM_PACK32` all report `STORAGE=1, SAMPLED=1, LINEAR=1, BLIT_SRC=1, BLIT_DST=1`.

---

## 2. GPU Timestamp & Memory Benchmark (30 Measured Iterations + 5 Warmup)

| Config | Resolution | Resize / PSO (ms) | Working VRAM (cur / peak) | GPU p50 (ms) | GPU p90 (ms) | GPU p99 (ms) | CPU Rec p50 (ms) |
|---|---|---|---|---|---|---|---|
| **`ReallyZero_Auto`** | `640x360` | `775.7–784.0` | `5.88 MB` | `2.29–2.40` | `2.52–3.40` | `2.55–3.85` | `0.21–0.25` |
| **`ReallyZero_Auto`** | `960x540` | `515.5–777.2` | `9.55 MB` | `1.51–3.63` | `2.03–4.83` | `3.24–5.04` | `0.11–0.23` |
| **`ReallyZero_Auto`** | `1280x720` | `336.5–785.0` | `16.95 MB` | `3.77–5.48` | `4.90–7.12` | `6.49–7.36` | `0.16–0.18` |
| **`ReallyZero_Compat`** | `640x360` | `543.5–673.1` | `5.88 MB` | `2.50–3.58` | `3.61–6.12` | `3.65–6.25` | `0.16–0.17` |
| **`ReallyZero_Compat`** | `960x540` | `544.5–672.3` | `9.55 MB` | `2.07–4.24` | `2.96–5.25` | `3.78–5.49` | `0.11–0.27` |
| **`ReallyZero_Compat`** | `1280x720` | `520.4–569.4` | `16.95 MB` | `4.33–4.88` | `6.48–7.34` | `6.58–8.17` | `0.17–0.28` |
| **`Zero_Light_Auto`** | `640x360` | `2103.2–2270.7` | `12.67 MB` | `2.49–3.32` | `3.37–4.33` | `3.87–4.77` | `0.30–0.38` |
| **`Zero_Light_Auto`** | `960x540` | `2206.4–2524.1` | `20.24 MB` | `4.87–5.00` | `6.86–6.99` | `7.50–8.44` | `0.45–0.48` |
| **`Zero_Light_Auto`** | `1280x720` | `1796.8–2303.1` | `30.87 MB` | `6.96–8.22` | `8.35–8.75` | `8.53–9.08` | `0.55–0.86` |
| **`Zero_Full_Auto`** | `640x360` | `3434.6–3469.6` | `12.67 MB` | `4.74–5.10` | `5.98–6.33` | `6.67–6.84` | `0.52–0.75` |
| **`Zero_Full_Auto`** | `960x540` | `2957.9–3437.8` | `20.24 MB` | `3.74–4.71` | `4.48–5.80` | `4.94–6.48` | `0.38–0.39` |
| **`Zero_Full_Auto`** | `1280x720` | `1851.2–3029.6` | `30.87 MB` | `4.55–6.59` | `5.27–7.96` | `5.48–8.55` | `0.45–0.49` |

*(Note: ranges reflect two independent device runs — cold vs warm GPU DVFS clocks.)*

---

## 3. Synthetic Pattern Correctness (`1280x720`, Phase `0.5`)

| Pattern | `ReallyZero_Auto` | `Zero_Full_Auto` | Observation |
|---|---|---|---|
| **Static** | `MAE_A=0.00, MAE_B=0.00, HUD=0.00` | `MAE_A=0.00, MAE_B=0.00, HUD=0.00` | Bit-exact static preservation |
| **HorizMove (+16px)** | `MAE_A=0.30, MAE_B=0.25, HUD=0.00` | `MAE_A=0.31, MAE_B=0.26, HUD=0.00` | Smooth midpoint synthesis, static HUD untouched |
| **VertMove (+12px)** | `MAE_A=0.33, MAE_B=0.33, HUD=0.00` | `MAE_A=0.33, MAE_B=0.33, HUD=0.00` | Smooth vertical synthesis, static HUD untouched |
| **PanHud (+16px pan)** | `MAE_A=19.07, MAE_B=0.00, HUD=0.00` | `MAE_A=11.91, MAE_B=14.15, HUD=14.87` | `Zero_Full` interpolated the cold-start 16px pan; `ReallyZero` safely fell back to B |
| **Occlude (+20px)** | `MAE_A=0.36, MAE_B=0.31, HUD=0.00` | `MAE_A=0.36, MAE_B=0.29, HUD=0.00` | Clean moving-box occlusion handling |
| **SceneCut** | `MAE_A=58.67, MAE_B=0.00` | `MAE_A=58.67, MAE_B=0.00` | Scene cut detected; outputs frame B whole with no ghosting |

---

## 4. Engineering Conclusions for F1D Integration

1. **Default Engine Choice**: Use **`Mode::kReallyZero` (`Backend::kAuto`)** as the default ZeroFG x2 mode on Mali-G925 (`3.77–5.48 ms` p50 at `720p`, `16.95 MB` VRAM, `~0.34–0.78 s` init), with `Mode::kZero` (`kZeroLight` or full) optionally selectable via env (`DM_ZEROFG_MODE`) for quality comparison.
2. **60 Hz Budget**: Both engines fit comfortably inside a `16.67 ms` 60 Hz presentation budget at `720p` (`<= 5.5 ms` p50 for `ReallyZero_Auto`), leaving headroom for the native `30 FPS` game render pass.
3. **Resolutions**: All three required resolutions (`640x360`, `960x540`, `1280x720`) passed with `nonzero = W*H` and zero errors.
