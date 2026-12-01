# Next Task

1. **Optional Device A/B Tests on `0.6-m8b-1b` (`Peanut Mali M8B-1b`)**:
   - **M8B-0C CPU Affinity A/B**: Test FC27 with `CPU affinity = Balanced` (`cpu0..6`, excluding `3.73 GHz` prime) vs `Auto` while unplugged to measure Watt & thermal reduction.
   - **M8B-0D Lighting Flicker Capture**: Run a 30s pitch-edge test with `DM_VK_NANSCAN=1` in `env.txt` to isolate whether HDR/Auto-Exposure NaNs trigger the flicker.
   - **Gates G & K**: Test Manager Mode and Prepare Pause/Resume.
2. **Next Efficiency Phase (Toward 4 W / <40°C)**:
   - Extend `DM_RES_SCALE` to handle Frostbite `NVN_TEXTURE_FLAGS_IMAGE` / compute targets safely so `0.75x` scales all primary passes (pulling GPU busy `<11 ms`).
   - Reduce `stage_writes` (`6.16–6.77 us/draw`) before `DM_VK_PUSH_DELTA` comparison.
