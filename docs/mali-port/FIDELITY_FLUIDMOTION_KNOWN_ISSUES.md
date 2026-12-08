# Operation Fidelity: FluidMotion — Known Issues & Gaps

1. **Power Cost Above `40–45 real FPS` with `Zero Full`**:
   - Running FC27 at `42–44 real FPS` simultaneously with `Zero Full` (`4.1–5.6 ms` FG GPU) averaged `6.25 W` (`charging=0` in `074334.log`), higher than Native 60 (`5.46 W`).
   - Recommendation: Use `30→60` for maximum battery savings (`4.30 W`), or `40→60` / `45→60` for improved motion/latency over `30→60`; `Zero Adaptive` (FM-F) is not yet implemented to downshift `Zero Full -> Zero Light -> ReallyZero` automatically under GPU load.
2. **GPU Saturation at `Base FPS = 50`**:
   - Setting `Base FPS = 50` in FC27 (`1280x720`, ASTC 4x4, `Zero Full`) reaches GPU saturation around `40.5–42.8 real FPS`; the fractional resampler adapts cleanly to `~60.3 FPS` output with `drop=0`, but `50` real FPS is not sustained alongside `Zero Full` at 1x resolution.
3. **Incomplete Validation Scope**:
   - No isolated 3-min power benchmark was run separately for `40→60` or `45→60` alone (only mixed interactive sessions).
   - 2-full-match thermal/endurance validation remains incomplete.
   - `Fixed x3 / x4` and `90/120/144 FPS` targets (FM-H) and `Zero Adaptive` (FM-F) are not yet implemented/validated.
   - Stray and BOTW were validated on `fidelity-fg-x2-validated` (`28ba2331`), not re-run on `c7f68e26`.
4. **Guest Motion Vectors**:
   - Not feasible at the generic NVN Vulkan replay layer without game-specific Frostbite render-target heuristics (documented in [FM_A_MOTION_LATENCY_AUDIT.md](FM_A_MOTION_LATENCY_AUDIT.md)).
