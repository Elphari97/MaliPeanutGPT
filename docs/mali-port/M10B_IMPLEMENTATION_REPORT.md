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

## 2. Device Smoke Verification (Xiaomi 15T Pro, `0.8-m10b-adaptive`)

- **FC27 (`0100C49025D3E000-20261204-110323.log`)**:
  - `[mali-diag]` confirmed `Mali-G925-Immortalis MC12`, `drv_id=9(arm-prop)`, `r=49p1`, `staging=1`, `host_cached=1`, `imageless=1`, `dyn_rp=1`, `classic render passes (Mali default, imageless)`, `HOST_CACHED` shadow buffers.
  - Reached `frame 2042`, `52.1–60.0 fps`, `0` crashes, `0` new `[RED]`s.
- **BOTW (`01007EF00011E000-20261204-110415.log`)**:
  - Reached `frame 1411`, `30.8–59.8 fps`, `M11C dup_diag: 1701 passes / 3402 dropped`, `classic render passes (DM_VK_CLASSIC_RP, imageless)`, `0` crashes.

---

## 3. Pending Gate Before Final M10B Acceptance

Per M10B-0 requirements, the following physical-device validations remain **pending** before creating the final `m10b-validated` tag or advancing to M10C:
1. **FC27 (`0100C49025D3E000`)**: Two complete Kick Off matches.
2. **Stray (`010075101EF84000`)**: Regression run (~30 FPS, clean color, `0` crashes).
3. **Extended Power & Temperature Comparison**: Unplugged discharge comparison against M11D / M9C-D++.
4. *(Optional diagnostic check)*: `DM_VK_CONV_FB=1` quick smoke check on Mali-G925 to exercise the conventional `VkFramebuffer` fallback path on hardware.
