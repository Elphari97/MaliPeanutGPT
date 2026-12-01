# M8B-0B2 Resolution Scale Recovery Report

- **Milestone**: `M8B-0B2` (`0.6-m8b-0b2c`, commit `a4b92a2d`, feature flag `DM_VK_MALI_RS_RECOVER=1`)
- **Primary Title**: EA SPORTS FC 27 (`0100C49025D3E000`) on Xiaomi 15T Pro (Mali-G925 stock driver)

---

## 1. Root-Cause Chain (Observed in `0B2-Diag`, `0B2`, `0B2b`, `0B2c`)

1. **Heuristic `rt_storage` Blocker (`vka_tex.c:604`)**:
   - `img_create_()` unconditionally added `VK_IMAGE_USAGE_STORAGE_BIT` (`rt_storage = 1`) to every color render target `>= 960x540`, even when `d->flags` lacked `NVN_TEXTURE_FLAGS_IMAGE` (`flags=0x8`).
   - `rs_can_locked()` rejected every image with `VK_IMAGE_USAGE_STORAGE_BIT`, blocking all `1280x720` color targets and forcing depth targets (`1280x720`) down via `RS_WHY_PASS_MIX`.
2. **`NVN_TEXTURE_FLAGS_IMAGE` MRT Coupling (`vka_resscale.inc:67`)**:
   - Even after deferring `rt_storage`, `1280x720` targets with `flags=0xc` (`NVN_TEXTURE_FLAGS_IMAGE`) were paired in MRT passes with `flags=0x8` targets, causing `RS_WHY_PASS_MIX` at frame 65.
3. **`rs_fetch_fix` Mixed-Fetch Downgrade (`vka_draw.c:1964`)**:
   - Allowing tentative scaling of `NVN_TEXTURE_FLAGS_IMAGE` targets (`0B2b`) scaled `17` images (`3.0–5.2` passes/frame), until shader `39bdc5e3e01d0de5` hit `RS_WHY_FETCH_MIX` because one compatible 2D fetch input was still at `1x`.
   - Updating `rs_fetch_fix` (`0B2c`) to scale compatible fetch inputs first (`vka_tex_rs_up`) **completely eliminated** `1280x720` `RS_WHY_FETCH_MIX` downgrades.
4. **Genuine Hardware/Shader Blocker (`RS_WHY_STORAGE` at frame `1163` and `4363`)**:
   - In actual Kick Off gameplay (`0100C49025D3E000-20261201-183827.log`), `1280x720 RGBA8` (`serial 525`, `flags=0xc`) at frame `1163` and `1280x720` (`serial 7503`, `flags=0x4`) at frame `4363` are genuinely bound as `VK_DESCRIPTOR_TYPE_STORAGE_IMAGE` by compute shaders (`imageLoad`/`imageStore`).
   - Because compute shaders write using unscaled pixel coordinates and dispatch dimensions, `img_storage_upgrade()` (`vka_tex.c:3952`) must safely return them to `1x` (`RS_WHY_STORAGE`), which in turn pulls coupled MRT pass attachments (`serial 523, 524, 681, 6324, 6330, 7499`) back to `1x` via `RS_WHY_PASS_MIX`.

---

## 2. Measured Results at `0.50x` (`0.6-m8b-0b2c` vs `0.6-m8b-diag1`)

| Metric | `0.6-m8b-diag1` (`0.50x` pre-fix) | `0.6-m8b-0b2c` (`0.50x` recovered) | Delta |
|---|---|---|---|
| **Scaled Images / Memory** | `13` (`4.4 MiB` vs `17.2 MiB`) | **`18`** | `+5` images |
| **Scaled / Unscaled Passes** | `2.0 / 17.0` (`92.1%` pixel area) | **`3.0 / 16.1`** (`88.2%` pixel area; `5.2` peak in `0B2b`) | `+1.0`–`+3.2` passes |
| **Menu / Intro (`f0–f1163`)** | Primary `1280x720` blocked at `1x` | **Full `1280x720 -> 640x360`** until frame `1163` | Recovered |
| **Steady Gameplay FPS** | `52.5–56.4 FPS` | **`55.45–59.60 FPS`** (`f3600: 59.60 FPS`, `1% low 28.22–29.42`) | `+3 FPS` |
| **GPU Busy p50 / p90 (ms)** | `12.3–13.0 / 14.9–15.1` | **`12.5–12.9 / 14.6–15.4`** (`11.8/13.9` in `0B2b`) | Slight/moderate |
| **Gameplay Discharge Power** | `6.96 W` (`8.99 W` peak) | **`6.88 W`** (`8.76 W` peak) | `-0.08 W` |
| **M8B-1b `gw_row_opt` + M8B-2** | `6.36 W` session avg | **`579` hits (`4.34 GB` saved), `0` crashes** | Preserved |

---

## 3. Conclusion & Remaining Blocker

- **Maximum Validated Partial Improvement Delivered**: Under `DM_VK_MALI_RS_RECOVER=1`, `DM_RES_SCALE=0.5x` genuinely scales the menu/intro `1280x720 -> 640x360` and all non-storage `640x360 -> 320x180` half-res lighting/post-process passes (`18` images, visible `0.5x` softening reported by user, `0` crashes).
- **Remaining Blocker for 100% Scene Scaling in FC27**: Scaling the main gameplay `1280x720` MRT pass requires scaling compute `STORAGE_IMAGE` (`imageLoad`/`imageStore` + `vkCmdDispatch` grid dimensions) on `serial 525` (`RGBA8`) and `serial 7503`. Removing `RS_WHY_STORAGE` without compute coordinate/dispatch scaling would corrupt compute output and was **rejected** to preserve rendering correctness.
- **Controlled `0.75x` vs `1.0x` Comparison**: Pending user run at `0.75x` and `1.0x` on `0.6-m8b-0b2c` if desired.
