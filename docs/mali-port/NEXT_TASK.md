# Next Task

Milestone 4C (FC 27 UI, Font, Logo & Player Skin Recovery) is verified complete on Xiaomi 15T Pro (`m4c-fix2`).

## Immediate Next Steps

1. Commit Milestone 4C clean checkpoint on `mali-port-dev` (when requested by user).
2. **Milestone 5 — Gameplay & Stability Verification**:
   - Enter an actual Kick Off match on Xiaomi 15T Pro (`DM_VK_MALI_STAGING=1`, `DM_VK_PSO_ASYNC=0`).
   - Verify pitch, stadium, crowd, ball, HUD/radar, players, and frame pacing in live gameplay.
   - Check if `DM_VK_PSO_ASYNC=1` (or targeted prewarm/warmup) can be re-enabled without missing limbs once shaders are cached, and profile `copy_bt` / `texture prepare` overhead.
