# Next Task

1. **M8B-0C CPU Affinity A/B (`0.6-m8b-0b3`)**:
   - Test FC27 at `0.75x` / `0.5x` with `CPU affinity = Balanced` (`cpu0..6`, excluding prime core) vs `Auto` while unplugged to measure Watt & thermal reduction toward `4–5 W`.
2. **M8B-0D Lighting Flicker Capture**:
   - Run a 30s pitch-edge test with `DM_VK_NANSCAN=1` in `env.txt` to isolate whether HDR/Auto-Exposure NaNs trigger the pitch-edge flicker.
3. **Next Efficiency Phase**:
   - Reduce `stage_writes` (`6.16–6.77 us/draw`) before `DM_VK_PUSH_DELTA` comparison, and validate Gates G & K (Manager Mode, Pause/Resume).
