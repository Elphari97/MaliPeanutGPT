# M8B-0B Resolution Scale Audit & Diagnostic Report

## 1. End-to-End Trace (`ResScale.java` -> `GameActivity.java` -> `vka_resscale.inc` -> `vka_draw.c`)

1. **Launcher UI & SharedPreferences (`ResScale.java`)**:
   - `ResScale.row()` stores `res_scale` per game in quarters (`2 = 0.5x`, `3 = 0.75x`, `4 = 1x`, `5 = 1.25x`, `6 = 1.5x`, `8 = 2x`), defaulting to `1x` (`ONE = 4`).
   - `ResScale.hidden(id)` only hides the row for games with `render_cfg` rows in `game.tsv`. FC27 (`0100C49025D3E000/game.tsv`) has no `render_cfg`, so `ResScale` is visible and emits `DM_RES_SCALE=0.5` or `0.75` in `GameActivity.settingsEnv()` (`GameActivity.java:676`).
2. **Backend Scaling Mechanism (`dm/gfx/vk_android/vka_resscale.inc`, `vka_draw.c`, `vka_tex.c`)**:
   - `vka_rs_init()` parses `DM_RES_SCALE` once at device startup.
   - Render targets are **only** scaled on first use if `rs_can_locked()` passes: `ST_ZERO`, non-POT-square, 2D single-layer/single-level/1x-sample, blit-capable format, and **no `VK_IMAGE_USAGE_STORAGE_BIT`**.
   - **Critical Finding (Why 0.5x / 0.75x can silently revert to 1x on Frostbite / FC27)**:
     - Whenever a scaled image encounters a pass with an unscaled target (`RS_WHY_PASS_MIX`), a compute/storage write (`RS_WHY_STORAGE`), a mixed pixel-fetch shader (`RS_WHY_FETCH_MIX`), a stand-in upscaler (`RS_WHY_STANDIN`), or B2T/T2B/upload, `rs_set_locked(im, cb, 0, why, 0)` scales it back to `1x` **and permanently adds its `(width, height, format, flags)` shape to `g_rs_deny`** (`shapes kept at 1x`).
     - Frostbite (FC27) relies heavily on compute/storage passes and mixed post-process fetches on its primary render targets (`1920x1080` / `1280x720`), meaning a single storage or fetch-mix pass can lock the primary render-target shape at `1x` for the rest of the session (`effective_scale = 1.00`).
3. **Diagnostic Logging Added (`0.6-m8b-diag1`)**:
   - `GameActivity.java`: logs `requestedScale=...` in `mali-config` and passes it to `Overlay` / `PowerMonitor` CSV.
   - `vka_resscale.inc`: `vka_rs_stats()` now emits `[vk] res-diag: requested_scale=... effective_scale=... native_render_extent=... scaled_render_extent=... scaled_render_target_count=... excluded_render_target_count=... reason_for_scale_override=...` every 300 frames.

## 2. Next Verification Step (On-Device `0.6-m8b-diag1`)

- Run FC27 at `1.0x`, `0.75x`, and `0.5x` and inspect `[vk] res-diag:` in the log to verify exact `scaled_render_target_count`, `excluded_render_target_count`, and `reason_for_scale_override` before deciding whether a scoped Frostbite-safe override (e.g. allowing storage/fetch-mix exclusions per-image instead of shape-wide `g_rs_deny`) is needed.
