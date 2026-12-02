# Next Task

1. **M9B-4 Complete (`m9b4-gemini-validated`) — Awaiting Approval for Next Milestone**:
   - `0.7-m9b4-gemini-rc1` (`m9b4-gemini-rework`, `153/153` profiles, `49028D6D...`) passed GPU/CPU/Auto device alias self-tests (`7/7 PASS`, `failures=0`, including `13x7`, `BC3/BC7`, `4488x4488` synthetic atlas) and FC27 Alias OFF/ON unplugged regression (`57.56 -> 57.85 FPS`, `5.78 -> 5.79 W`, `0` regressions).
   - `DM_VK_MALI_BC_ALIAS=0` remains default OFF pending broader real-game BC alias workload validation (e.g., Sparking! ZERO).
   - Next on approval: evaluate promoting `DM_VK_MALI_BC_ALIAS=1` on real alias-heavy titles or proceed to **M9C Adaptive Texture Transcoding** (ASTC/ETC) and `PN_LOCK_SPIN` controlled A/B.
2. **Protected Baseline (`M8B Final`, `0.6-m8b-final`, `87/87` profiles)**:
   - Validated on Xiaomi 15T Pro (`58.72 FPS` gameplay, `43.5` 1% low, `12.31 ms` GPU p50, `15.26 ms` GPU p95, `5.95 W`, `101.3 mJ/frame`, `41.7°C` peak, `0` crashes).
3. **Deferred**:
   - `M8B-0D2` pitch-edge lighting flicker (`DM_VK_NANSCAN=1`) and CPU affinity revalidation.
   - Future milestones (`M10` custom driver, `M11` BOTW) not yet started.
