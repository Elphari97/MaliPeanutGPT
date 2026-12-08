# MaliPeanutGPT — Test Methodology & Result Classifications

## 1. Result Classifications

Every documented experiment in MaliPeanutGPT uses one of six standardized classifications:

- **PASS**: Verified against the stated gate criteria (exact pass scope is always specified; a boot or synthetic test is never reported as full-game compatibility).
- **FAIL**: Reproduced failure, crash, rendering defect, or oracle mismatch under the tested configuration.
- **PARTIAL**: Some sub-gates passed while others failed or remained blocked.
- **INCONCLUSIVE**: Evidence was noisy, confounded by multiple variables, or lacked required telemetry.
- **UNVERIFIED**: Not tested on the target build or lacking inspectable logs.
- **SUPERSEDED**: Historical finding replaced by a newer root-cause fix or newer build evidence.

## 2. Controlled Validation Methods

1. **Single-Variable A/B Gates**: Isolate one `DM_VK_*` or `DM_FG_*` variable at a time while holding device, driver, resolution scale, FPS cap, and scene constant.
2. **CPU Exact-Rational Oracle (`IC-G18V`, `IC-G18G-R`)**: Standalone 4D Sutherland-Hodgman + Vulkan top-left rasterization reference comparing GPU depth/stencil/color/atomic readbacks bit-for-bit across finite and nonfinite edge cases.
3. **Power & Thermal Telemetry (`PowerMonitor.java`)**: Non-root ~1 Hz `BatteryManager` discharge current/voltage logger separating charging vs discharging, reporting rolling 5s/30s/session/peak Watts, `mJ/frame`, and battery temperature (°C).
4. **Texture & Pipeline Profilers**: `M5C texprof` (`gw_sync`, `dirty_scan`, `gw_row_opt`), `M9C-D astc_prof` (`elig`, `inel`, `transcodes`, `dem`, `saved`), `VkQueryPool` GPU timestamps, and `verify_apk.py` (`153/153` profile/seed check).
