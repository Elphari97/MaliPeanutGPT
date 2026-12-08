# MaliPeanutGPT — Community Preview Release Notes

- **Build**: `MaliPeanutGPT-0.22.0-guardian` (`operation-hyrule-ii`)
- **APK File**: `MaliPeanutGPT-0.22.0-guardian-nativepack-debug.apk`
- **APK SHA-256**: `C31928B6DA3BD3511167CCEEEE52A4702FEFB3F14C2C88D1F05E83014E6D8B93`
- **Catalog**: `153/153` game profiles, Generic Host enabled, native on-device shader/pack builder included.

---

## What's New

1. **Mali Compatibility Controls (Game Settings › Advanced)**:
   - **Texel Buffer GPU Writeback** (`DM_VK_TBUF_GW`, default `OFF` on Mali)
   - **Mali G-buffer Recovery** (`DM_VK_MALI_PASS_DUP_NULL`, default `OFF`; `ON` fixes BOTW G-buffer textures)
   - **ClipDistance Emulation** (`DM_VK_MALI_CLIP_EMU`, default `OFF`, Experimental; enables Demon Slayer 2 on stock Mali)
2. **Simplified Mali Texture Settings**:
   - Simple **ON/OFF** toggles for **BCn Alias** and **ASTC Compression (4x4)** alongside **Mali backend profile** and **BCn Decoder** (`CPU` / `GPU` / `Auto`).
3. **Recommended Game Profiles**:
   - Data-driven per-Title-ID recommendations for validated titles (**FC27**, **Zelda BOTW**, **Stray**, **Demon Slayer 2**, **Hogwarts Legacy**) with user consent popup (`Use Recommended Settings` / `Keep My Current Settings` / `Review Settings` / `Remember my choice`).
4. **Mali Driver UI Cleanup**:
   - ARM System driver remains the default (no custom driver required). Snapdragon/Adreno/Turnip download sources are hidden on Mali devices, with optional links to third-party experimental PanVK projects (`FristOneRR-Panvk-Driver` and `panvk-kbase-android-g925-release`).

---

## Clean Installation & Backup Instructions (IMPORTANT for Public Release)

For this public unified Community Preview release, **clean installation and rebuilding shaders from scratch is required** (do NOT reuse old shader caches or packs from earlier builds).

### Step 1 — Back Up Your Saves & Settings BEFORE Uninstalling
1. Open your existing MaliPeanutGPT app.
2. For each game, open **Game Settings › Saves › Back up saves** (saves are exported to shared storage `/sdcard/Switch2/save-backups/<title ID>/` or your chosen folder, which Android does not delete on uninstall).
3. Note or screenshot any custom **Extra environment** lines you want to keep.
4. Confirm your save backup `.zip` / folder is visible in your file manager before proceeding.

### Step 2 — Uninstall Old Build & Install Community Preview
1. Uninstall the older MaliPeanutGPT APK.
2. Install `MaliPeanutGPT-0.22.0-guardian-nativepack-debug.apk` (verify SHA-256 above).
3. Grant **All files access**, configure your **Firmware** and **Game folder**, and tap **Prepare** to rebuild shaders from scratch for each game.
4. Restore your saves via **Game Settings › Saves › Restore saves**.

---

## A Note from the Developer

> MaliPeanutGPT is simply a fork of Peanut Native developed by someone with no professional background in IT or software engineering.
>
> It is not intended to be the best or the only solution for Nintendo Switch emulation. It is simply another option for the community, particularly for Mali GPU users.
>
> Every emulator, driver, and project has its own strengths and limitations. Please choose whichever solution works best for your device and each individual game.
>
> At the end of the day, the goal is to enjoy playing games, not to compete over which emulator is better.
>
> Happy gaming!

---

## Credits

- [Peanuts Native — igawa6](https://github.com/igawa6/peanuts-native)
- [Banana Native — moceure](https://git.eden-emu.dev/moceure/BananaNative)
- [nxnative — seedds](https://github.com/seedds/nxnative) (MIT)
- [ZeroFG — hy300leosquizz-ctrl](https://github.com/hy300leosquizz-ctrl/ZeroFG) (Apache-2.0 OR GPL-2.0-or-later)
- [FristOneRR PanVK Driver](https://github.com/FristOneRR/FristOneRR-Panvk-Driver) & [PanVK G925 Android Release](https://github.com/adesyaefull/panvk-kbase-android-g925-release) (Third-party experimental Mali drivers)
- All upstream contributors and testers.
