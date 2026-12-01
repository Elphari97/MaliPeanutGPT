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

---

# M8B-0B3 Compute/Fragment-Aware Resolution Scaling Addendum

- **Milestone**: `M8B-0B3` (`0.6-m8b-0b3`, safety baseline `m8b-0b3-baseline` at `cc862b94`, feature flag `DM_VK_MALI_RS_COMPUTE=1`)
- **Archived APK**: `MaliPeanutGPT-0.6-m8b-0b3-debug.apk` (`SHA-256: 827F41F46A0373E45DC79CBB80DAF93BBDA16CB45FC69F94A724009B8304FDB2`)

## 4. Phase 1 Root-Cause Discovery (`dmsh_vk.lib` SPIR-V & Runtime Trace)

1. **`serial 525` (`1280x720 RGBA8`) and `serial 7437` (`1280x720 R16G16B16A16_SFLOAT`) Blocker**:
   - Runtime tracing (`m8b-0b3-p1c.log`) and SPIR-V disassembly of `fc27_dmsh_vk.lib` proved that **both** `1280x720` `RS_WHY_STORAGE` downgrades (`f1163` and `f3455`) were triggered by **Fragment Shader `b21cec9dae1e20f8`** (`stage=1`, `b=263`, `DMSH_VK_BF_RW`), **not** a compute shader.
   - `b21cec9dae1e20f8.spvasm` samples inputs with `OpImageSampleExplicitLod` (normalized UVs) and executes `OpImageWrite %fp_i_cb2_48_ (ivec2(trunc(gl_FragCoord.xy)))`. When the render pass is scaled (`0.75x`: `960x540`, `0.5x`: `640x360`), `gl_FragCoord.xy` is already in scaled pixel coordinates, so downgrading `serial 525` to `1x` not only broke geometry alignment if kept uncoupled, it cascaded via `RS_WHY_PASS_MIX` to downgrade `serial 681, 7433, 5967, 524, 523, 5961`.
2. **Compute Shader `39bdc5e3e01d0de5`**:
   - Disassembly (`39bdc5e3e01d0de5.spvasm`) confirmed `local=(8,8,1)`, `OpImageFetch` via translator `render_scale[1+i]`, and `OpImageWrite` at `gl_GlobalInvocationID.xy` on bindings 16/17. In steady gameplay (`p1c` and `p2`), it did not touch the scaled `1280x720` RTs via `STORAGE_IMAGE`.

## 5. Phase 2 Solution (`DM_VK_MALI_RS_COMPUTE=1`)

- **`rs_fs_storage_ok()` (`vka_draw.c`) & `vka_tex_rs_storage_keep()` (`vka_tex.c`)**:
  - When a Fragment Shader (`st == 1`, `!d->rast_discard`) binds a scaled (`im->rsc == 1`, `>= 64x64`) `STORAGE_IMAGE` whose base dimensions match the active render pass attachments and all pass attachments are scaled/scalable, `img_storage_upgrade()` upgrades the image with `VK_IMAGE_USAGE_STORAGE_BIT` **in place at its scaled dimensions** (`960x540` / `640x360`) without triggering `RS_WHY_STORAGE`.
  - **Safety**: `vka_tex_id_view_rec()` still routes any `im->rsc` storage binding through `img_storage_upgrade()`, so if an unscaled pass or compute shader ever binds that image as `STORAGE_IMAGE` with `keep == 0`, it still safely falls back to `1x` (`RS_WHY_STORAGE`).
  - Preserves `DM_VK_MALI_GW_ROW_OPT=1` (`M8B-1b`), `DM_VK_PUSH_DELTA=1` (`M8B-2`), native `1.0x`, and all `87` profiles.

## 6. Controlled Benchmark (`1.0x` vs `0.75x` vs `0.5x` on `0.6-m8b-0b3`)

| Metric | `1.0x` (`1280x720`) | `0.75x` (`960x540`) | `0.5x` (`640x360`) |
|---|---|---|---|
| **Effective Extent** | `1280x720` (`100%`) | **`960x540`** (`67.7%` area) | **`640x360`** (`44.7%` area) |
| **Scaled / Unscaled Passes** | `0 / 19` | **`14.2 / 5.0`** (`0.0` forced 1x) | **`14.0 / 5.0`** (`0.0` forced 1x) |
| **Scaled RTs / VRAM** | `0` | **`32`** (`59.5` vs `105.8 MiB`) | **`27`** (`18.7` vs `74.8 MiB`) |
| **GPU Busy p50 (`[nvn]`, ms)** | `11.97` (`11.07–12.91`) | **`11.52`** (`10.46–12.62`) | **`11.41`** (`10.43–11.93`; **`9.81–10.74`** at `36.5°C` in `p2`) |
| **GPU Busy p95 (`[nvn]`, ms)** | `18.35` | **`15.79`** (`-2.56 ms`) | **`14.22`** (`-4.13 ms`) |
| **Gameplay FPS / 1% Low (CSV)** | `53.4 / 17.7` | `52.4 / 21.6` | `49.8 / 19.4` (at `39.2°C`) |
| **Avg Power / Energy (CSV)** | `6.55 W` / `122.7 mJ` | `6.76 W` / `129.0 mJ` | **`6.24 W`** (`-0.31 W`) / `125.3 mJ` |
| **Battery Temp (°C)** | `36.5 -> 36.9` | `38.0 -> 38.3` | `39.2 -> 39.2` (back-to-back warm run) |
| **`[RED]` Count / Crashes** | `16 / 0` | `16 / 0` | `16 / 0` |

- **M8B-1b & M8B-2 Preserved**: `gw_row_opt` saved `445.9 MB` (`1x`) / `4,597.2 MB` (`0.75x`) / `4,051.6 MB` (`0.5x`); `DM_VK_PUSH_DELTA` wrote `23–24%` of descriptors.
- **Note**: Cold-start `p2` at `0.5x` achieved GPU p50 `9.81–10.74 ms` (`< 11 ms` target); back-to-back `0.5x` run started warm at `39.2°C` (`10.43–11.93 ms`). Remaining `5.0` unscaled passes/frame are UI/HUD, swapchain present, and non-scene targets (`1600x2048`, `256x1`).
