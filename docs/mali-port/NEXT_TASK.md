# Next Task

Milestone 6D-V (`M6D_V_FINAL_VALIDATION_REPORT.md`, `M6D_FINAL_RELEASE_REPORT.md`) is **VERIFIED** (`mali-m6d-verified` -> `2404689`). Gates A, B, and C all passed (`113,333` frames, `6` complete matches, `0` `GROUP_ERROR_FATAL`).

## Decision Gate & Next Priorities

1. **v0.2 FlowState Release Approval (`MaliPeanutGPT-v0.2-FlowState.apk`)**:
   - Await explicit user approval to flip the Mali-only standalone defaults (`MALI_STAGING=1`, `READBACK_OPT=1`, `ROBUST_ACCESS=1`, `HOST_CACHED=0`, `OPT_SCOPE=0`, `FAULT_TRACE=0`, preserving Adreno/Turnip), rebuild, validate standalone without `env.txt`, and export `MaliPeanutGPT-v0.2-FlowState.apk`.
2. **M6E — Reduce `tgt 10` `gw_up` (`55.25 s`, `151.5 GB`) & `dirty_scan` (`28.03 s`)** (do not start until v0.2 FlowState decision is settled).
2. **M6E — Reduce `tgt 10` `gw_up` (`55.25 s`, `151.5 GB`) & `dirty_scan` (`28.03 s`)** (do not start until M6D-F decision gate is approved).
3. **Preserve Invariants**:
   - Never overwrite `D:\MaliPeanutGPT-Releases\MaliPeanutGPT-v0.1-FirstKickoff.apk`.
   - Keep `V.mali_staging == 0` (Adreno/Turnip) untouched.
   - Keep nighttime brightness flickering and daytime replay/cutscene flickering tracked separately.