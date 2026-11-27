# Next Task

Milestone 6D (`M6D_MEMORY_OWNERSHIP_REPORT.md`, `M6D_BENCHMARK.md`) achieved **PARTIAL PASS** on `mali-port-dev` with `DM_VK_MALI_READBACK_OPT=0` (default).

## Decision Gate & Next Priorities

1. **M6D Extended Validation & `GROUP_ERROR_FATAL` Investigation**:
   - Investigate the `2` `GROUP_ERROR_FATAL` warnings at frame `2637` in `gateB_runB_pass.log` (check `fb_alias=639` / sparse virtual pool aliases over `CPU_NO_ACCESS` physical pools).
   - Run 2-consecutive-match extended validation with `DM_VK_MALI_READBACK_OPT=1` before enabling by default or tagging `mali-m6d-verified`.
2. **M6E — Reduce `tgt 10` `gw_up` (`55.25 s`, `151.5 GB`) & `dirty_scan` (`28.03 s`)**:
   - Avoid GPU->CPU->GPU round-trips for `NVN_TEXTURE_TARGET_BUFFER` (`tgt 10`) in `vka_tex_prepare()` when the backing data is already in `s.mali_mapped`.
3. **Preserve Invariants**:
   - Never overwrite `D:\MaliPeanutGPT-Releases\MaliPeanutGPT-v0.1-FirstKickoff.apk`.
   - Keep `V.mali_staging == 0` (Adreno/Turnip) untouched.
   - Keep nighttime brightness flickering and daytime replay/cutscene flickering tracked separately.