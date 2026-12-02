# Next Task

1. **M9B-3 Complete (`m9b-3`) — Ready for Next Approval**:
   - `0.7-m9b-3` (`87/87` profiles, `2610C9C5...`) verified clean rendering across `CPU`, `GPU`, and `Auto` on FC27 (`Xiaomi 15T Pro`, `1.0x`, `Balanced`, `60 FPS`, unplugged).
   - `GPU` mode (`mode=1`) runs `100%` of `upload_()`, `upload_sparse_parts()`, and `copy_bt()` BCn decodes on GPU (`37,243` GPU calls, `0` fallbacks, `487.9 ms` `gpu_rec` vs `4,536.3 ms` CPU, `p99` frame time `60.28 -> 42.42 ms`, `>40ms` hitches `107 -> 46`).
   - Next candidates on approval:
     1. Evaluate `mali_bc_alias_sync_locked()` GPU integration or refine `Auto` mode (`DM_VK_MALI_BC_MIN_PX` / batched small-run policy) based on M9B-3 data (`sparse` batched 34,420 GPU calls in 93.6 ms, while `copy_bt` had higher per-call `gpu_rec`).
     2. Begin **M9C — Adaptive Texture Transcoding** (evaluate equal-block-size ETC2/EAC/ASTC targets for eligible sampled textures to reduce FC27's `~1.36 GB` decoded BCn VRAM footprint).
2. **Protected Baseline (`M8B Final`, `0.6-m8b-final`, `87/87` profiles)**:
   - Validated on Xiaomi 15T Pro (`58.72 FPS` gameplay, `43.5` 1% low, `12.31 ms` GPU p50, `15.26 ms` GPU p95, `5.95 W`, `101.3 mJ/frame`, `41.7°C` peak, `0` crashes).
3. **Deferred**:
   - `M8B-0D2` pitch-edge lighting flicker (`DM_VK_NANSCAN=1`) and CPU affinity revalidation.
   - Future milestones (`M10` custom driver, `M11` BOTW) not yet started.
