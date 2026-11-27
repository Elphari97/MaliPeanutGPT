# Next Task

Milestone 6D-F (`M6D_F_FAULT_ISOLATION_REPORT.md`) achieved **PARTIAL PASS** on `mali-port-dev` with `DM_VK_MALI_READBACK_OPT=0` (default).

## Decision Gate & Next Priorities

1. **Extended 2-Match Verification with `DM_VK_MALI_READBACK_OPT=1` (and `OPT_SCOPE=2` fallback if needed)**:
   - Run 2 consecutive full matches with `DM_VK_MALI_READBACK_OPT=1` (and compare `OPT_SCOPE=0` vs `OPT_SCOPE=2`) to confirm whether the late Match 2 stall/flicker (`gateC_2match.log`) recurs or is eliminated.
   - Only enable `DM_VK_MALI_READBACK_OPT=1` or tag `mali-m6d-verified` after clean 2-match verification on the clean APK.
2. **M6E — Reduce `tgt 10` `gw_up` (`55.25 s`, `151.5 GB`) & `dirty_scan` (`28.03 s`)** (do not start until M6D-F decision gate is approved).
3. **Preserve Invariants**:
   - Never overwrite `D:\MaliPeanutGPT-Releases\MaliPeanutGPT-v0.1-FirstKickoff.apk`.
   - Keep `V.mali_staging == 0` (Adreno/Turnip) untouched.
   - Keep nighttime brightness flickering and daytime replay/cutscene flickering tracked separately.