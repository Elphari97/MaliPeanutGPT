# Next Task

1. **M8B-1c Optional Same-APK A/B**:
   - Run 2-minute `DM_VK_MALI_GW_ROW_OPT2=0` vs `=1` on `0.6-m8b-1c` (`Balanced`, `1.0x`) if desired.
2. **Phase 5 — `dirty_scan` (`46.5s`) / `gw_sync` (`28.4s`) & `M8B-3b..6b` + `M8B-0D2`**:
   - Reduce `dirty_scan` (`46.5s`) and `gw_sync` (`28.4s`) in `vka_tex.c`, reassess GPU bandwidth/barriers/passes (`M8B-3b..6b`), and validate `M8B-0D2` (`DM_VK_NANSCAN=1`), Manager Mode, and Pause/Resume.
