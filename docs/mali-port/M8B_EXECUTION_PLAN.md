# M8B Execution Plan — Operation Efficiency (Road to 60 FPS / 4 Watts)

- **Branch**: `m7a-upstream-019-fullstack`
- **Safety Checkpoint**: `m8b-baseline-checkpoint` (on `0b1f308f`, over RC1 `03dc1b16` / `m7c-v0.5-preview-rc1`)
- **Primary Target**: Xiaomi 15T Pro (Dimensity 9400+, ARM Mali-G925 stock Vulkan driver), EA SPORTS FC 27 (`0100C49025D3E000`), native 60 FPS without framegen.
- **RC1 Baseline**: `56.0` -> `53.3–54.0` FPS (thermal drift as battery climbs `36.7°C` -> `43.6°C`), GPU busy `p50 12.7–14.6 ms / p90 14.8–15.9 ms`, replay `~16 ms/frame` (`draws 9.4 ms`, `tex prepare 5.4 ms`), `0` crashes.

## Execution Phases

1. **M8B-0A — Real-Time Power Monitoring & Watt Overlay**:
   - Non-root `BatteryManager` telemetry (`CURRENT_NOW`, `CURRENT_AVERAGE`, `CHARGE_COUNTER`, `EXTRA_VOLTAGE`, `EXTRA_TEMPERATURE`, `EXTRA_LEVEL`, `EXTRA_STATUS`) with OEM unit/sign validation, charging vs discharging separation, 1 Hz sampling, rolling 5s/30s/session/peak W, Wh & mJ/frame, CSV session telemetry, and 3-mode in-app overlay (`Off`, `Compact`, `Detailed`) integrated into `Overlay.java` / `Hud.java`.
2. **M8B-0B — Resolution Scale Audit & Fix**:
   - Trace Launcher UI -> Prefs -> `GameActivity` -> `DM_VK_*` / `DM_GRAPHICS_SCALE` -> `vka_dev.c` / `vka_tex.c` / `vka_draw.c` / `vka_fsr.c` / `vka_gsr2.c`; add diagnostic logging (`requested_scale`, `effective_scale`, extents, scaled/excluded RT counts) and fix no-op scaling if confirmed.
3. **M8B-0C — CPU Affinity & Core Selection**:
   - Runtime `/sys/devices/system/cpu/` + `sched_getaffinity` topology discovery (no hardcoded core IDs), per-game Auto / Custom / validated Presets UI, native JNI `sched_setaffinity` / `pthread` thread-aware support with graceful fallback to Auto.
4. **M8B-0D — Lighting Flicker Investigation**:
   - Diagnose pitch-edge lighting flicker on FC27 RC1 (HDR/exposure/bloom/B2T-mirror/aliasing) with targeted toggles & captures without disabling Bloom/HDR/Auto Exposure.
5. **Diagnostic Baseline APK**: Build & archive M8B Diagnostic APK before `M8B-1..6`.
6. **M8B-1 to M8B-6 — Evidence-Driven Backend Optimizations** (one major commit each, flag-gated):
   - `M8B-1`: Texture prepare fast path (`5.4 ms/frame`).
   - `M8B-2`: Descriptor & draw path optimization (`16.51 us/draw`).
   - `M8B-3`: Barrier deduplication (`~71 barriers/frame`).
   - `M8B-4`: Mali TBDR render pass consolidation (`~39 passes/frame`).
   - `M8B-5`: Submission batching (`~81 partial submits/frame`).
   - `M8B-6`: Frame pacing optimization.
7. **M8B-7 — Integrated Benchmark & Thermal Validation** (non-charging, thermal-safe `<43°C`).
