# Current Status

- **Branch**: `m7a-upstream-019-fullstack` (`0.6-m8b-0b3`)
- **M8B-0B3 Resolution Scale Recovery**: **Completed & Verified (`1.0x / 0.75x / 0.5x`)**
  - `DM_VK_MALI_RS_COMPUTE=1` (`vka_draw.c`, `vka_tex.c`) keeps scaled `STORAGE_IMAGE` targets scaled across Fragment Shaders writing `gl_FragCoord.xy` (`b21cec9dae1e20f8`) while preserving `RS_WHY_STORAGE` fallback for incompatible compute/unscaled passes.
  - On FC27 (`0.5x` / `0.75x`): **`14.0–14.2 / 19` passes scaled** (`forced_1x_passes = 0.0`, `pass mix = 0`), `pixel_area_pct` reduced to **`67.7%` (`0.75x`) / `44.7%` (`0.5x`)**, `27–32` images scaled, GPU p95 reduced from `18.35 ms` (`1x`) to **`15.79 ms` (`0.75x`) / `14.22 ms` (`0.5x`)**, GPU p50 **`9.81–10.74 ms`** (cold `0.5x`) / `11.41 ms` (warm `39.2°C`), `0` crashes, `M8B-1b` (`4.05–4.60 GB` saved) and `M8B-2` (`DM_VK_PUSH_DELTA=1`) preserved.
- **Baselines preserved**: `m7c-v0.5-preview-rc1` (`03dc1b16`), `m8b-integrated-v1` (`a7eb4248`), `m8b-0b2-baseline`, `m8b-0b3-baseline` (`cc862b94`).
