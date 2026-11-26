# Current Status

- **Branch**: `mali-port-dev`
- **Verified M5B Tag**: `mali-m5b-verified` (`ec54222`)
- **Milestone 5C Commits (GPU Stall & Texture Pipeline Recovery)**:
  - `0e7d38b` — **M5C.1**: Zero-overhead per-pass/dispatch stall timestamping (`g_stall_qp`, `DM_VK_M5C_STALL_TS=1`), dumping Top 12 slowest `RP` / `CS` steps when any part exceeds `200 ms`.
  - `142a753` — **M5C.2–M5C.4**:
    - Per-resource `M5C texprof` tracker + `vka_tex_prepare()` phase timers.
    - Coalesced retired `g_gw` ranges before `vka_mali_sync_from_gpu()`.
    - Eliminated redundant `vka_mali_sync_to_gpu()` in `upload_rows_tracked()` / `upload_bands_tracked()` (`DM_VK_MALI_TEX_SHADOW_SYNC=0`, replaced with `vka_mali_sync_invalidate_range()`).
    - Added `vka_tex_gw_pending_fence()` (`DM_VK_MALI_BATCH_READBACK=1`) so `copy_bt` skips waits on completed fences and avoids splitting `g_cb` for earlier submissions.
- **Latest Validation APK**: [peanut-mali-gpt-0100C49025D3E000-m5c-tex-readback-142a753-debug.apk](../../.mali-dev/artifacts/peanut-mali-gpt-0100C49025D3E000-m5c-tex-readback-142a753-debug.apk) (SHA-256: `CECA1E430E58CA043D0471DDFFE7D5D7AC1446DF96571CDB36C362252B0B842D`).
- **Reports**: [M5C_GPU_STALL_REPORT.md](M5C_GPU_STALL_REPORT.md), [M5C_TEXTURE_DIRTY_REPORT.md](M5C_TEXTURE_DIRTY_REPORT.md), [M5C_TEXTURE_PREPARE_REPORT.md](M5C_TEXTURE_PREPARE_REPORT.md), [M5C_BCN_READBACK_REPORT.md](M5C_BCN_READBACK_REPORT.md), [M5C_BENCHMARK.md](M5C_BENCHMARK.md), [TEST_MATRIX.md](TEST_MATRIX.md), [CHANGELOG.md](CHANGELOG.md).
