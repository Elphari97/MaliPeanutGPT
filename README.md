# MaliPeanutGPT

🇻🇳 An experimental fork of Peanuts Native focused on improving compatibility, stability and performance on ARM Mali GPUs using stock Vulkan drivers.

**Community Preview (`0.22.0-guardian`) includes the complete 153-game upstream catalog. Five titles have been validated on Mali-G925; the remaining 148 titles are untested.**

See [GAME_COMPATIBILITY.md](GAME_COMPATIBILITY.md), [UPSTREAM_DIVERGENCES.md](UPSTREAM_DIVERGENCES.md), [KNOWN_ISSUES.md](KNOWN_ISSUES.md), [COMMUNITY_PREVIEW_RELEASE_NOTES.md](COMMUNITY_PREVIEW_RELEASE_NOTES.md), and [BUG_REPORT_TEMPLATE.md](BUG_REPORT_TEMPLATE.md).

## About

[Peanuts Native](https://github.com/igawa6/peanuts-native) is a fork of [Banana Native](https://git.eden-emu.dev/moceure/BananaNative) built on [nxnative](https://github.com/seedds/nxnative), enabling native ARM64 execution of supported Nintendo Switch games on Android, with graphics translation to Vulkan and on-device / ahead-of-time shader translation.

MaliPeanutGPT is an experimental fork of Peanuts Native focused on improving compatibility, stability and performance on ARM Mali GPUs using stock Android Vulkan drivers, without requiring root or custom GPU drivers.

The main purpose of this fork is to address Mali-specific graphics and memory synchronization issues and reduce unnecessary CPU/GPU overhead while preserving upstream game-specific settings and compatibility.

## About the development

This is a personal experimental project from Vietnam.

I am not a professional programmer and have no formal programming background. Development of this fork is 100% vibe coding, with assistance from ChatGPT and Google Antigravity.

The project started as a personal attempt to make EA SPORTS FC 27 playable on my Mali-powered phone and gradually expanded to restore the full Peanuts Native game catalog for testing on Mali GPUs.

All major changes are based on testing, profiling, debugging and actual gameplay on my own device.

This project would not have been possible without the work of the original Peanuts Native, Banana Native and nxnative developers.

## Tested device

| Component | Specification |
|---|---|
| Device | Xiaomi 15T Pro |
| SoC | MediaTek Dimensity 9400+ |
| CPU | Cortex-X925, Cortex-X4 and Cortex-A720 |
| GPU | ARM Immortalis-G925 MC12 |
| Vulkan driver | Stock MediaTek/ARM driver |
| Root | Not required |
| Frame Generation | Disabled |

Other Mali GPUs (such as Mali-G720, Mali-G715, Mali-G615 and Mali-G610) and devices are **unverified**. Community compatibility reports from other Mali devices are very welcome!

## Compatibility & Tested Games

Tested on Xiaomi 15T Pro (Dimensity 9400+, Mali-G925, stock Vulkan driver, without Frame Generation). FPS figures below are user-reported gameplay observations rather than formal synthetic benchmarks:

| Game | Title ID | Supported Profile Version(s) | Native FPS (User-Reported) | Status |
|---|---|---|---|---|
| EA SPORTS FC 27 | `0100C49025D3E000` | `v458752` (1.8d.6523), `v524288` (1.8d.f570) | 55–60 | Playable |
| Stray | `010075101EF84000` | `v0` (1.0.0) | 30 | Playable |
| Mario Kart 8 Deluxe | `0100152000022000` | `v1441792` (4.0.0), `v1507328` (4.0.1) | 50–60 | Playable |
| Other games (84 titles) | See [COMPATIBILITY.md](COMPATIBILITY.md) | Upstream profiles | — | Untested |

See **[COMPATIBILITY.md](COMPATIBILITY.md)** for the full 87-game catalog, exact Title IDs, and supported game versions.

## Changes in this fork

- Complete upstream 87-game Switch 1 catalog restored (`dm/games/`, shader split readers, launcher profile list).
- Mali-specific Vulkan compatibility fixes (`DM_VK_MALI_STAGING`, `DM_VK_MALI_ROBUST_ACCESS`).
- Fixes for GPU memory synchronization issues and persistent GPU memory authority tracking.
- Reduced redundant GPU readback (`DM_VK_MALI_READBACK_OPT`) and unnecessary memory uploads (`DM_VK_MALI_UPLOAD_OPT`).
- Mali-specific TBDR render-pass optimization (`DM_VK_MALI_ARCH_OPT`).
- Selectable per-game Mali backend profiles in Game Settings (`Basic Mali`, `FlowState`, `M6G`).
- Game-specific FPS targets and timing preserved (no global 60 FPS force; FC 27 FPS patches remain restricted to FC 27 Title ID / Build IDs).
- Build Shader, NUP build/import, and compatible prebuilt shader support preserved.

### Shader & NUP

MaliPeanutGPT supports both locally built and compatible prebuilt shaders and NUP files.

Users can prepare their own files using the original Peanuts Native workflow.

Please ensure that the game version, shader ABI and NUP format are compatible with the launcher.

No game files, NUP packages or game-derived shaders are included in this repository or release.

## Recommended settings

- Stock Vulkan driver.
- Frame Generation (LSFG): `OFF` (disabled by default).
- Game-specific default FPS target (or `30` FPS fallback if a device cannot maintain acceptable performance).
- Handheld mode and `0.75x` resolution scaling can be used to reduce graphical workload and thermals.

Actual performance and temperature may vary by device, scene and ambient conditions.

## Known issues

- 84 of the 87 catalog titles and all non-G925 Mali GPUs remain untested/unverified.
- EA SPORTS FC 27: occasional lighting/exposure flickering, cutscene lighting inaccuracies, missing visual elements in some Manager Mode news scenes, and increased temperature/power draw at 60 FPS.
- General: occasional shader/gameplay stuttering on uncached scenes; unsupported game updates may fail to start.

This is an experimental preview release and is not completely bug-free.

## Download

Download the latest release from:

https://github.com/Elphari97/peanuts-native-mali/releases

## Installation

1. Install `MaliPeanutGPT-v0.4-Preview.apk` on Android 13 or newer (no root or custom GPU drivers required).
2. Prepare legally obtained game files (`.nsp`/`.xci`/`.nsz`/`.xcz` with your own `prod.keys` and firmware, a `.nup` file, or a console dump) matching a supported game profile version in [COMPATIBILITY.md](COMPATIBILITY.md).
3. Open the app, grant storage access, and add your **Keys**, **Firmware**, and **Game folder** in **Settings › Library** (or **+ Add game**).
4. Open a game entry and select a supported version.
5. Import compatible prebuilt shaders/pack (**Import pack…**) and/or compatible `.nup` files, **or** tap **Build** (or **Prepare** / **Prepare shaders**) to rewrite the game and build shaders on your device.
6. Wait until the status shows **Ready**, then tap **Play** to launch the game.
7. If needed, open the in-game panel or **Game settings** to adjust **Frame rate cap**, **Resolution scale**, or **Mali backend profile**.

## Building from source & Developer documentation

See [`docs/mali-port/BUILD_GUIDE.md`](docs/mali-port/BUILD_GUIDE.md), [`docs/mali-port/README.md`](docs/mali-port/README.md), [`android/README.md`](android/README.md), and [`docs/development.md`](docs/development.md) for reproducible build instructions, profiling tools, and technical reports.

To build the full standalone APK with the on-device packer (`Build Shader`) and importer (`libnximport.so`), prepare the native packer stage (`peanuts/scripts/ondevice-stage.sh <work-dir>`) and run Gradle with:

```sh
./gradlew -PnxApp=peanuts -PnxPackEngine=native -PnxPackStage=<work-dir>/stage -PnxVersion=0.4-preview assembleDebug
```

## Hidden Does Not Mean Obsolete

> **Hidden does not mean obsolete.**

Some upstream Peanuts Native / Banana Native UI controls are intentionally hidden, replaced, or defaulted differently on Mali devices (for example, LSFG in favor of `ZeroFG`, the original upstream Upscaler in favor of unified Graphics Settings, and Snapdragon/Adreno/Turnip driver download lists on Mali GPUs). Their underlying backend implementations remain in the source tree to preserve upstream compatibility, Adreno/Turnip parity, and future maintainability. See [UPSTREAM_DIVERGENCES.md](UPSTREAM_DIVERGENCES.md) for the complete table and restoration guidance.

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

## Credits

Special thanks to the original developers and contributors:

- [Peanuts Native — igawa6](https://github.com/igawa6/peanuts-native)
- [Banana Native — moceure](https://git.eden-emu.dev/moceure/BananaNative)
- [nxnative — seedds](https://github.com/seedds/nxnative) (MIT)
- All original upstream developers and contributors (including [nx2android](https://github.com/shirai91/nx2android), [vee](https://github.com/j0lol/vee), [bcdec](https://github.com/iOrange/bcdec), and [Eden Duo](https://github.com/igawa6/eden-duo)).
- ChatGPT — technical planning, analysis and development assistance.
- Google Antigravity — AI-assisted implementation, debugging and testing.

Maintained by Elphari97.

## License

This project retains the original upstream license (`GPL-3.0-or-later` for the Android APK, host, and shader translator, with individual MIT/BSD/OFL/MPL components retaining their respective licenses).

All third-party components remain subject to their respective licenses; see [`LICENSE`](LICENSE), [`android/NOTICE.md`](android/NOTICE.md), and [`dm/third_party/README.md`](dm/third_party/README.md).

## Disclaimer

> MaliPeanutGPT is an unofficial and independent experimental project. Game names and trademarks are used solely for identification and compatibility reporting. This project is not affiliated with or endorsed by any game developer, publisher or hardware manufacturer. No proprietary game files, console keys, firmware, or game-derived shader and NUP packages are distributed.
