# Next Task

1. **M9U Complete (`m9u-0110-validated`) — Ready for M9B-4 Approval**:
   - `0.7-m9u-0110` (`v0.1.10-1`, `153/153` profiles, `E7C120F9...`) verified clean rendering across `CPU`, `GPU`, and `Auto` and full-match validated (`58.95 FPS` gameplay, `46.84` 1% low, `5.93 W`, `100.6 mJ/frame`, `39,288` GPU BCn calls, `0` fallbacks).
   - Next on approval (**M9B-4**):
     1. Integrate GPU BCn compute decoding into `mali_bc_alias_sync_locked()` (using upstream's new `bc_sync_flush_locked()` dirty-rect `bc_ent` entries) so alias sync runs GPU-to-GPU without `vcap_cb_run()` synchronous waits.
     2. Refine `Auto` mode (`DM_VK_MALI_BC_MIN_PX` / batched small-run policy) and evaluate `PN_LOCK_SPIN` via controlled A/B if needed before proceeding to **M9C Adaptive Texture Transcoding**.
2. **Protected Baseline (`M8B Final`, `0.6-m8b-final`, `87/87` profiles)**:
   - Validated on Xiaomi 15T Pro (`58.72 FPS` gameplay, `43.5` 1% low, `12.31 ms` GPU p50, `15.26 ms` GPU p95, `5.95 W`, `101.3 mJ/frame`, `41.7°C` peak, `0` crashes).
3. **Deferred**:
   - `M8B-0D2` pitch-edge lighting flicker (`DM_VK_NANSCAN=1`) and CPU affinity revalidation.
   - Future milestones (`M10` custom driver, `M11` BOTW) not yet started.
