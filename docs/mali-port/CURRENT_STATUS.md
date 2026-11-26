# MaliPeanutGPT — Current Status

Updated: `2026-11-26` (M4A + M4B committed at `b55357d`; M4C in progress with `m4c-diag4` diagnostic APK built).

## Active Branch & Baseline

- **Active branch**: `mali-port-dev`
- **Clean M4A+M4B checkpoint**: `b55357d` (`mali-port: checkpoint M4A diagnostics and M4B narrow integer RT fix`)
- **Modified runtime files (Milestones 2–4C)**:
  - [vka_dev.c](../../dm/gfx/vk_android/vka_dev.c), [vka_readiness.c](../../dm/gfx/vk_android/vka_readiness.c), [vka_mem.c](../../dm/gfx/vk_android/vka_mem.c), [vka_draw.c](../../dm/gfx/vk_android/vka_draw.c), [vka_exec.c](../../dm/gfx/vk_android/vka_exec.c), [vka_tex.c](../../dm/gfx/vk_android/vka_tex.c), [vka_tbuf.c](../../dm/gfx/vk_android/vka_tbuf.c) (Adreno/Turnip path preserved).

## Latest Build (M4C Diagnostic — `m4c-diag4`)

- **Artifact**: `.mali-dev/artifacts/peanut-mali-gpt-0100C49025D3E000-m4c-diag4-b55357d-dirty-debug.apk`
- **APK SHA-256**: `C0955A8DDC2637737C4C82817F7F2AF01A2EE2B137A2A7F1873469571ED86E47`

## Verification Summary

- **M4A (`M4A_BASELINE_REPORT.md`)**: Selftest & FC27 baseline captured.
- **M4B (`M4B_INTEGER_RT_REPORT.md`)**: Narrow integer RT fix verified (selftests 18/18 PASS).
- **M4C (In Progress)**:
  - **Main Menu**: Renders cleanly (Real Madrid / AS Roma / Bayern Munich scenes, crests, players); CPU BC3/BC4/BC5/BC7 decodes verified in `0100C49025D3E000-20261126-162235.log`.
  - **Team Selection**: Still shows 3 striped UI/logo boxes, missing/striped text, speckled player skin (arms + left player face), and striped thighs.
  - **M4C.3 GPU-written BC alias sync** (`mali_bc_alias_sync_locked` in `vka_tex.c`): Tested in `m4c-bc-alias-sync` (`160607.log`), did not trigger because `g_bc_sync` only matches `live_first(src->mem)` and no `dst` BCn image shared `src->mem` (`0x4101466c00`, `0x41015bc600`).
  - **Diagnostic logging (`DM_VK_M4C_DUMP=1`)**: Added `M4C ui draw` in `vka_draw.c` (`m4c-diag4`) to capture exact `tid`/`serial`/`mem`/`format` of Team Selection broken UI/logo/skin draws.
  - **Kick Off**: Still hits `[RED] vk: GPU: fence 1596 not reached after 2.0 s` after ~3s load (out of M4C UI/texture scope unless shared root cause).
