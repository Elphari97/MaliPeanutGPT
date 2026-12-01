# Current Status

- **Branch**: `m7a-upstream-019-fullstack` (`0.6-m8b-diag1`)
- **M8B Diagnostic Baseline (M8B-0A..0D)**: **Built & Archived** (`MaliPeanutGPT-0.6-m8b-diag1-debug.apk`, pending device run once Xiaomi 15T Pro cools)
  - **M8B-0A**: `PowerMonitor.java` (~1 Hz `BatteryManager`, charging/discharging separation, W / 5s / 30s / avg / peak / Wh / mJ/frame + CSV) + `Compact (Watt)` / `Full (Detailed)` overlay.
  - **M8B-0B**: Resolution scale diagnostic logging (`[vk] res-diag:`) + trace of `g_rs_deny` / `RS_WHY_STORAGE` / `RS_WHY_FETCH_MIX` on Frostbite.
  - **M8B-0C**: Runtime CPU topology discovery (`Native.cpuTopology()` + `CpuAffinity.java`), per-game `Auto` (default) / `Performance` / `Balanced` / `Efficiency` / `Custom cores...` UI.
  - **M8B-0D**: Pitch-edge lighting flicker investigation plan (`M8B_LIGHTING_FLICKER_REPORT.md`).
- **RC1 Baseline Preserved**: `03dc1b16` (`m7c-v0.5-preview-rc1`), `0b1f308f` (`m8b-baseline-checkpoint`), `.mali-dev/artifacts/m7c-v0.5-preview-rc1/MaliPeanutGPT-v0.5-preview-rc1-debug.apk` (`E5EE527B...`).
- **Pending Gates**: Gate F (`PARTIAL`: 1 match / `30,900+` frames, stopped at `43.6°C`), Gate H (`OBSERVED`: `36.7°C -> 43.6°C`), Gates G & K (`PENDING`).
