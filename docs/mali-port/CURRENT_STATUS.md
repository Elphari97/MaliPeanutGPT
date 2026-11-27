# Current Status

- **Branch**: `mali-port-dev`
- **Checkpoint**: M6B `HOST_CACHED` Experimental Integration & Benchmark (over `mali-m5e-verified` `d9c0417`)
- **Verified M5E Baseline Release**: `D:\MaliPeanutGPT-Releases\MaliPeanutGPT-v0.1-FirstKickoff.apk` (SHA-256: `85980D29B69C64EF55407A12CF1CA4CB77E40BA188BE4A6F4E6C11C368FF646A`, `mali-m5d-verified` `ee86deb`).
- **Milestone 6B Summary (`HOST_CACHED` Memory Optimization)**:
  - Implemented `DM_VK_MALI_HOST_CACHED=0/1` (default `0`) in `vka_mem.c` + `vka.h` using `nonCoherentAtomSize=64` aligned `vkFlushMappedMemoryRanges` / `vkInvalidateMappedMemoryRanges` and boundary-atom invalidation before unaligned writes.
  - Verified 7/7 selftests (`5` M5D + `2` M6B non-coherent) **PASS** under both `DM_VK_MALI_HOST_CACHED=0` and `1` on Xiaomi 15T Pro.
  - Microbenchmark (`4 KiB–64 MiB`): `HOST_CACHED` is **6.0x–13.5x faster** on CPU reads and **7.8x faster** on 64 MiB GPU->CPU readbacks, while `HOST_COHERENT` is **1.6x–5.6x faster** on pure CPU writes (`vkFlushMappedMemoryRanges` overhead).
  - Kept `DM_VK_MALI_HOST_CACHED=0` by default pending full-match A/B validation and **M6C Targeted GPU->CPU Readback**.
- **Latest M6B Test APK**: [peanut-mali-gpt-0100C49025D3E000-m6b-test-d9c0417-dirty-debug.apk](../../.mali-dev/artifacts/peanut-mali-gpt-0100C49025D3E000-m6b-test-d9c0417-dirty-debug.apk) (SHA-256: `CFD1A5FAA1210B8D51DB83160E689946AF30ADFD80BED3117349D21483AC99CC`).
- **Milestone 5E Summary (Stability Validation)**:
  - **10x Cold Startup / Stop-Start**: 10/10 clean (`0` crashes, `0` `GROUP_ERROR_FATAL`, `0` timeouts, `0` OOM).
  - **Handheld (`DM_OPMODE=0`) & Docked (`DM_OPMODE=1`) + Pause/Resume**: Both reached active gameplay frames (`585` / `635`), `0` crashes, `0` `GROUP_ERROR_FATAL`.
  - **19.3-Minute 2-Match Session (`085949.log`, `28,826+` frames)**: Nighttime Kick Off + Restart Match + Daytime Full-Time Match completed with `0` crashes, `0` `GROUP_ERROR_FATAL`, `0` fence timeouts, `0` OOM, `placed pools` steady at `443 MiB`, `GPU 18.3–21.8 ms`, `0` steady-state audio underruns.
- **Latest Clean Verified APK (M5D/M5E Baseline)**: [peanut-mali-gpt-0100C49025D3E000-m5d-clean-ee86deb-debug.apk](../../.mali-dev/artifacts/peanut-mali-gpt-0100C49025D3E000-m5d-clean-ee86deb-debug.apk) (SHA-256: `85980D29B69C64EF55407A12CF1CA4CB77E40BA188BE4A6F4E6C11C368FF646A`).
- **Remaining Known Issues (Not Claimed Resolved)**:
  - Nighttime brightness flickering ("nháy sáng") and brief brightness flickering in daytime replays/cutscenes (daytime gameplay itself is clean).
  - High Copy Mode memory bandwidth (`bytes_to_gpu 1.0 TB`, `bytes_from_gpu 310 GB` over 28,826 frames) and `gw_sync` / `dirty_scan` CPU copy overhead -> primary target for **M6A Performance Profiling**.
- **Reports**: [M6A_PERFORMANCE_BASELINE.md](M6A_PERFORMANCE_BASELINE.md), [M6A_SYNC_HOTSPOTS.md](M6A_SYNC_HOTSPOTS.md), [M6A_BOTTLENECK_RANKING.md](M6A_BOTTLENECK_RANKING.md), [M6A_OPTIMIZATION_DECISION.md](M6A_OPTIMIZATION_DECISION.md), [M5E_STABILITY_REPORT.md](M5E_STABILITY_REPORT.md), [M5D_MEMORY_CORRECTNESS_REPORT.md](M5D_MEMORY_CORRECTNESS_REPORT.md), [M5D_RESOURCE_LIFETIME_REPORT.md](M5D_RESOURCE_LIFETIME_REPORT.md), [M5D_SELFTEST_REPORT.md](M5D_SELFTEST_REPORT.md).
