# Credits & Attribution — MaliPeanutGPT

## Project Ownership
- **Elphari97** — Project Owner and Maintainer.

## Original Projects and Upstream Contributors
- **[Peanuts Native](https://github.com/igawa6/peanuts-native)** — **igawa6** (`GPL-3.0-or-later`), direct upstream fork base (`v0.1.11-1`).
- **[Banana Native](https://git.eden-emu.dev/moceure/BananaNative)** — **moceure** (`GPL-3.0-or-later`), Android Switch compatibility layer.
- **[nxnative](https://github.com/seedds/nxnative)** — **seedds** (`MIT`), core native execution & Vulkan replay foundation.
- **Upstream Contributors & Adapted Components** (see [android/NOTICE.md](android/NOTICE.md) and [dm/third_party/README.md](dm/third_party/README.md)):
  - **[nx2android](https://github.com/shirai91/nx2android)** (`MIT`), **[vee](https://github.com/j0lol/vee)** (`MIT`), **[bcdec](https://github.com/iOrange/bcdec)** (`MIT`), **[Eden Duo](https://github.com/igawa6/eden-duo)**, and upstream contributors in [peanuts/contributors.tsv](peanuts/contributors.tsv) (`intermission88`, `davdxpx`, `tapionallanaire`, `g0giberry`, `rossmessing`, `zeedif`, `Alliance-Sky`, `Sed-El`).
  - **Ryujinx**, **Eden**, **Hokkaido**, **Anka Native**, **Mistel**, **ooz**, **Zstandard**, **libvpx**, **FidelityFX FSR 1 / 3.1**, **Snapdragon GSR 1 / 2**, **libadrenotools**, **AmiiboAPI**, **ACNH 60 FPS + SpeedFix**.

## Imported / Adapted Code in MaliPeanutGPT
- **[ZeroFG](https://github.com/hy300leosquizz-ctrl/ZeroFG)** — **hy300leosquizz-ctrl** (`Apache-2.0 OR GPL-2.0-or-later`, integrated as `vka_zerofg.cpp`).
- **`bc_decoder`** — Skyline Team / SwiftShader derivative (`MPL-2.0`, `dm/peanuts/third_party/bc_decoder`).
- **ASTC Software Decoder** — Eden Emulator Project (`GPL-3.0-or-later`) & UNC FasTC (`Apache-2.0`, `dm/peanuts/third_party/astc/`).

## Research and External References
*(Studied for technical reference only; no endorsement or direct code integration implied unless listed above)*:
- **[nx2android-mtk](https://github.com/ak48835small/nx2android-mtk)** (`MIT`) — Mali `nullDescriptor=false` and copy-mode findings.
- **BOTWRecompAndroid**, **TOTKDroid**, and **xendroid-mali** — Mali G-buffer duplicate attachment deduplication (`pass_dup_null`) research.
- **[leegao/bcn_layer](https://github.com/leegao/bcn_layer)** and **[ARM-software/astc-encoder](https://github.com/ARM-software/astc-encoder)** — ASTC transcoding feasibility.
- **Mesa / PanVK** — driver errata and `ClipDistance` FS-lowering reference analysis.

## Optional Third-Party Drivers (Independent Projects)
- **[FristOneRR PanVK Driver](https://github.com/FristOneRR/FristOneRR-Panvk-Driver)**
- **[PanVK G925 Android Release](https://github.com/adesyaefull/panvk-kbase-android-g925-release)**

## AI-Assisted Development
- **ChatGPT** — technical planning, architectural discussion, research, analysis, development assistance, and validation strategy.
- **OpenAI Codex** — implementation, shader research, debugging, regression analysis, and technical validation.
- **Google Antigravity / Gemini** — AI-assisted implementation, optimization, debugging, testing, and integration.

## Community Contributors
Thank you to all community members and testers who contribute Mali GPU compatibility reports, device-specific testing, game logs, performance measurements, graphical issue reports, and feedback.
