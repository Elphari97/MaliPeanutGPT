# Next Task

Milestone 5B (`m5b-sync-fix`, commit `3466ae6`) is built and verified on host tests.

## Immediate Next Steps

1. **On-Device Kick Off Validation (Xiaomi 15T Pro)**:
   - Install `peanut-mali-gpt-0100C49025D3E000-m5b-sync-fix-3466ae6-debug.apk` (preserve saves and `DM_VK_MALI_STAGING=1`, `DM_VK_PSO_ASYNC=0`).
   - Verify M4C non-regression (main menu text, team logos, player skin, faces, full body parts).
   - Enter Kick Off match and capture screenshots + full runtime log.
   - Check `M5B diag (frame-300)` and any `M5B stall part` / `fence-stall` lines to verify whether the 4.9 s GPU stall / flicker is resolved or pinpoint the exact offending draw/dispatch/shader if a GPU stall remains.
