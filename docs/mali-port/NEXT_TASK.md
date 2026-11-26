# Next Task

Milestone 5C (`m5c-tex-readback`, commit `142a753`) is built and verified on host tests.

## Immediate Next Steps

1. **On-Device Xiaomi 15T Pro Validation (`m5c-tex-readback-142a753-debug.apk`)**:
   - Preserve saves and env (`DM_VK_MALI_STAGING=1`, `DM_VK_PSO_ASYNC=0`).
   - Run Kick Off -> Start Match, capture screenshots of visual state (menu, loading, pitch/stadium/players/HUD) and full `.log`.
   - Inspect `M5C stall step #1..#12` (exact offending RP/CS in the 4s match-start frame), `M5C texprof` breakdown, `readback_wait`, and `bytes_from_gpu`.
   - Optionally run an A/B pass with `DM_VK_CLASSIC_RP=1` if the match-start stall persists inside a dynamic rendering pass.
