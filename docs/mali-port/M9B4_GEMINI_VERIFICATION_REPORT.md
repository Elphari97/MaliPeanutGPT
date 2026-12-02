# M9B-4 — Verification Report (Gemini Native Implementation)

## 1. Host & Build Checks

| Check | Result | Notes |
|---|---|---|
| NDK `aarch64-linux-android33` C/C++ compile | PASS | Zero errors/warnings across `vka_tex.c`, `vka_exec.c`, `vka_draw.c`, `vka_ctl.c`, `vka_selftest.c`, `vka_bc_dec.cpp` |
| `.mali-dev/m9b4-checks/geometry.exe` (`t_vk_bc_alias`) | PASS | `exit=0` |
| `dm/tools/tests/test_android_games.py` | PASS | `Ran 3 tests ... OK` |
| `dm/tools/tests/test_vk_android_abi.py` | PASS | `Ran 15 tests ... OK (skipped=9)` |
| `dm/tools/verify_apk.py` | PASS | `153/153` profiles, `153` seeds, `Generic host: True` |

## 2. On-Device Production-Path Self-Tests (Xiaomi 15T Pro, Mali-G925 `v1.r49p1`)

All self-tests ran on `0.7-m9b4-gemini-rc1` (`6dd3cf29f1ee`) via `dev.nxnative.peanutmali.m9b4.test` (`DM_VK_BC_ALIAS_TEST=1`, `DM_VK_BC_PROF=1`):

| Mode | Flags | Subtests (7 total) | `M9B-4 alias profile` | Result |
|---|---|---|---|---|
| **GPU** | `ALIAS=1 DECODE=1 BAR_SCOPED=1` | **7/7 PASS** | `cpu=0 gpu=31 batches=15 blocks=1266740 full=3 dirty=12 rec=0.06ms waits=0 failures=0` | **PASS (`0`)** |
| **CPU Fallback** | `ALIAS=1 DECODE=0 BAR_SCOPED=0` | **7/7 PASS** | `cpu=31 gpu=0 batches=0 blocks=1266740 full=3 dirty=12 cpu_decode=2291.19ms waits=15 wait=38.87ms failures=0` | **PASS (`0`)** |
| **Auto** | `ALIAS=1 DECODE=2 BAR_SCOPED=1` | **7/7 PASS** | `cpu=29 gpu=2 batches=2 blocks=1266740 full=3 dirty=12 rec=0.04ms cpu_decode=3.77ms waits=14 wait=25.48ms failures=0 fb(thresh=29)` | **PASS (`0`)** |
| **Legacy OFF** | `ALIAS=0 DECODE=0 BAR_SCOPED=1` | 2/7 PASS, 5/7 FAIL | Cross-CB (`2D_ARRAY` + `>8` rect) PASS; intra-CB (`same-CB draw`, `bc3_32x32`, `bc7_32x32`, `4488x4488` tiles) read stale data (`cpu=5014.8ms`) | **Proves Legacy Bug (`6`)** |

Subtests verified in GPU, CPU, and Auto modes:
1. `13x7 same-CB draw edge=(12,1)` -> `ffff00ff` (**PASS**)
2. `13x7 3-mip 2D pixel check` (`13x7`, `6x3`, `3x1`) (**PASS**)
3. `13x7 2D_ARRAY partial+overlap+tail` (WAW overlap + layer isolation) (**PASS**)
4. `13x7 >8 dirty rect full escalation` (10 partial writes) (**PASS**)
5. `bc3_32x32` (`NVN_FORMAT_RGBA_DXT5` 16-bpb partial + sentinel) (**PASS**)
6. `bc7_32x32` (`NVN_FORMAT_BPTC_UNORM` 16-bpb partial + sentinel) (**PASS**)
7. `4488x4488 synthetic atlas` (`1122x1122` blocks, full + `128x128` + `320x320` tiles + corners) (**PASS**) — *synthetic coverage, not an actual Sparking! ZERO game run*.

Evidence logs: `.mali-dev/m9b4-checks/device/gemini-selftest-{gpu,cpu,auto,legacy}.log`.

## 3. EA SPORTS FC 27 (`0100C49025D3E000`) Regression Benchmarks (Unplugged, `1.0x`, `Balanced`, `60 FPS`, `GPU` BCn)

| Run | Duration | Temp | Gameplay FPS (CSV) | 1% Low | Gameplay Power | GPU Busy p50 / p95 | BCn GPU Calls / Fallbacks / Alias | New `[RED]` |
|---|---|---|---|---|---|---|---|---|
| **M9U Validated Baseline** (`0.7-m9u-0110`) | `593.1s` | — | `58.95 FPS` | `46.84` | `5.93 W` | `11.95 / 15.91 ms` | `39,288 / 0 / 0` | `0` |
| **Gemini FC27 Alias OFF** (`DM_VK_MALI_BC_ALIAS=0`) | `267.8s` | `33.8 -> 37.6°C` | `57.56 FPS` | `27.02` | `5.78 W` | `12.52 / 17.86 ms` | `43,312 / 0 / 0` | `0` |
| **Gemini FC27 Alias ON** (`DM_VK_MALI_BC_ALIAS=1`) | `272.5s` | `37.9 -> 39.8°C` | `57.85 FPS` | `30.90` | `5.79 W` | `12.78 / 17.76 ms` | `42,029 / 0 / 0` | `0` |

*Note*: FC27 gameplay produces `0` BC alias calls (`alias(c=0 g=0)`), confirming zero overhead or regression when `DM_VK_MALI_BC_ALIAS=1` is enabled on non-alias workloads. Shorter ~4.5-min runs include menu/kickoff transitions affecting `1% low` relative to the 10-min M9U full match; paired Alias OFF vs ON runs under identical session length match closely (`57.56` vs `57.85 FPS`, `5.78 W` vs `5.79 W`).

Evidence logs: `.mali-dev/m9b4-checks/device/gemini-fc27-{off,on}/`.
