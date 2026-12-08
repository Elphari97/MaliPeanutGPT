# MaliPeanutGPT — Community Preview 1 Release Notes

- **Release Title**: **MaliPeanutGPT — Community Preview 1**
- **Version**: `0.22.0-community-preview.1` (`Pre-release`)
- **APK File**: `MaliPeanutGPT-CommunityPreview-1.apk`
- **Catalog**: `153/153` game profiles, Generic Host (`libnxhost.so`), on-device native shader/pack builder included.
- **Note**: This is an experimental **Community Preview**, **not** a Stable 1.0 release.

---

## Project Introduction

**MaliPeanutGPT** is an experimental fork of [Peanuts Native](https://github.com/igawa6/peanuts-native) (`v0.1.11-1`) focused on improving compatibility, stability, and performance on **ARM Mali GPUs** using the **stock Android Vulkan driver** (no root or custom GPU drivers required).

---

## Major Improvements

- **Mali Stock-Driver Compatibility**: Copy-mode shadow buffer synchronization (`DM_VK_MALI_STAGING`) and virtual/sparse pool resolution for drivers without placed memory maps.
- **FC27 Native 60 FPS Improvements**: Host-cached staging, dirty-chunk tracking, row-scoped GPU writeback sync, and descriptor caching.
- **Mali Compatibility Controls (`Game Settings › Advanced › Mali Compatibility`)**:
  - **Texel Buffer GPU Writeback** (`DM_VK_TBUF_GW`, default `OFF` on Mali)
  - **G-buffer Recovery** (`DM_VK_MALI_PASS_DUP_NULL`, `"BOTW needs this ON."`)
  - **ClipDistance Emulation** (`DM_VK_MALI_CLIP_EMU`, experimental opt-in for Demon Slayer 2)
- **Simplified Mali Texture Controls (`Game Settings › Advanced › Mali Texture`)**:
  - `Mali backend profile` (`Auto`, `Compatibility`, `Balanced`, `Performance`)
  - `BCn Decoder` (`CPU` / `GPU` / `Auto`)
  - Simple ON/OFF toggles for **BCn Alias** and **ASTC Compression (4x4)**
- **Graphics Settings (`ZeroFG` + `True Super Resolution`)**:
  - **ZeroFG** is the sole user-facing Frame Generation engine (Fixed x2 & FluidMotion `40/45/50→60`).
  - **True Super Resolution** (`FSR 1`, `SGSR 1`, `1.0x` Native bypass) and verified `Render → ZeroFG → SR → Present` fusion.
- **Recommended Game Profiles**: Data-driven per-Title-ID recommendations with user consent (`Use Recommended Settings`, `Keep My Current Settings`, `Review Settings`).
- **Mali Driver UI Cleanup**: System driver remains default; Snapdragon/Adreno/Turnip download sources are hidden on Mali devices, with optional links to third-party experimental PanVK projects.

---

## Tested Hardware & Validated Games

- **Physically Tested Device**: Xiaomi 15T Pro (MediaTek Dimensity 9400+, **ARM Immortalis-G925 MC12**, ARM stock Vulkan `1.3.278` `v1.r49p1-03bet0`).
- **Other Mali GPUs & PanVK Drivers**: Unverified in this Community Preview.
- **Validated Reference Titles** *(historical reference measurements, not guaranteed performance)*:
  - **EA SPORTS FC 27** (`0100C49025D3E000`): ~57.74 FPS avg, ~5.07 W at 0.75x (`TBUF_GW=OFF`, `Classic RP=ON`, `BCn=GPU`, `Alias=ON`, `ASTC=ON`).
  - **Zelda: Breath of the Wild** (`01007EF00011E000`): ~24.51 FPS avg native (`G-buffer Recovery=ON`, `Classic RP=ON`, `TBUF_GW=OFF`).
  - **Stray** (`010075101EF84000`): ~29.65 FPS avg native (`TBUF_GW=OFF`, `Classic RP=ON`, `ASTC=ON`).
  - **Demon Slayer: The Hinokami Chronicles 2** (`0100AD80208A8000`): ~27.6 native → ~60.2 presented FPS (`ClipDistance Emulation=ON`, `TBUF_GW=ON`, `Classic RP=ON`, `ZeroFG x2` in Gate D3).
  - **Hogwarts Legacy** (`0100F7E00C70E000`): Boot & short gameplay verified with **Dynamic Rendering (`Classic RP=OFF`)**.
- **Remaining 148 Catalog Titles**: Untested.

---

## Clean Installation & Shader Rebuild Warning (IMPORTANT)

> **Back up your data before uninstalling any previous version!**
> Migrating from earlier experimental builds requires a **clean installation** and **rebuilding shaders from scratch** for every game. Do **not** restore old shader caches or pipeline caches.

1. Open your existing app and back up saves via **Game Settings › Saves › Back up saves** (and note any custom **Extra environment** lines).
2. Verify your backup is accessible in your file manager.
3. Uninstall the previous experimental APK.
4. Install `MaliPeanutGPT-CommunityPreview-1.apk` and verify its SHA-256 checksum.
5. Restore your saves and tap **Prepare** to rebuild shaders from scratch (first launch may take longer).

---

## Known Limitations

- Non-G925 Mali GPUs and third-party PanVK drivers are unverified.
- `ClipDistance Emulation` is bounded to static `ClipDistance[0]`, single-sample, no GS/TES, no `CullDistance`, no `EarlyFragmentTests`, and nonfinite `NaN` values are not discarded on `r49p1`.
- 148 of 153 catalog titles remain untested. See [KNOWN_ISSUES.md](KNOWN_ISSUES.md) and [GAME_COMPATIBILITY.md](GAME_COMPATIBILITY.md).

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

## Credits & Feedback

- **Upstream**: [Peanuts Native — igawa6](https://github.com/igawa6/peanuts-native), [Banana Native — moceure](https://git.eden-emu.dev/moceure/BananaNative), [nxnative — seedds](https://github.com/seedds/nxnative)
- **Components**: [ZeroFG — hy300leosquizz-ctrl](https://github.com/hy300leosquizz-ctrl/ZeroFG), `bc_decoder` (Skyline/SwiftShader, `MPL-2.0`)
- **Third-Party Drivers**: [FristOneRR PanVK](https://github.com/FristOneRR/FristOneRR-Panvk-Driver), [PanVK G925](https://github.com/adesyaefull/panvk-kbase-android-g925-release)
- **Bug Reports**: Use the GitHub Issue Templates (strip personal info from logs; never upload keys, firmware, or game packs).
