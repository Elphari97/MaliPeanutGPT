# Next Task

1. **M9B-2 Complete (`m9b-2`) — Awaiting Approval for M9B-3**:
   - `BCn Decoder` (`CPU` default / `GPU` / `Auto`) and `upload_()` GPU integration are verified in `0.7-m9b-2` (`87/87` profiles, `091EEB1F...`). `Auto` (`>= 65,536 px` on GPU) renders FC27 cleanly.
   - Next on approval (**M9B-3**):
     1. Isolate and fix the `< 65,536 px` / tail-mip blocky pitch artifact seen in `GPU` (`mode=1`) on FC27.
     2. Integrate `vka_bc_gpu_dispatch()` into `upload_sparse_parts()` (33,826 calls / 2.06 GB on FC27), `copy_bt()` (2,231 calls / 306.7 MB), and `mali_bc_alias_sync_locked()` behind `DM_VK_MALI_BC_DECODE` (respecting the `>= 65,536 px` crossover threshold in `Auto` mode).
     3. Re-benchmark full-match FC27 (`CPU` vs `Auto`) before proceeding to **M9C Adaptive Texture Transcoding**.
2. **Protected Baseline (`M8B Final`, `0.6-m8b-final`, `87/87` profiles)**:
   - Validated on Xiaomi 15T Pro (`58.72 FPS` gameplay, `43.5` 1% low, `12.31 ms` GPU p50, `15.26 ms` GPU p95, `5.95 W`, `101.3 mJ/frame`, `41.7°C` peak, `0` crashes).
3. **Deferred**:
   - `M8B-0D2` pitch-edge lighting flicker (`DM_VK_NANSCAN=1`) and CPU affinity revalidation.
   - Future milestones (`M10` custom driver, `M11` BOTW) not yet started.
