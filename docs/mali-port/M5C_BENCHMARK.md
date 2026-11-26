# M5C.6 — Integrated Benchmark & Validation Summary

## 1. Host / Automated Verification

| Check | Result | Scope |
|---|---|---|
| `python dm/tools/tests/test_android_games.py` | **3/3 PASSED** | Android game profile & launcher integration |
| `python dm/tools/tests/test_vk_android_abi.py` | **6 PASSED, 6 SKIPPED** (`12` total) | VK Android shader ABI |
| `scripts/mali_build.ps1 -Tag m5c-tex-readback` | **PASSED** (`36s`) | `peanut-mali-gpt-0100C49025D3E000-m5c-tex-readback-142a753-debug.apk` (SHA-256: `CECA1E430E58CA043D0471DDFFE7D5D7AC1446DF96571CDB36C362252B0B842D`) |

## 2. M5B Baseline vs M5C Targets (On-Device Run Pending)

| Metric | M5B Verified (`ec54222`, `190801.log`) | M5C (`142a753`, `m5c-tex-readback`) |
|---|---|---|
| Match-start GPU stall (`f1077`) | `4646.6 ms` (`150` draws / `68` disp) | *(inspect `M5C stall step #1..12`)* |
| `readback_wait` (load phase) | `1,625` (`3,677.6 ms`) | *(measure on device)* |
| `texture prepare` (match) | `11.0–12.1 ms/frame` | *(inspect `M5C texprof`)* |
| `bytes_from_gpu` (at f1800) | `9,830.27 MB` (`81,178` `gw_syncs`) | *(measure on device)* |
| CPU replay (match) | `17.2–26.7 ms/frame` | *(measure on device)* |
| Match FPS | `29.1–30.8 fps` | *(measure on device)* |
