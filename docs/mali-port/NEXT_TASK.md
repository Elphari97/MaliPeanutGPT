# Next Task

Milestone 6B (`DM_VK_MALI_HOST_CACHED=0/1`, microbenchmark, non-coherent selftests, and 45s A/B check) is complete on `mali-port-dev`.

## Decision Gate & Next Priorities

1. **M6C — Targeted GPU-to-CPU Readback & `tgt 10` `gw_up` / `dirty_scan` Reduction (Recommended Next)**:
   - Eliminate unconditional `vka_mali_sync_from_gpu()` on all retired `g_gw` ranges (`309.8 GB` `bytes_from_gpu`, `26.88 s` `gw_sync`, `1.09M` RO-cache invalidations in `085949.log`).
   - Address `tgt 10` `gw_up` (`55.25 s`, `151.5 GB` in top 4 buffer textures) and `dirty_scan` (`28.03 s`).
2. **Full-Match `DM_VK_MALI_HOST_CACHED=1` A/B Test (Optional)**:
   - Compare `DM_VK_MALI_HOST_CACHED=0` vs `1` inside an active 3D Kick Off match once M6C reduces redundant `bytes_to_gpu`/`bytes_from_gpu` traffic.
3. **Preserve Invariants**:
   - Never overwrite `D:\MaliPeanutGPT-Releases\MaliPeanutGPT-v0.1-FirstKickoff.apk`.
   - Keep `V.mali_staging == 0` (Adreno/Turnip) untouched.
   - Keep nighttime brightness flickering and daytime replay/cutscene flickering tracked separately.