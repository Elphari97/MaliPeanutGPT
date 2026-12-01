# Current Status

- **Branch**: `m7a-upstream-019-fullstack` (`0.6-m8b-1b` / tag `m8b-integrated-v1`)
- **M8B Operation Efficiency (Phase 0–7)**:
  - **M8B-0A**: `PowerMonitor.java` (~1 Hz `BatteryManager` + CSV) & `Compact (Watt)` / `Full (Detailed)` overlay verified on Xiaomi 15T Pro (USB disconnected).
  - **M8B-0B**: Diagnosed `0.50x` no-op (`[vk] res scale: 2.0 scaled / 17.2 at 1x` passes due to `RS_WHY_PASS_MIX` on Frostbite `1280x720` targets).
  - **M8B-0C**: Runtime CPU topology discovery (`cpu0..3` `2.40 GHz`, `cpu4..6` `3.30 GHz`, `cpu7` `3.73 GHz`) & per-game `Auto` / `Perf` / `Bal` / `Eff` / `Custom` affinity UI installed.
  - **M8B-0D**: Pitch-edge lighting flicker hypotheses documented (`DM_VK_NANSCAN=1` capture pending).
  - **M8B-1 / 1b + M8B-2**: `DM_VK_MALI_GW_ROW_OPT=1` (`3,177.3 MB` saved in ~2m) + `DM_VK_PUSH_DELTA=1` on Mali (`21–25%` descriptors pushed) reduced gameplay power from `6.96–7.01 W` (`8.99 W` peak) to **`6.48 W` (`7.86 W` peak)**, `6.03 W` session avg, `55–59 FPS`, `0` crashes.
- **Baselines preserved**: `m7c-v0.5-preview-rc1` (`03dc1b16`), `m8b-baseline-checkpoint` (`0b1f308f`), `m8b-diag1` (`c141e586`).
- **Pending Device Tests**: CPU Affinity A/B (`Balanced`/`Efficiency` vs `Auto`), `DM_VK_NANSCAN=1` pitch-edge capture, Gate G (Manager Mode), Gate K (Prepare Pause/Resume).
