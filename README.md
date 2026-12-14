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

**MaliPeanutGPT `0.22.0-community-preview.2`** is an **experimental Community Preview**, **not** a Stable 1.0 release.

- Includes the full **198-game** Peanuts Native `v0.2.1-1` catalog (`dm/games/`), Generic Host (`libnxhost.so`), on-device native shader/pack builder, and the locked **G5B** Mali Vulkan & frame-pacing defaults (`HOST_CACHED=0`, `VIDX_MEMO=1`, `RP_BAR_NARROW=1`, `CHUNK_PASS=600`, `ENC_SPIN=20`, `SW_HASH_OPT=1`, Phase F).
- **Important**: Having 198 game profiles in the catalog does **not** mean all 198 games are playable. Only a small set of reference titles have verified test evidence on Mali-G925; the remaining catalog titles are **Untested**.
- See [GAME_COMPATIBILITY.md](GAME_COMPATIBILITY.md) for the evidence-based compatibility matrix, [docs/ENVIRONMENT_VARIABLES.md](docs/ENVIRONMENT_VARIABLES.md) for the audited ENV reference, and [KNOWN_ISSUES.md](KNOWN_ISSUES.md) for current limitations.

---

## Project Introduction & Relationship to Upstream

**MaliPeanutGPT** is a fork of [Peanuts Native](https://github.com/igawa6/peanuts-native) (with `v0.2.1-1` runtime fixes and `198` game profiles synced onto the `v0.1.11-1` Mali base), which is itself built on [Banana Native](https://git.eden-emu.dev/moceure/BananaNative) and [nxnative](https://github.com/seedds/nxnative).

Upstream Banana Native / Peanuts Native primarily targets Qualcomm Adreno / Turnip GPUs where extensions such as `VK_EXT_map_memory_placed`, opaque FD aliasing, and native `ClipDistance` are available. ARM Mali's stock Android Vulkan driver lacks several of these extensions, which previously caused black screens, GPU MMU faults, texture corruption, or shader crashes.

MaliPeanutGPT addresses these Mali stock-driver limitations through capability-gated Vulkan workarounds, shadow-buffer synchronization, software/GPU BCn decoding, optional ASTC transcoding, bounded `ClipDistance` emulation, and Mali-tuned Frame Generation / Super Resolution — while preserving upstream Adreno/Turnip code paths.

---

## Supported and Tested Hardware

### Physically Validated Primary Device
- **Device**: Xiaomi 15T Pro
- **SoC**: MediaTek Dimensity 9400+
- **GPU**: ARM Immortalis-G925 MC12
- **Driver**: ARM stock Android Vulkan system driver (`Vulkan 1.3.278`, `v1.r49p1-03bet0.4505ac1771886c7c25f13653ad4cdff7`)
- **Root / Custom Driver**: Not required

### Other Mali GPUs & Custom Drivers (Unverified)
- Results on Xiaomi 15T Pro (Mali-G925 `r49p1`) do **not** guarantee identical behavior on other Mali GPU generations (`Mali-G57`, `G68`, `G78`, `G610`, `G710`, `G715`, `G720`). Those architectures are theoretically compatible via capability-gated fallbacks, but are **physically unverified** in this Community Preview.
- **ARM Stock System Driver** is the **recommended default**.
- Third-party experimental PanVK drivers are **optional** and **unverified** for general gameplay:
  - [FristOneRR PanVK Driver](https://github.com/FristOneRR/FristOneRR-Panvk-Driver) *(check repository for supported Mali architectures)*
  - [PanVK G925 Android Release](https://github.com/adesyaefull/panvk-kbase-android-g925-release) *(targets Mali-G925 kbase)*
  - These are independent third-party projects; MaliPeanutGPT does not bundle their binaries or guarantee their functionality.

---

## Feature Transparency

> **Hidden does not mean obsolete.** See [UPSTREAM_DIVERGENCES.md](UPSTREAM_DIVERGENCES.md) for full details and restoration guidance.

| Feature | Current Status | Notes |
|---|---|---|
| **Mali Stock-Driver Optimizations** | **Available in UI** (`Mali backend profile`) | `Auto`, `Compatibility`, `Balanced`, `Performance`; copy-mode shadow sync (`DM_VK_MALI_STAGING`) and `HOST_CACHED` staging. |
| **BCn Decoding** | **Available in UI** (`BCn Decoder`) | `CPU` (`bc_decoder`), `GPU` (compute), and `Auto`. |
| **BCn Alias** | **Available in UI** (ON/OFF toggle) | Ordered same-command-buffer BCn alias synchronization (`DM_VK_MALI_BC_ALIAS`). |
| **ASTC Output** | **Available in UI** (ON/OFF toggle) | GPU-transcoded ASTC 4×4 LDR output (`DM_VK_MALI_TEX_OUTPUT`). |
| **ZeroFG Frame Generation** | **Available in UI** (sole FG engine) | Fixed x2 and FluidMotion (`40→60`, `45→60`, `50→60`). |
| **True Super Resolution** | **Available in UI** (`FSR 1`, `SGSR 1`) | Spatial presentation SR with `1.0x` native bypass and `Render → ZeroFG → SR → Present` fusion. |
| **ClipDistance Emulation** | **Available in UI** (Experimental ON/OFF) | Capability-gated SPIR-V `BuiltIn ClipDistance[0]` lowering (`DM_VK_MALI_CLIP_EMU`), default `OFF`. |
| **Mali Compatibility Controls** | **Available in UI** (`G-buffer Recovery`, `TBUF_GW`) | `DM_VK_MALI_PASS_DUP_NULL` and `DM_VK_TBUF_GW` with deterministic Guardian precedence. |
| **Recommended Game Profiles** | **Available in UI** (Consent popup) | Data-driven Title-ID profiles (`Use Recommended Settings` / `Keep My Current Settings`). |
| **Experimental Mali Drivers (PanVK)** | **Available in UI** (Optional links) | Adreno/Turnip download repos hidden on Mali GPUs; stock System driver remains default. |
| **LSFG (Lossless Scaling FG)** | **Hidden from UI / Dormant backend** | Removed from UI; legacy prefs migrate to `OFF`. `vka_lsfg.c` retained dormant in source for upstream parity. |
| **Original Upstream Upscaler UI** | **Hidden from UI / Dormant backend** | Replaced by unified `Graphics` settings (`Frame Generation` + `Super Resolution`); `GameUpscaler`/`DlssTune` retained in source. |
| **Snapdragon / Adreno / Turnip Driver UI** | **Hidden on Mali GPUs** | Filtered in `DriverActivity` when `DriverMatch.MALI`; Adreno/Turnip paths preserved in source. |
| **Xbox Button Label Swap** | **Removed from UI / Dormant switches** | Replaced by `Button mapping` (`PadMapUi`); switches retained in `Advanced switches`. |
| **Future Roadmap (Not Implemented)** | **Planned only** | `AHardwareBuffer` zero-copy research, BOTW `Operation Hyrule III`, older Mali `M10D`, and anti-aliasing are **not** implemented in this build. |

---

## Installation & Clean Migration Guidance

> [!WARNING]
> **Back up your data before uninstalling any previous version!**
> Migrating from earlier development builds to Community Preview requires a **clean installation** and **rebuilding shaders from scratch** for every game. **Do not reuse old shader or pipeline caches.**

1. **Back up game saves**: Open your current app → **Game Settings › Saves › Back up saves** for each game (saves export to shared storage such as `/sdcard/Switch2/save-backups/<title ID>/`).
2. **Back up per-game settings & user data**: Note or screenshot any custom `Extra environment` lines and verify your game dumps/packs/keys/firmware are safely stored outside private app data.
3. **Verify backup & restoration readiness**: Confirm the exported save `.zip` / folder is visible and readable in your file manager before uninstalling.
4. **Remove the previous development build**: Uninstall the old APK.
5. **Install the official Community Preview build**: Install `MaliPeanutGPT-CommunityPreview-1.apk` and verify its SHA-256 checksum.
6. **Restore supported user data**: Grant **All files access**, configure **Keys**, **Firmware**, and **Game folder**, and restore saves via **Game Settings › Saves › Restore saves**.
7. **Rebuild shaders for every game from scratch**: Tap **Prepare** for each game. First launch may take longer due to fresh shader compilation.

---

## Game Compatibility & Environment Variables

- **Evidence-Based Matrix**: See [GAME_COMPATIBILITY.md](GAME_COMPATIBILITY.md) (validated reference titles on Xiaomi 15T Pro; remaining catalog titles are **Untested**).
- **Environment Variable Reference**: See [docs/ENVIRONMENT_VARIABLES.md](docs/ENVIRONMENT_VARIABLES.md) for audited `DM_*` switches, defaults, UI mappings, and Guardian precedence.
- **Known Issues & Bug Reports**: See [KNOWN_ISSUES.md](KNOWN_ISSUES.md) and [.github/ISSUE_TEMPLATE/](.github/ISSUE_TEMPLATE/). Strip personal info from logs before uploading; never attach keys, firmware, or copyrighted game files.

---

## Building from Source & Technical Documentation

- **Build Guide**: See [docs/mali-port/BUILD_GUIDE.md](docs/mali-port/BUILD_GUIDE.md) and [android/README.md](android/README.md).
- **Corresponding Source (`0.22.0-community-preview.2`)**: Tag `community-preview-2` (superseding `community-preview-1` / `08647d5c`).
- **Technical & Research Suite**:
  - [docs/DEVELOPMENT_CHRONICLE.md](docs/DEVELOPMENT_CHRONICLE.md) — Complete PASS & FAIL engineering chronicle (also [TECHNICAL_DEVELOPMENT_CHRONICLE.md](TECHNICAL_DEVELOPMENT_CHRONICLE.md))
  - [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) — Mali stock-driver Vulkan, memory, texture, and FG/SR architecture
  - [docs/TEST_METHODOLOGY.md](docs/TEST_METHODOLOGY.md) & [docs/TEST_RESULTS.md](docs/TEST_RESULTS.md) — Controlled gates, oracles, and PASS/FAIL results
  - [docs/FEATURE_STATUS.md](docs/FEATURE_STATUS.md) — Feature transparency & dormant backend matrix
  - [docs/RESEARCH_INDEX.md](docs/RESEARCH_INDEX.md) — Index of all 202 research reports in `docs/mali-port/`
  - [CHANGELOG.md](CHANGELOG.md) · [ROADMAP.md](ROADMAP.md) · [CREDITS.md](CREDITS.md)

---

## Public Disclaimer

MaliPeanutGPT is a community-driven fork of Peanuts Native, developed by someone without a professional IT or software engineering background, with extensive AI-assisted development.

It is intended to provide another option for playing Nintendo Switch games on Mali-powered Android devices.

It is not intended to replace every other emulator or native execution solution. Users should choose whichever solution works best for each game and device.

Compatibility and performance may vary significantly depending on the GPU, driver, game and configuration.

MaliPeanutGPT is an independent community fork and is **not** affiliated with, endorsed by, or sponsored by ARM Limited, OpenAI, Nintendo Co., Ltd., or any game publisher. Trademarks such as `ARM`, `Mali`, `Immortalis`, `GPT`, `Nintendo`, and `Nintendo Switch` are used strictly for descriptive compatibility identification.

---

## Credits & Licenses

The project as a whole is licensed GPL-3.0-or-later. *(While the root [LICENSE](LICENSE) carries the `MIT` license inherited from `nxnative`, the compiled Android APK links GPL-3.0-or-later components such as `vka_memu.c`, `libdmsh_xlate.so`, and `libunoodle.so`, and is therefore distributed as a whole under `GPL-3.0-or-later` per [android/NOTICE.md](android/NOTICE.md).)*

### Original Projects and Upstream Contributors
- **[Peanuts Native](https://github.com/igawa6/peanuts-native)** — **igawa6** (`GPL-3.0-or-later`), direct upstream fork base (`v0.1.11-1`).
- **[Banana Native](https://git.eden-emu.dev/moceure/BananaNative)** — **moceure** (`GPL-3.0-or-later`), Android Switch compatibility layer.
- **[nxnative](https://github.com/seedds/nxnative)** — **seedds** (`MIT`), core native execution & Vulkan replay foundation.
- **Upstream Contributors & Adapted Components** (carried via Peanuts Native / Banana Native; see [android/NOTICE.md](android/NOTICE.md) and [dm/third_party/README.md](dm/third_party/README.md)):
  - **[nx2android](https://github.com/shirai91/nx2android)** — Tung Pham (`MIT`, shader translator / gather bias findings).
  - **[vee](https://github.com/j0lol/vee)** — Jo Null (`MIT`, Mii color tables & face layout).
  - **[bcdec](https://github.com/iOrange/bcdec)** — Sergii Kudlai (`MIT`, Mii BC4/BC5/BC7 decoder).
  - **[Eden Duo](https://github.com/igawa6/eden-duo)** — companion runtime.
  - All other original upstream contributors listed in [peanuts/contributors.tsv](peanuts/contributors.tsv) (`intermission88`, `davdxpx`, `tapionallanaire`, `g0giberry`, `rossmessing`, `zeedif`, `Alliance-Sky`, `Sed-El`), plus **Ryujinx**, **Eden**, **Anka Native**, **Mistel**, **ooz**, **Zstandard**, **libvpx**, **FidelityFX FSR 1 / 3.1**, **Snapdragon GSR 1 / 2**, **libadrenotools**, **AmiiboAPI**, and **ACNH 60 FPS + SpeedFix**.

### Imported / Adapted Code in MaliPeanutGPT
- **[ZeroFG](https://github.com/hy300leosquizz-ctrl/ZeroFG)** — **hy300leosquizz-ctrl** (`Apache-2.0 OR GPL-2.0-or-later`, integrated as `vka_zerofg.cpp` Frame Generation engine).
- **`bc_decoder`** — Skyline Team / SwiftShader derivative (`MPL-2.0`, `dm/peanuts/third_party/bc_decoder`, software BC1–BC7 decoding).

### Research and External References
*(External projects studied for technical reference only; no endorsement or direct code integration implied unless explicitly listed above)*:
- **[nx2android-mtk](https://github.com/ak48835small/nx2android-mtk)** (`MIT`) — referenced during Phase 04 research for Mali `nullDescriptor=false`, copy-mode fallback, and float filter findings.
- **BOTWRecompAndroid**, **TOTKDroid**, and **xendroid-mali** — referenced during Operation Hyrule (`M11R`) research for Mali G-buffer duplicate attachment deduplication (`pass_dup_null`).
- **[leegao/bcn_layer](https://github.com/leegao/bcn_layer)** and **[ARM-software/astc-encoder](https://github.com/ARM-software/astc-encoder)** — referenced during M9C ASTC transcoding feasibility research.
- **Mesa / PanVK** — referenced during Operation Legacy (`M10A`) and Infinity Castle (`IC-G14`/`IC-G18V`) errata and shader-lowering analysis.

### Optional Third-Party Drivers (Independent Projects)
- **[FristOneRR PanVK Driver](https://github.com/FristOneRR/FristOneRR-Panvk-Driver)** — independent third-party experimental PanVK driver.
- **[PanVK G925 Android Release](https://github.com/adesyaefull/panvk-kbase-android-g925-release)** — independent third-party experimental PanVK driver for Mali-G925.

### AI-Assisted Development
- **ChatGPT** — technical planning, architectural discussion, research, analysis, development assistance, and validation strategy.
- **OpenAI Codex** — implementation, shader research, debugging, regression analysis, and technical validation.
- **Google Antigravity / Gemini** — AI-assisted implementation, optimization, debugging, testing, and integration.

### Community Contributors
Thank you to all community members and testers who contribute Mali GPU compatibility reports, device-specific testing, game logs, performance measurements, graphical issue reports, and feedback.

### Project Ownership
**Maintained by Elphari97** (Project Owner and Maintainer).
