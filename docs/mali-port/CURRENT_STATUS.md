# Current Status

- **Branch**: `mali-port-dev`
- **Verified Baseline Tag**: `mali-m4c-verified` (`07c9fa6`)
- **Milestone 5B Commits (Shadow Backend Stall, Cache & Synchronization Recovery)**:
  - `b8e8ae8` — **M5B.0**: Bounded diagnostic counters (`g_m5b_diag`) + per-part stall dumps (`M5B stall part` / `M5B stall dump`).
  - `3427f2c` — **M5B.1**: Increased `MALI_SYNC_CACHE_SIZE` from `128` to `1024` entries (`0.0%` collision at 640 buffers).
  - `96276f4` — **M5B.2**: Replaced mid-frame global `vka_mali_sync_reset()` calls (`vka_rp_ub_defer`, `vka_mali_sync_from_gpu`, `unplace`) with `vka_mali_sync_invalidate_range()` (gated by `DM_VK_MALI_RANGE_INVAL=1`).
  - `60c1e8b` — **M5B.3**: Replaced `vka_queue_idle()` in `copy_bt` (`mali_bc_dec`) with explicit `VK_PIPELINE_STAGE_HOST_BIT` memory barrier + dependency-specific `VkFence` wait (`g_readback_fence`) + `g_readback_safe_seq` coalescing (gated by `DM_VK_MALI_FENCE_READBACK=1`).
  - `3466ae6` — **M5B.4**: Synced all retired `g_gw` GPU writes back to guest RAM in a pre-pass before texture re-uploads in `vka_tex_prepare()`.
- **Latest Validation APK**: [peanut-mali-gpt-0100C49025D3E000-m5b-sync-fix-3466ae6-debug.apk](../../.mali-dev/artifacts/peanut-mali-gpt-0100C49025D3E000-m5b-sync-fix-3466ae6-debug.apk) (SHA-256: `4664A4069895C5C8AB4110A770F0564EE2AA3A58301C24F93CC496A75BCDBD31`).
- **Reports**:
  - [M5B_GPU_STALL_REPORT.md](M5B_GPU_STALL_REPORT.md)
  - [M5B_SYNC_CACHE_REPORT.md](M5B_SYNC_CACHE_REPORT.md)
  - [M5B_READBACK_REPORT.md](M5B_READBACK_REPORT.md)
  - [M5B_TEXTURE_REUPLOAD_REPORT.md](M5B_TEXTURE_REUPLOAD_REPORT.md)
  - [M5B_BENCHMARK.md](M5B_BENCHMARK.md)
  - [TEST_MATRIX.md](TEST_MATRIX.md)
