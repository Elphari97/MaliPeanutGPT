# Next Task

1. **M9B-0 / M9B-1 Complete — Awaiting Approval for M9B-2 (Production Integration)**:
   - `DM_VK_BC_PROF=1` and isolated `vka_bc_gpu.c/.h` are validated on Xiaomi 15T Pro (`0.7-m9b-diag1`, `87/87` profiles).
   - Next on approval: implement **M9B-2** (thresholded `Auto` `>= 256x256` GPU decode in `upload_()`, `upload_sparse_parts()`, `copy_bt()`, `mali_bc_alias_sync_locked()`, keeping `32k+` small `<=128x128` runs on CPU), followed by **M9C Adaptive Texture Transcoding** (`ETC2`/`EAC`/`ASTC 4x4` equal-block-size targets to cut FC27's `1,429.5 MB` BCn VRAM).
2. **Protected Baseline (`M8B Final`, `0.6-m8b-final`, `87/87` profiles)**:
   - Validated on Xiaomi 15T Pro (`58.72 FPS` gameplay, `43.5` 1% low, `12.31 ms` GPU p50, `15.26 ms` GPU p95, `5.95 W`, `101.3 mJ/frame`, `41.7°C` peak, `0` crashes).
3. **Deferred**:
   - `M8B-0D2` pitch-edge lighting flicker (`DM_VK_NANSCAN=1`) and CPU affinity revalidation.
   - Future milestones (`M10` custom driver, `M11` BOTW) not yet started.
