# Next Task — Milestone 4C: FC27 UI, Font & Logo Recovery (Resume)

## Immediate Next Step

1. **Collect `m4c-diag4` phone log** from user:
   - APK: `.mali-dev/artifacts/peanut-mali-gpt-0100C49025D3E000-m4c-diag4-b55357d-dirty-debug.apk` (`C0955A8DDC2637737C4C82817F7F2AF01A2EE2B137A2A7F1873469571ED86E47`)
   - Env: `DM_VK_MALI_STAGING=1`, `DM_VK_M4C_DUMP=1`
   - Repro: Boot FC27 -> Kick Off -> Team Selection (wait 3–5s so `M4C ui draw` logs all broken logos, text, and player skin textures).
2. **Analyze `M4C ui draw` lines** in the returned `.log` to pinpoint the exact `tid`, `serial`, `mem`, and `format` of:
   - Striped team-selection logo/UI boxes
   - Missing/striped menu & pause-card text
   - Speckled skin & striped thighs
3. **Trace & fix root cause**:
   - Inspect why those specific textures are corrupted (`vpool->phys` aliasing, `upload_`, `mali_sync`, `copy_t2t`, `g_bc_sync` cross-mem / offset matching, `bcrt`, or descriptor/view swizzle).
   - Remove temporary `DM_VK_M4C_DUMP` prints before finalizing the clean M4C fix commit.
4. **Finalize M4C deliverables**:
   - Build & verify clean fix APK on phone.
   - Create `docs/mali-port/M4C_UI_TEXTURE_REPORT.md` with before/after results (menu text, striped team logos, player skin, missing body parts, Kick Off status).
   - Update `CURRENT_STATUS.md` and `NEXT_TASK.md`, then run `dm/tools/tests/test_docs.py`.
