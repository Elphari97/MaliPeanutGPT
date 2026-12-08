<p align="center">
  <img src="docs/images/malipeanutgpt-logo.png" alt="MaliPeanutGPT Logo" width="220" />
</p>

<h1 align="center">MaliPeanutGPT</h1>

<p align="center">
  <strong>Experimental ARM Mali GPU fork of Peanuts Native / Banana Native</strong><br />
  Focused on stock Android Vulkan driver compatibility, stability, and performance — no root required.
</p>

---

## Community Preview Status

**MaliPeanutGPT `0.22.0-community-preview.1`** is an **experimental Community Preview**, **not** a Stable 1.0 release.

- It includes the full **153-game** upstream Peanuts Native catalog (`dm/games/`), Generic Host (`libnxhost.so`), and the on-device native shader/pack builder.
- **Important**: Having 153 game profiles in the catalog does **not** mean all 153 games are playable. Only **5 titles** have been validated on Mali-G925; the remaining **148 titles** are **Untested**.
- See [GAME_COMPATIBILITY.md](GAME_COMPATIBILITY.md) for verified test results and [KNOWN_ISSUES.md](KNOWN_ISSUES.md) for current limitations.

---

## Project Introduction & Relationship to Upstream

**MaliPeanutGPT** is a fork of [Peanuts Native](https://github.com/igawa6/peanuts-native) (`v0.1.11-1`), which is itself built on [Banana Native](https://git.eden-emu.dev/moceure/BananaNative) and [nxnative](https://github.com/seedds/nxnative).

Upstream Banana Native / Peanuts Native primarily targets Qualcomm Adreno / Turnip GPUs where Vulkan extensions such as `VK_EXT_map_memory_placed`, opaque FD aliasing, and native `ClipDistance` are available. ARM Mali's stock Android Vulkan driver lacks several of these extensions, which previously caused black screens, GPU MMU faults, texture corruption, or shader crashes.

MaliPeanutGPT addresses these Mali stock-driver limitations through capability-gated Vulkan workarounds, shadow-buffer synchronization, software/GPU BCn decoding, optional ASTC transcoding, bounded `ClipDistance` emulation, and Mali-tuned Frame Generation / Super Resolution — while preserving upstream Adreno/Turnip code paths.

---

## Supported and Tested Hardware

### Physically Validated Device
- **Device**: Xiaomi 15T Pro
- **SoC**: MediaTek Dimensity 9400+
- **GPU**: ARM Immortalis-G925 MC12
- **Driver**: ARM stock Android Vulkan system driver (`Vulkan 1.3.278`, `v1.r49p1-03bet0`)
- **Root / Custom Driver**: Not required

### Other Mali GPUs & Custom Drivers (Unverified)
- Do **not** assume all Mali GPU generations behave identically. Older Bifrost and Valhall Mali GPUs (such as `Mali-G57`, `G68`, `G78`, `G610`, `G710`, `G715`, `G720`) are **theoretically compatible** via capability-gated fallbacks, but are **physically unverified** in this Community Preview.
- **ARM Stock System Driver** is the **recommended default**.
- Third-party experimental PanVK drivers are **optional** and **unverified** for general gameplay:
  - [FristOneRR PanVK Driver](https://github.com/FristOneRR/FristOneRR-Panvk-Driver) *(check repository for supported Mali architectures)*
  - [PanVK G925 Android Release](https://github.com/adesyaefull/panvk-kbase-android-g925-release) *(specifically targets Mali-G925 kbase)*
  - These are independent third-party projects; MaliPeanutGPT does not bundle their binaries or guarantee their functionality, and stock-driver validation does not imply custom-driver validation.

---

## Major Improvements

Only features actually implemented and verified in this repository are listed below:

- **Mali Stock-Driver Compatibility (`DM_VK_MALI_STAGING`)**: Copy-mode shadow buffer architecture and virtual/sparse pool address resolution for drivers lacking placed memory maps.
- **FC27 Native 60 FPS Improvements**: Host-cached staging optimizations, row-scoped GPU writeback sync, dirty-chunk tracking, and descriptor caching.
- **Mali Memory & Staging Optimizations**: Per-game `Mali backend profile` (`Auto`, `Compatibility`, `Balanced`, `Performance`) and capability-driven `vka_drv_info` policy selection.
- **Mali-Specific Vulkan Workarounds**: Classic Render Pass default on Mali (`M11D`), linear writeback `g_gw` tracking (`H2A`), and conventional `VkFramebuffer` fallback.
- **GPU BCn Decoding**: Software (`CPU`), GPU compute (`GPU`), and thresholded (`Auto`) BC1–BC7 texture decoding.
- **BCn Alias (`DM_VK_MALI_BC_ALIAS`)**: Simple ON/OFF control for ordered same-command-buffer BCn alias synchronization.
- **ASTC Texture Compression (`DM_VK_MALI_TEX_OUTPUT`)**: Simple ON/OFF control for GPU-computed BCn-to-ASTC 4x4 transcoding to reduce image VRAM footprint.
- **BOTW G-buffer Recovery (`DM_VK_MALI_PASS_DUP_NULL`)**: Simple ON/OFF control (`"BOTW needs this ON."`) deduplicating identical G-buffer color attachment slots.
- **Texel Buffer GPU Writeback Controls (`DM_VK_TBUF_GW`)**: Per-game ON/OFF control (`"OFF for FC27, BOTW and Stray. ON for Demon Slayer 2."`).
- **ClipDistance Emulation (`DM_VK_MALI_CLIP_EMU`)**: Capability-gated SPIR-V `BuiltIn ClipDistance` lowering to ordinary varying + fragment prologue discard (experimental opt-in, enables Demon Slayer 2 on stock Mali).
- **ZeroFG Frame Generation**: Sole user-facing Frame Generation engine (`OFF` / `ZeroFG` Fixed x2 & FluidMotion `40→60` / `45→60` / `50→60`).
- **True Super Resolution**: Spatial GPU Super Resolution (`FSR 1 EASU+RCAS`, `SGSR 1 1-Pass`, `1.0x` Native bypass).
- **Combined Frame Generation & Super Resolution**: Verified `Render → ZeroFG → SR → Present` pipeline.
- **Per-Game Mali Compatibility Controls**: Unified `ADVANCED / Mali Compatibility` and `ADVANCED / Mali Texture` sections with deterministic UI-to-ENV resolution.
- **Recommended Game Profiles**: Data-driven Title-ID recommendations with explicit user consent (`Use Recommended Settings`, `Keep My Current Settings`, `Review Settings`).

---

## Installation & Clean Migration Instructions

> [!WARNING]
> **Back up your data before uninstalling any previous version!**
> Migrating from earlier experimental MaliPeanutGPT builds to Community Preview 1 requires a **clean installation** and **rebuilding shaders from scratch**. Do **not** restore old shader caches or pipeline caches (`vk_pipelines-fp0.bin`).

1. **Back up game saves**: Open your existing MaliPeanutGPT app → **Game Settings › Saves › Back up saves** for each game (saves export to shared storage such as `/sdcard/Switch2/save-backups/<title ID>/`).
2. **Back up per-game settings**: Note or screenshot any custom **Extra environment** lines or per-game settings you wish to re-apply.
3. **Back up other user data**: Ensure your game dumps/packs/keys/firmware are stored safely outside the app's private data directory.
4. **Verify your backup**: Open your file manager and confirm the exported save `.zip` / backup folder is present and readable.
5. **Uninstall the previous experimental APK**.
6. **Install `MaliPeanutGPT-CommunityPreview-1.apk`** (verify the SHA-256 checksum from the release page).
7. **Restore user data**: Grant **All files access**, configure your **Keys**, **Firmware**, and **Game folder** in **Settings › Library**, and restore your saves via **Game Settings › Saves › Restore saves**.
8. **Rebuild shaders from scratch**: Tap **Prepare** for each game. **First launch may take longer** due to fresh shader compilation and pipeline building.

---

## Recommended Game Profiles & Compatibility Summary

MaliPeanutGPT includes built-in **Recommended Settings** prompts for the 5 validated titles below (measured on Xiaomi 15T Pro, ARM stock `r49p1`; historical reference figures, not guaranteed performance):

| Game | Title ID | Key Recommended Settings | Reference Result |
|---|---|---|---|
| **EA SPORTS FC 27** | `0100C49025D3E000` | `TBUF_GW=OFF`, `Classic RP=ON`, `BCn=GPU`, `Alias=ON`, `ASTC=ON` | ~57.74 FPS avg (`5.07 W`, Gate A) |
| **Zelda: Breath of the Wild** | `01007EF00011E000` | `G-buffer Recovery=ON`, `TBUF_GW=OFF`, `Classic RP=ON` | ~24.51 FPS avg (Gate B) |
| **Stray** | `010075101EF84000` | `TBUF_GW=OFF`, `Classic RP=ON`, `ASTC=ON` | ~29.65 FPS avg (Gate C) |
| **Demon Slayer: The Hinokami Chronicles 2** | `0100AD80208A8000` | `ClipDistance Emulation=ON`, `TBUF_GW=ON`, `Classic RP=ON`, `ZeroFG x2` | ~27.6 native → 60.2 presented FPS (Gate D3) |
| **Hogwarts Legacy** | `0100F7E00C70E000` | `Classic RP=OFF` (Dynamic Rendering) | Boot & short gameplay verified (~35.69 FPS native) |

See [GAME_COMPATIBILITY.md](GAME_COMPATIBILITY.md) for full details, test conditions, and remaining **148 untested titles**.

---

## Known Limitations & Bug Reporting

- See [KNOWN_ISSUES.md](KNOWN_ISSUES.md) for current limitations (non-G925 Mali GPUs unverified, ClipDistance emulation scope limits, Demon Slayer 2 configuration bounds, BOTW native FPS).
- See [UPSTREAM_DIVERGENCES.md](UPSTREAM_DIVERGENCES.md) for intentionally hidden/replaced upstream UI controls (*Hidden does not mean obsolete*).
- **Reporting Bugs**: Use the [GitHub Issue Templates](.github/ISSUE_TEMPLATE/) (or [BUG_REPORT_TEMPLATE.md](BUG_REPORT_TEMPLATE.md)).
  - **Privacy & Legal**: Strip personal information from logs before uploading. **Never** attach copyrighted game files, ROMs, `.nsp`/`.xci`/`.nup` packs, `prod.keys`, or firmware.

---

## Building from Source

See [docs/mali-port/BUILD_GUIDE.md](docs/mali-port/BUILD_GUIDE.md) and [android/README.md](android/README.md) for full prerequisites (JDK 17, Android SDK/NDK `28.2.13676358`, CMake `3.22.1`, native packer stage).

```powershell
# Reproducible native-pack build (Community Preview 1)
cd android/app
.\gradlew.bat -PnxApp=peanuts -PnxGenericHost=true -PnxPackEngine=native -PnxPackStage=<stage-dir> `
  -PnxVersion=0.22.0-community-preview.1 -PnxVersionCode=2200001 -PnxLabel=MaliPeanutGPT assembleDebug
```

---

## Development Chronicle

Read the full story — from a neonatal doctor trying to run FC27 on a Xiaomi 15T Pro through FirstKickoff, FlowState, Hyrule, Fidelity, Eclipse, Infinity Castle, Guardian, and Community Preview 1 — in [TECHNICAL_DEVELOPMENT_CHRONICLE.md](TECHNICAL_DEVELOPMENT_CHRONICLE.md).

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

## Credits & Licenses

The project as a whole is licensed GPL-3.0-or-later.

- **Upstream Projects**:
  - [Peanuts Native — igawa6](https://github.com/igawa6/peanuts-native) (`GPL-3.0-or-later`)
  - [Banana Native — moceure](https://git.eden-emu.dev/moceure/BananaNative) (`GPL-3.0-or-later`)
  - [nxnative — seedds](https://github.com/seedds/nxnative) (`MIT`)
- **Integrated Components**:
  - [ZeroFG — hy300leosquizz-ctrl](https://github.com/hy300leosquizz-ctrl/ZeroFG) (`Apache-2.0 OR GPL-2.0-or-later`)
  - `bc_decoder` (Skyline Team / SwiftShader derivative, `MPL-2.0`)
  - See [android/NOTICE.md](android/NOTICE.md) and [dm/third_party/README.md](dm/third_party/README.md) for complete third-party license notices.
- **Third-Party Experimental Mali Drivers**:
  - [FristOneRR PanVK Driver](https://github.com/FristOneRR/FristOneRR-Panvk-Driver)
  - [PanVK G925 Android Release](https://github.com/adesyaefull/panvk-kbase-android-g925-release)
- **AI-Assisted Development & Testing**:
  - ChatGPT and Google Antigravity for architecture analysis, debugging, and implementation assistance.
  - Maintained by **Elphari97**.
