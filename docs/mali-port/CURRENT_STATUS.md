# Current Status

- **Branch**: `mali-port-dev`
- **Checkpoint**: M5D Memory Correctness & Resource Lifetime Audit/Fixes (built over M5C Playable Alpha `5dcfa78`)
- **Verified M5B Tag**: `mali-m5b-verified` (`ec54222`)
- **Milestone 5D Summary (Memory Correctness, Resource Lifetime & Deterministic Selftests)**:
  - **Resource Lifetime (`vka_tbuf.c`)**: Fixed premature destruction in `retire_view()` and `retire_img()` (`vka_fence_last()` -> `vka_fence_last() + 1`) so evicted texel buffer views/images are never destroyed while still referenced by the currently-recording submission.
  - **Partial Overlapping Writes & `inst_ib()` (`vka_tex.c`, `vka_draw.c`, `vka_exec.c`, `vka_tbuf.c`)**: Added `vka_tex_gw_sync_cpu_to_gpu()` to subtract active `g_gw` intervals and sync only uncovered CPU sub-ranges; fixed missing `g_gw` guard and 16 MiB clamp in `inst_ib()`.
  - **GPU Write -> Newer CPU Write (`vka_tex.c`, `vka_exec.c`)**: Added `gw_t.mali_synced` and `vka_tex_gw_sync_done()` on fence waits (`mtl_wait`, `mtl_wait_acq`, `mtl_finish`, `copy_bt`) so `vka_tex_prepare()` never overwrites newer CPU writes with stale shadow buffer data.
  - **Virtual Pool Aliasing & Pool Reuse (`vka_mem.c`, `vka_tex.c`)**: Added `g_hole` guard in `mali_sync_dir()`, physical range invalidation in `vka_mali_sync_invalidate_range()`, physical-range recording for virtual pool writes in `gw_add()`, and `vka_tex_gw_drop_pool_range()` in `mtl_pool_del()`.
  - **Deterministic Selftests (`vka_selftest.c`)**: Added `mali_mem_lifetime_selftest()` covering CPU->GPU, GPU->CPU, GPU->newer-CPU, partial overlap, cross-segment copy, and repeated pool allocation/destruction.
- **Latest Built M5D Debug APK**: [peanut-mali-gpt-0100C49025D3E000-m5d-verified-5dcfa78-dirty-debug.apk](../../.mali-dev/artifacts/peanut-mali-gpt-0100C49025D3E000-m5d-verified-5dcfa78-dirty-debug.apk) (SHA-256: `0E99968DE69ADB22B6C3C8B4C49A23D48E819600C8F923EBA2B8E8AC32652C37`; verified on Xiaomi 15T Pro in `0100C49025D3E000-20261127-084756.log`: `NXHOST_VK_SELFTEST` passed 5/5 `m5d` checks, 0 crashes, 0 `GROUP_ERROR_FATAL`).
- **Latest Clean Verified APK (M5C)**: [peanut-mali-gpt-0100C49025D3E000-m5c-verified-73a77b1-dirty-debug.apk](../../.mali-dev/artifacts/peanut-mali-gpt-0100C49025D3E000-m5c-verified-73a77b1-dirty-debug.apk) (SHA-256: `0781AA3328E571221FC88ADDD10C5A80A6267EF2524BA046A5FEF173200BAC88`).
- **Remaining Known Issues (Not Claimed Resolved)**:
  - Intermittent nighttime brightness flickering ("nháy sáng" in nighttime Kick Off matches).
  - Startup black flickering and earlier Mali `GROUP_ERROR_FATAL` (`status(0xb0002c2)`) — causality not assumed without on-device verification.
  - `gw_sync` / `dirty_scan` CPU copy overhead (`5248.9 ms` + `1319.9 ms` per 1,800 prepares in `215559.log`).
- **Reports**: [M5D_MEMORY_CORRECTNESS_REPORT.md](M5D_MEMORY_CORRECTNESS_REPORT.md), [M5D_RESOURCE_LIFETIME_REPORT.md](M5D_RESOURCE_LIFETIME_REPORT.md), [M5D_SELFTEST_REPORT.md](M5D_SELFTEST_REPORT.md), [M5C_GPU_STALL_REPORT.md](M5C_GPU_STALL_REPORT.md), [M5C_BENCHMARK.md](M5C_BENCHMARK.md).
