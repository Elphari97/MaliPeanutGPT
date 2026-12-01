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

## 2. Measured Device Evidence (`0.6-m8b-diag1` at `0.5x`, `0100C49025D3E000-20261201-173634.log`)

- **Confirmed Root Cause of User Observation**:
  - `res-diag: requested_scale=0.50 effective_scale=0.50 ... scaled_render_target_count=13 excluded_render_target_count=5`
  - `[dm] [vk] res scale: x0.50, 13 images scaled 4.4 MiB (17.7 MiB at 1x); passes per frame 2.0 scaled / 17.2 at 1x / 0.0 forced to 1x by a mix; scale-ups 21; scale-downs 5 [pass mix 3, ..., fetch mix 2, ...]`
  - **Why `0.5x` looked and performed almost identically to `1.0x`**:
    - Out of `19.2` render passes per frame, **only `2.0` passes/frame** (half-res `640x360` -> `320x180` post/auxiliary targets) were actually scaled, while **`17.2` passes/frame remained at `1x`**!
    - The primary `1280x720` depth/render targets (`serial 182`, `692`, `724`) were initially scaled to `640x360`, then immediately hit **`down (pass mix): its pass has a target that cannot be scaled`** and were permanently locked into `g_rs_deny` at `1x` because their pass paired them with an unscalable primary color target (e.g., `VK_IMAGE_USAGE_STORAGE_BIT` / `NVN_TEXTURE_FLAGS_IMAGE` / `from_mem` / `vpool` in Frostbite).
    - Consequently, `GPU busy p50/p90` at `0.50x` (`12.3–13.0 / 14.9–15.1 ms`) and gameplay FPS (`52.5–56.4 fps`) stayed nearly identical to `1.0x` (`12.7 / 14.8 ms`).
  - **Scope Note**: Scaling Frostbite's `IMAGE`/compute-shared primary targets safely requires compute-shader / storage-image scale support beyond simple render-target scaling; therefore, general `DM_RES_SCALE` currently only scales non-storage/non-mixed `640x360` sub-passes on FC27 (~10% of passes), explaining the negligible visual/GPU delta.
