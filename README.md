# MaliPeanutGPT

🇻🇳 An experimental fork of Peanuts Native focused on improving compatibility, stability and performance on ARM Mali GPUs using stock Vulkan drivers.

**Currently, EA SPORTS FC 27 is the only supported and tested game in this fork.**

## About

[Peanuts Native](https://github.com/igawa6/peanuts-native) is a fork of [Banana Native](https://git.eden-emu.dev/moceure/BananaNative) built on [nxnative](https://github.com/seedds/nxnative), enabling native ARM64 execution of supported Nintendo Switch games on Android, with graphics translation to Vulkan and on-device / ahead-of-time shader translation.

MaliPeanutGPT is an experimental fork of Peanuts Native focused on improving compatibility, stability and performance on ARM Mali GPUs using stock Android Vulkan drivers, without requiring root or custom GPU drivers.

The main purpose of this fork is to address Mali-specific graphics and memory synchronization issues and reduce unnecessary CPU/GPU overhead.

## About the development

This is a personal experimental project from Vietnam.

I am not a professional programmer and have no formal programming background. Development of this fork is 100% vibe coding, with assistance from ChatGPT and Google Antigravity.

The project started as a personal attempt to make EA SPORTS FC 27 playable on my Mali-powered phone and gradually evolved into an effort to improve its performance and stability.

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

Other Mali GPUs and devices have not been fully tested. Compatibility is not guaranteed.

## Supported game

| Game | Version | Status |
|---|---|---|
| EA SPORTS FC 27 | v589824 / 1.8e.50bc | Playable, native 60 FPS unlock verified |
| Other games | — | Unsupported |

Supported FC 27 information:

- Title ID: `0100C49025D3E000`
- Build ID prefix: `E7DD1E26CA35D3BD`
- Native FPS target: `60`
- Frame Generation: Disabled

The FPS unlock is game-version dependent.

Native gameplay can reach 60 FPS on the tested device, although actual performance depends on the scene, settings, temperature and device conditions.

## Changes in this fork

- Mali-specific Vulkan compatibility fixes.
- Fixes for GPU memory synchronization issues.
- Persistent GPU memory authority tracking.
- Reduced redundant GPU readback.
- Reduced unnecessary memory uploads.
- Mali-specific render-pass optimization.
- Improved gameplay stability.
- Native 60 FPS unlock for the supported FC 27 version.

These changes are primarily developed and tested for FC 27.

They are not guaranteed to work with other games.

### Shader & NUP

MaliPeanutGPT supports both locally built and compatible prebuilt shaders and NUP files.

Users can prepare their own files using the original Peanuts Native workflow.

Please ensure that the game version, shader ABI and NUP format are compatible with the launcher.

No game files, NUP packages or game-derived shaders are included in this repository or release.

## Recommended settings

- Native FPS target: `60`.
- Frame Generation: `OFF`.
- Stock Vulkan driver.
- Handheld mode and `0.75x` resolution scaling can be used to reduce graphical workload.
- Use the `30` FPS fallback if the device cannot maintain acceptable performance.

Actual performance and temperature may vary.

## Known issues

- Occasional lighting and exposure flickering.
- Some cutscenes may display incorrect lighting.
- Missing visual elements in some Manager Mode news scenes.
- Possible startup or loading issues on other devices.
- Occasional gameplay stuttering.
- Increased temperature and power consumption at 60 FPS.
- Other Mali GPUs and FC 27 game versions remain unverified.

This is an experimental release and is not completely bug-free.

## Download

Download the latest release from:

https://github.com/Elphari97/peanuts-native-mali/releases

## Installation

1. Install `MaliPeanutGPT-v0.3-Preview.apk` on Android 13 or newer (no root or custom GPU drivers required).
2. Prepare legally obtained EA SPORTS FC 27 (`0100C49025D3E000`, `v589824` / `1.8e.50bc`) game files (`.nsp`/`.xci`/`.nsz`/`.xcz` with your own `prod.keys`, a `.nup` file, or a console dump).
3. Open the app, grant storage access, and add your game folder in **Settings › Library** (or **+ Add game**).
4. Open the EA SPORTS FC 27 entry and select the `v589824` (`1.8e.50bc`) version.
5. Import compatible prebuilt shaders/pack (**Import pack…**) and/or compatible prebuilt `.nup` files, **or** tap **Build** (or **Prepare** / **Prepare shaders**) to rewrite the game and build shaders on your device.
6. Wait until the status shows **Ready**, then tap **Play** to launch the game.
7. If needed, open the in-game panel or **Game settings** and switch the **Frame rate cap** to **30 fps** (30 FPS fallback) or reduce resolution scaling.

## Building from source

See [`docs/mali-port/BUILD_GUIDE.md`](docs/mali-port/BUILD_GUIDE.md) and [`android/README.md`](android/README.md) for reproducible build instructions.

To build the full standalone APK with the on-device packer (`Build Shader`) and importer (`libnximport.so`), build the native packer stage with `peanuts/scripts/ondevice-stage.sh <work-dir>` and run Gradle with:

```sh
./gradlew -PnxGames=0100C49025D3E000 -PnxApp=peanuts -PnxGenericHost=false -PnxPackEngine=native -PnxPackStage=<work-dir>/stage -PnxVersion=0.3-preview assembleDebug
```

## Current development

Current development is focused on:

- FC 27 stability.
- Native 60 FPS gameplay.
- Reducing micro-stutter.
- Reducing CPU and GPU overhead.
- Improving power efficiency.
- Reducing operating temperature.

Other games are not currently a development priority.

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

No copyrighted game files, console keys or proprietary firmware are included in this release.
