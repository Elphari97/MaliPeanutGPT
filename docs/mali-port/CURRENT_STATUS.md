# Current Status

- **Branch**: `mali-port-dev`
- **Checkpoint**: M5E Playable Baseline (built on `mali-m5d-verified` `ee86deb`, verified on Xiaomi 15T Pro)
- **Verified M5D Tag**: `mali-m5d-verified` (`ee86deb`)
- **Milestone 5E Summary (Stability Validation)**:
  - **10x Cold Startup / Stop-Start**: 10/10 clean (`0` crashes, `0` `GROUP_ERROR_FATAL`, `0` timeouts, `0` OOM).
  - **Handheld (`DM_OPMODE=0`) & Docked (`DM_OPMODE=1`) + Pause/Resume**: Both reached active gameplay frames (`585` / `635`), `0` crashes, `0` `GROUP_ERROR_FATAL`.
  - **19.3-Minute 2-Match Session (`085949.log`, `28,826+` frames)**: Nighttime Kick Off + Restart Match + Daytime Full-Time Match completed with `0` crashes, `0` `GROUP_ERROR_FATAL`, `0` fence timeouts, `0` OOM, `placed pools` steady at `443 MiB`, `GPU 18.3–21.8 ms`, `0` steady-state audio underruns.
- **Latest Clean Verified APK (M5D/M5E Baseline)**: [peanut-mali-gpt-0100C49025D3E000-m5d-clean-ee86deb-debug.apk](../../.mali-dev/artifacts/peanut-mali-gpt-0100C49025D3E000-m5d-clean-ee86deb-debug.apk) (SHA-256: `85980D29B69C64EF55407A12CF1CA4CB77E40BA188BE4A6F4E6C11C368FF646A`).
- **Remaining Known Issues (Not Claimed Resolved)**:
  - Nighttime brightness flickering ("nháy sáng") and brief brightness flickering in daytime replays/cutscenes (daytime gameplay itself is clean).
  - High Copy Mode memory bandwidth (`bytes_to_gpu 1.0 TB`, `bytes_from_gpu 310 GB` over 28,826 frames) and `gw_sync` / `dirty_scan` CPU copy overhead -> primary target for **M6A Performance Profiling**.
- **Reports**: [M5E_STABILITY_REPORT.md](M5E_STABILITY_REPORT.md), [M5D_MEMORY_CORRECTNESS_REPORT.md](M5D_MEMORY_CORRECTNESS_REPORT.md), [M5D_RESOURCE_LIFETIME_REPORT.md](M5D_RESOURCE_LIFETIME_REPORT.md), [M5D_SELFTEST_REPORT.md](M5D_SELFTEST_REPORT.md), [M5C_GPU_STALL_REPORT.md](M5C_GPU_STALL_REPORT.md), [M5C_BENCHMARK.md](M5C_BENCHMARK.md).
