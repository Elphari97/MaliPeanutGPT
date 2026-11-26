# M5B.5 — Benchmark & Verification Summary

## 1. Host / Automated Verification

| Check | Result | Scope |
|---|---|---|
| `python dm/tools/tests/test_android_games.py` | **3/3 PASSED** | Android game profile & launcher integration |
| `python dm/tools/tests/test_vk_android_abi.py` | **6 PASSED, 6 SKIPPED** (`12` total) | VK Android shader ABI (`6` skipped: no host C compiler / SPIRV-Tools) |
| M5B.1 Cache Capacity Sweep (`128..2048`) | **Measured** | `1024` entries: `0.0%` collision at 640 buffers (`74.9%` hit rate vs `18.8%` at `128`) |
| M5B.2 Range Invalidation Selftest | **7/7 PASSED** | CPU->GPU, GPU->CPU, newer CPU write, partial/multi overlap, unplace/reuse, MT |
| `scripts/mali_build.ps1 -Tag m5b-sync-fix` | **PASSED** (`35s`) | `peanut-mali-gpt-0100C49025D3E000-m5b-sync-fix-3466ae6-debug.apk` (SHA-256: `4664A4069895C5C8AB4110A770F0564EE2AA3A58301C24F93CC496A75BCDBD31`) |

## 2. Baseline vs M5B Measured Results on Xiaomi 15T Pro

| Metric | M5A (`07c9fa6`, `183744.log`) | M5B.0–4 (`3466ae6`, `190124.log`) | M5B Interval Cache (`ec54222`, `190801.log`) |
|---|---|---|---|
| `bytes_to_gpu` (at frame 1200) | *(uninstrumented)* | `58,621.57 MB` | **`10,379.15 MB` (-5.65x)** |
| Cache hit rate / collisions | *(uninstrumented)* | `37.2%` / `36,980` | **`79.7%` (at f1800) / `0`** |
| `vertex buffers+dynamic` (match) | `19.48–33.26 us/draw` | `26.21–47.15 us/draw` | **`3.35–4.01 us/draw` (-10x)** |
| `draw path` (match) | `31.94 us/draw` | `38.68–65.81 us/draw` | **`11.43–14.41 us/draw` (-4x)** |
| CPU replay recording (match) | `26.0–39.4 ms/frame` | `27.5–38.9 ms/frame` | **`17.2–26.7 ms/frame`** (`texture prepare` `11.5 ms`) |
| `queue_idle` calls / time | *(uninstrumented)* | `3` (`5.1 ms`) | **`3` (`30.0 ms`)** |
| `readback_wait` (load phase) | *(uninstrumented)* | `1,607` (`3,502.8 ms`) | `1,625` (`3,677.6 ms`) |
| `GPU busy` p50/p90 (match) | `5.7 / 9.6 ms` | `4.1 / 5.8 ms` | **`3.8 / 7.2 ms`** (`30.0 fps`) |
| Longest GPU part (1st match frame) | `4918.1 ms` (f992) | `4035.7 ms` (f1055) | `4646.6 ms` (f1077, `150` draws / `68` disp / `0` ind / `0` copies) |
| Fence timeout (`2.0 s`) | Yes (fence `1065`) | Yes (fence `1157`) | Yes (fence `1174`) |
