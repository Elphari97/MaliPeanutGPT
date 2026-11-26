# Current Status

- **Branch**: `mali-port-dev`
- **Checkpoint**: M5C Playable Alpha (built & verified on Xiaomi 15T Pro, EA SPORTS FC 27 `0100C49025D3E000`)
- **Verified M5B Tag**: `mali-m5b-verified` (`ec54222`)
- **Milestone 5C Summary (GPU Stall, Texture/Tbuf Pipeline & NaN-Scan Recovery)**:
  - `0e7d38b` — **M5C.1**: Zero-overhead per-pass/dispatch stall timestamping (`g_stall_qp`, `DM_VK_M5C_STALL_TS=1`).
  - `142a753` — **M5C.2–M5C.4**: Per-resource `M5C texprof`, coalesced retired `g_gw` ranges before `vka_mali_sync_from_gpu()`, and `vka_tex_gw_pending_fence()` (`DM_VK_MALI_BATCH_READBACK=1`).
  - `73a77b1` — **M5C Docs**: Benchmark, stall, dirty, prepare, and readback reports.
  - **M5C Playable Alpha Finalization**:
    - `tbuf_img_ask` (`DM_VK_TBUF_GW_ALL=1`) + `tbuf_view` shadow sync (`vka_draw.c`), curing the 4.1–4.6 s GPU stall (`CS a8c2ca8a1bb62d7a`) and restoring 3D Kick Off match rendering.
    - `DM_VK_MALI_TEX_SHADOW_SYNC=1` defaulted in `vka_tex.c` (`upload_rows_tracked`, `upload_bands_tracked`).
    - `vka_nan_pass` filtered by active view format `R.cf[i]` (floating-point formats only) in `vka_draw.c`, removing false-positive `NaN scan` reports on `RGBA8_UNORM` views (`cf0=37`) over `0x3f` targets.
    - Stall key binding dump (`vka_m5c_stall_watch` / `vka_m5c_is_stall_key`) in `vka_exec.c` / `vka_draw.c`.
- **Latest Clean Verified APK**: [peanut-mali-gpt-0100C49025D3E000-m5c-verified-73a77b1-dirty-debug.apk](../../.mali-dev/artifacts/peanut-mali-gpt-0100C49025D3E000-m5c-verified-73a77b1-dirty-debug.apk) (SHA-256: `0781AA3328E571221FC88ADDD10C5A80A6267EF2524BA046A5FEF173200BAC88`).
- **Remaining Known Issues (Not Claimed Resolved)**:
  - Intermittent nighttime brightness flickering ("nháy sáng" in nighttime Kick Off matches).
  - Startup black flickering and previous Mali `GROUP_ERROR_FATAL` (`status(0xb0002c2)`) observed during menu boot in earlier runs (not independently proven resolved).
  - `gw_sync` / `dirty_scan` CPU copy overhead (`5248.9 ms` + `1319.9 ms` per 1,800 prepares in `215559.log`).
- **Reports**: [M5C_GPU_STALL_REPORT.md](M5C_GPU_STALL_REPORT.md), [M5C_TEXTURE_DIRTY_REPORT.md](M5C_TEXTURE_DIRTY_REPORT.md), [M5C_TEXTURE_PREPARE_REPORT.md](M5C_TEXTURE_PREPARE_REPORT.md), [M5C_BCN_READBACK_REPORT.md](M5C_BCN_READBACK_REPORT.md), [M5C_BENCHMARK.md](M5C_BENCHMARK.md), [TEST_MATRIX.md](TEST_MATRIX.md), [CHANGELOG.md](CHANGELOG.md).
