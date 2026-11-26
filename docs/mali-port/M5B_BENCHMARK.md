# M5B.5 — Benchmark & Verification Summary

## 1. Host / Automated Verification

| Check | Result | Scope |
|---|---|---|
| `python dm/tools/tests/test_android_games.py` | **3/3 PASSED** | Android game profile & launcher integration |
| `python dm/tools/tests/test_vk_android_abi.py` | **6 PASSED, 6 SKIPPED** (`12` total) | VK Android shader ABI (`6` skipped: no host C compiler / SPIRV-Tools) |
| M5B.1 Cache Capacity Sweep (`128..2048`) | **Measured** | `1024` entries: `0.0%` collision at 640 buffers (`74.9%` hit rate vs `18.8%` at `128`) |
| M5B.2 Range Invalidation Selftest | **7/7 PASSED** | CPU->GPU, GPU->CPU, newer CPU write, partial/multi overlap, unplace/reuse, MT |
| `scripts/mali_build.ps1 -Tag m5b-sync-fix` | **PASSED** (`35s`) | `peanut-mali-gpt-0100C49025D3E000-m5b-sync-fix-3466ae6-debug.apk` (SHA-256: `4664A4069895C5C8AB4110A770F0564EE2AA3A58301C24F93CC496A75BCDBD31`) |

## 2. Baseline vs M5B Targets (On-Device Benchmark Pending Xiaomi 15T Pro Run)

| Metric | M5A Baseline (`07c9fa6`, `183744.log`) | M5B Target (`3466ae6`, `m5b-sync-fix`) |
|---|---|---|
| CPU replay recording (Kick Off) | `26.0–39.4 ms/frame` | *(measure on device via `M5B diag`)* |
| `vertex buffers+dynamic` | `19.48–33.26 us/draw` | *(measure on device)* |
| Queue submits / frame | `7.1–9.0` | *(measure on device)* |
| `other records` | `29.0–34.1 ms/frame` | *(measure on device)* |
| Longest GPU part | `4918.1 ms` (frame 992) | *(measure on device + `M5B stall part`)* |
| Fence timeout (`2.0 s`) | Yes (fence `1065`) | *(measure on device)* |
| Sync cache capacity | `128` entries (global mid-frame resets) | `1024` entries + range invalidation |
| BCn GPU-written readback wait | `vka_queue_idle()` per `copy_bt` | Dependency-specific `VkFence` + `g_readback_safe_seq` |

> [!NOTE]
> On-device Xiaomi 15T Pro metrics are left blank pending manual Kick Off validation of the `m5b-sync-fix` APK.
