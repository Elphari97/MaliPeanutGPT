# Next Task

Milestone 6D-R (`M6D_R_STABILIZATION_REPORT.md`) achieved **PARTIAL PASS** on `mali-port-dev` with `DM_VK_MALI_READBACK_OPT=0` (default).

## Decision Gate & Next Priorities

1. **Resolve Late-Match `GROUP_ERROR_FATAL` (`status 0x...2c3`) under `READBACK_OPT=1`**:
   - Investigate `fb_alias=1550` and sparse virtual-pool aliasing / end-of-match transitions where `14` `GROUP_ERROR_FATAL` events occurred at frame `24,660–24,703` in `gateC_2match.log`.
   - Re-verify 2 full consecutive matches with `0` `GROUP_ERROR_FATAL` before enabling `DM_VK_MALI_READBACK_OPT=1` or tagging `mali-m6d-verified`.
2. **M6E — Reduce `tgt 10` `gw_up` (`55.25 s`, `151.5 GB`) & `dirty_scan` (`28.03 s`)** (do not start until M6D-R decision gate is approved).
3. **Preserve Invariants**:
   - Never overwrite `D:\MaliPeanutGPT-Releases\MaliPeanutGPT-v0.1-FirstKickoff.apk`.
   - Keep `V.mali_staging == 0` (Adreno/Turnip) untouched.
   - Keep nighttime brightness flickering and daytime replay/cutscene flickering tracked separately.