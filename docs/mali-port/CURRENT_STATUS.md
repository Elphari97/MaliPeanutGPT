# Current Status

- **Branch**: `m7a-upstream-019-fullstack` (`0.6-m8b-0b2c`, tag `m8b-0b2c`)
- **M8B-0B2 Resolution Scale Recovery**: **Maximum Safe Partial Recovery Implemented & Verified at `0.5x`**
  - `DM_VK_MALI_RS_RECOVER=1` fixed `rt_storage` pre-rejection (`vka_tex.c`), tentative `IMAGE` scaling, and `rs_fetch_fix` mixed-fetch downgrades (`vka_draw.c`).
  - At `0.50x` on FC27: `18` images scaled, `3.0–5.2` passes/frame scaled, menu/intro `1280x720 -> 640x360` scaled, gameplay `55.45–59.60 FPS`, `0` crashes, `M8B-1b` (`579` hits / `4.34 GB` saved) and `M8B-2` (`DM_VK_PUSH_DELTA=1`) preserved.
  - Genuine remaining blocker documented: 2 `1280x720` compute `STORAGE_IMAGE` targets (`RS_WHY_STORAGE` at `f1163`, `f4363`) keep the coupled gameplay MRT pass at `1x` to avoid compute `imageStore` corruption.
- **Baselines preserved**: `m7c-v0.5-preview-rc1` (`03dc1b16`), `m8b-integrated-v1` (`a7eb4248`), `m8b-0b2-baseline` (`a7eb4248`).
