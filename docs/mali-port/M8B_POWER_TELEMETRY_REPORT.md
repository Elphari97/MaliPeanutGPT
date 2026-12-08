# M8B-0A Power Telemetry & Watt Overlay Report

## 1. Implementation (`PowerMonitor.java`, `Overlay.java`, `Hud.java`, `HudSettings.java`, `GameActivity.java`)

- **Non-Root Battery Telemetry (`PowerMonitor.java`)**:
  - Samples at **~1 Hz** (`950 ms` minimum interval) via `BatteryManager` (`BATTERY_PROPERTY_CURRENT_NOW`, `BATTERY_PROPERTY_CURRENT_AVERAGE`, `BATTERY_PROPERTY_CHARGE_COUNTER`) and `ACTION_BATTERY_CHANGED` (`EXTRA_VOLTAGE`, `EXTRA_TEMPERATURE`, `EXTRA_LEVEL`, `EXTRA_SCALE`, `EXTRA_STATUS`, `EXTRA_PLUGGED`).
  - **OEM Validation**:
    - Guards against `Integer.MIN_VALUE`, `0`, implausible voltage (`<= 2500 mV` or `> 5500 mV`, with `> 100_000` µV-to-mV normalization), and implausible wattage (`< 0.15 W` or `> 45.0 W`).
    - Computes discharge power as `P(W) = abs(current_uA) * voltage_mV / 1_000_000_000.0` only when discharging.
    - Explicitly distinguishes **Charging / USB-plugged (`CHG`)** from **Discharging**: never reports USB charging current as device consumption and never integrates charging samples into discharge `Wh` or `mJ/frame`.
    - Reports **`N/A`** when reliable discharge data is unavailable (never fabricates readings).
  - **Metrics Provided**:
    - Instantaneous discharge `W`, 5s rolling avg `W`, 30s rolling avg `W`, session avg `W`, peak `W`, timestamp-integrated `Wh` (`elapsedRealtimeNanos()`), and `mJ/frame` (`W * 1000 / fps`).
  - **CSV Telemetry**: Writes `logs/<title>-power-<ts>.csv` (`timestamp_ms,fps,frame_time_ms,gpu_busy_ms,cpu_replay_ms,current_ua,voltage_mv,power_w,battery_temp_c,thermal_status,res_scale,cpu_affinity,charging`) when the `power` overlay item is active.
- **Zero-Overhead In-App Overlay Integration**:
  - Reuses Peanut Native's swapchain-drawn `Overlay.Block` (`nxhost_overlay_set`), requiring no `SYSTEM_ALERT_WINDOW` permission and adding zero extra SurfaceView layers.
  - Added `"power"` (`Battery Power (W / Wh / mJ)`) to `Overlay.ITEMS` & `HudSettings.LABELS`, plus **`Compact (Watt)`** and **`Full (Detailed)`** presets alongside `Minimal`, `Normal`, `Custom`, and master `Off`.

## 2. Device Validation Results (`0.6-m8b-diag1` on Xiaomi 15T Pro)

- **Observed Telemetry (`0100C49025D3E000-power-20261201-173634.csv`, `130` samples, USB disconnected)**:
  - `BATTERY_PROPERTY_CURRENT_NOW`: valid µA readings (`405,000` – `2,342,000 µA`), `voltage_mv`: `3839` – `3887 mV`, `charging=0` on all 130 samples.
  - **Session Discharge Power (`130` samples, ~2 min)**: `min 1.56 W`, **`avg 6.36 W`**, `median 7.27 W`, `peak 8.99 W`.
  - **Active Gameplay (`>= 45 FPS`, `96` samples)**: **`avg 6.96 W`**, `peak 8.99 W`.
  - **Battery Temperature**: `34.1°C -> 36.2°C` over ~2 minutes (`level 52%` after reconnect).
- **Overlay Overhead**: `0` crashes, `0` `SIGSEGV`, `0` `GROUP_ERROR_FATAL`; gameplay FPS (`55.82–56.4 fps`) matched RC1 baseline (`56.0 fps`) with Watt overlay + 1 Hz CSV active.
- **Note**: `6.96 W` average discharge in gameplay confirms why extended 10-minute sessions climb to `43.6°C` and establishes our concrete baseline for reaching `~4.0 W` in M8B.
