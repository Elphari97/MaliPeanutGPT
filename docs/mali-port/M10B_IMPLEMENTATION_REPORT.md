# M10B — The Adaptive Machine: Implementation & Smoke Verification Report

**Date**: `2026-12-04`  
**Branch**: `m10-operation-legacy` (from `m10u-0111-validated` `02ddf6f9`)  
**APK**: `.mali-dev/artifacts/MaliPeanutGPT-0.8-m10b-adaptive-debug.apk` (`115,073,590` B, SHA-256 `1D683FC201CCE9523D764697C2635BA5C30EE289989772A5B0E5E83EF043F5E2`, `verify_apk.py PASS`: `153/153` profiles, `153` seeds)

---

## 1. Substages Implemented

| Substage | Commit | Summary |
|---|---|---|
| **M10B-0** | `56509074` | Recorded M10U baseline limits & `zenithblue-oss/panvk-kbase-android` custom-driver research ([M10B_CUSTOM_DRIVER_RESEARCH.md](M10B_CUSTOM_DRIVER_RESEARCH.md)). |
| **M10B-1** | `186533bc` | Added `V.drv` (`vka.h`, `vka_dev.c`) fingerprinting (`vendorID`, `deviceID`, `driverID` ARM proprietary vs Mesa PanVK `20`, `r<major>p<minor>` parser) and structured `[mali-diag]` logging (zero rendering changes). |
| **M10B-2** | `4579b81f` | Audited Vulkan 1.3 dependencies (`vka_dev.c`, `vka_draw.c`, `vka_tex.c`): relaxed `< 1.3` hard block to `>= 1.1` **only** when `timelineSemaphore` (`1.2` or `VK_KHR_timeline_semaphore`) + `extendedDynamicState 1+2` (`1.3` or `VK_EXT_extended_dynamic_state{,2}`) are present; added `V.dyn_rp` check and conventional `VkFramebuffer` cache (`fb_obtain_conv` + `vka_fb_forget_view`) when `!V.imageless`. |
| **M10B-3** | `57503705` | Implemented `Auto` / `Compatibility` / `Balanced` / `Performance` policies (`V.mali_policy`, `DM_VK_MALI_POLICY`, `Prefs.java`, `GameSettings.java`); separated ARM proprietary vs PanVK paths (no `libGLES_mali` `robustBufferAccess` or Classic RP default on PanVK; `V.mali_staging` fallback on PanVK only when `!placed && !fd_alias`; BCn decode keyed on `!hw_bcn`). Preserved `Mali-G925` (`Performance` + `HOST_CACHED=1` + `Classic RP`) and existing user settings migration. |
| **M10B-4** | `2af4a209` | Enhanced `vka_readiness.c` exportable report with `driver.kind`, `driver.armMajor/Minor`, `feature.imagelessFramebuffer`, `feature.extendedDynamicState`, `mali.policy`, `mali.initCheck`, and `mali.initReason`. |

---

## 2. Full Device Validation (Xiaomi 15T Pro, `0.8-m10b-adaptive`, Unplugged)

- **EA SPORTS FC 27 (`0100C49025D3E000`) — Two Complete Matches**:
  - **Match 1 (`0100C49025D3E000-20261204-111918.log`, `31,131` frames, `530` CSV samples, unplugged)**:
    - `[mali-diag]`: `Mali-G925-Immortalis MC12`, `drv_id=9(arm-prop)`, `r=49p1`, `staging=1`, `host_cached=1`, `imageless=1`, `dyn_rp=1`, `classic render passes (Mali default, imageless)`, `HOST_CACHED` shadow buffers, `policy=Performance (override)` (migrated saved M6G profile).
    - **Gameplay (`>=45 fps`, `n=492`)**: **`59.41 FPS`** (`47.31` 1% low) | Session: `57.30 FPS` | Pace median: `59.90 FPS`.
    - **GPU / CPU**: `GPU busy p50 12.70 ms`, `replay recording 13.60 ms`.
    - **Power / Thermals**: **`5.32 W`** avg (`8.14 W` max), `36.4 -> 41.3°C`, **`0` crashes**.
  - **Match 2 (`0100C49025D3E000-20261204-131350.log`, `26,767` frames, `447` CSV samples, unplugged)**:
    - **Gameplay (`>=45 fps`, `n=429`)**: **`59.51 FPS`** (`45.87` 1% low) | Session: `58.60 FPS` | Pace median: `59.90 FPS`.
    - **GPU / CPU**: `GPU busy p50 12.10 ms`, `replay recording 10.40 ms`.
    - **Power / Thermals**: **`6.28 W`** avg (`11.40 W` max), `27.2 -> 37.4°C`, **`0` crashes**.
  - **Baseline Comparison (`M9U` `58.95 FPS / 5.93 W`, `M9C-D++` `58.48 FPS / 5.65 W`)**: Zero FPS or power regression (`59.41–59.51 FPS`, `5.32–6.28 W`).
- **Stray (`010075101EF84000-20261204-111655.log`, `2,198` frames, `70` CSV samples, unplugged)**:
  - Pace median: **`30.10 FPS`** (CSV session `29.51 FPS`), `GPU busy p50 25.40 ms`, `5.15 W` avg, `35.9°C`, `0` crashes.
- **BOTW (`01007EF00011E000-20261204-110415.log`, `1,411` frames)**:
  - `30.8–59.8 FPS`, `M11C dup_diag: 1701 passes / 3402 dropped`, `classic render passes (DM_VK_CLASSIC_RP, imageless)`, `0` crashes.

---

## 3. Remaining Open Items (Out of M10B Scope)

- **Vulkan 1.1 / 1.2 & PanVK Hardware Validation**: Code paths and conventional `VkFramebuffer` fallback are implemented (`M10B-2`/`M10B-3`), but physical validation on pre-1.3 Mali GPUs (`G57/G68/G78/G610`) and `panvk-kbase-android` awaits community / multi-device testing (**M10D**).
- **M10C / Frame Generation**: Not started, per M10B scope rules. Ready to proceed to **M10C** upon user approval.
