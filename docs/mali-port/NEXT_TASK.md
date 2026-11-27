# Next Task

Milestone 6C (`M6C_READBACK_REPORT.md`, `M6C_BENCHMARK.md`) is at its decision gate on `mali-port-dev` with `DM_VK_MALI_READBACK_OPT=0` (disabled by default).

## Decision Gate & Next Priorities

1. **M6D — GPU-Authoritative `CPU_NO_ACCESS` / Sync-Reset Fix (Recommended Next)**:
   - Prevent `vka_mali_sync_ro()` from re-uploading stale guest RAM over `s.mali_mapped` on `CPU_NO_ACCESS` pools after `vka_mali_sync_reset()` (which caused M6C Run B's black background / missing players when `DM_VK_MALI_READBACK_OPT=1` skipped GPU->CPU readbacks).
   - Once `vka_mali_sync_ro()` preserves GPU-written `CPU_NO_ACCESS` memory across `vka_mali_sync_reset()`, re-test `DM_VK_MALI_READBACK_OPT=1` in active gameplay A/B.
2. **Reduce `tgt 10` `gw_up` (`55.25 s`, `151.5 GB`) & `dirty_scan` (`28.03 s`)**:
   - Avoid GPU->CPU->GPU round-trips for `NVN_TEXTURE_TARGET_BUFFER` (`tgt 10`) in `vka_tex_prepare()` when the backing data is already in `s.mali_mapped`.
3. **Preserve Invariants**:
   - Never overwrite `D:\MaliPeanutGPT-Releases\MaliPeanutGPT-v0.1-FirstKickoff.apk`.
   - Keep `V.mali_staging == 0` (Adreno/Turnip) untouched.
   - Keep nighttime brightness flickering and daytime replay/cutscene flickering tracked separately.