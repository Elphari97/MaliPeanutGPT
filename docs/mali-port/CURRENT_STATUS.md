# MaliPeanutGPT — Current Status

Updated: `2026-11-26` (Milestone 3 verified on Xiaomi 15T Pro; ready for Milestone 4 root-cause graphics fixes).

## Active Branch & Baseline

- **Active branch**: `mali-port-dev` (branched from `exp-gpt` at `aad5e71`; Phase 01 commit `3d42b0e`).
- **Modified runtime files (Milestones 2–3)**: [vka_dev.c](../../dm/gfx/vk_android/vka_dev.c), [vka_readiness.c](../../dm/gfx/vk_android/vka_readiness.c), [vka_mem.c](../../dm/gfx/vk_android/vka_mem.c), [vka_draw.c](../../dm/gfx/vk_android/vka_draw.c), [vka_exec.c](../../dm/gfx/vk_android/vka_exec.c), [vka_tex.c](../../dm/gfx/vk_android/vka_tex.c), [vka_tbuf.c](../../dm/gfx/vk_android/vka_tbuf.c) (Adreno/Turnip path preserved).

## Latest Build (Milestone 3)

- **Artifact**: `.mali-dev/artifacts/peanut-mali-gpt-0100C49025D3E000-milestone3-sync2-3d42b0e-dirty-debug.apk`
- **APK SHA-256**: `6841A9B689101EAA222F37900760EE2FB79E7AD7D917401D9F9BBA7519E0A50A`

## Milestone 3 Verification Summary (`0100C49025D3E000-20261126-144727.log` + Screenshots)

- **Fixed**:
  - Zero `GROUP_ERROR_FATAL (0x250002c2)` Mali GPU MMU faults.
  - 3D Locker Room (Real Madrid / AS Roma crests, players, lighting, shadows) and Team/Kit Select 3D room now render cleanly.
- **Remaining Symptoms (Scoped to Milestone 4)**:
  1. Dashed/striped UI squares (Team Select cards, HUD portrait/text) & missing menu text.
  2. Team Select player skin artifacts (noisy blocks, striped arms, missing knees).
  3. Kick Off 3D football pitch & players remain black (stadium roof silhouette + HUD + radar render).
