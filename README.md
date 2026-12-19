<p align="center">
  <img src="docs/images/malipeanutgpt-logo.png" alt="MaliPeanutGPT Logo" width="200" />
</p>

<h1 align="center">MaliPeanutGPT</h1>

<p align="center">
  <strong>I HAVE NO MEMORY MAPPING, AND I MUST RENDER</strong><br />
  Experimental ARM Mali fork of Peanuts Native / Banana Native — stock Android Vulkan driver, no root required.
</p>

---

## Latest Release: Community Preview 3

**`0.22.0-community-preview.3`** (`community-preview-3`, built from `upstream-021-integration` @ `9e2840f39`) is an **experimental pre-release**, not a Stable 1.0 release.

- **Download:** [community-preview-3 Release](https://github.com/Elphari97/MaliPeanutGPT/releases/tag/community-preview-3)
- **APK:** `MaliPeanutGPT-CommunityPreview-3.apk` (`137,146,201` bytes)
- **SHA-256:** `96114F1FBD0372495D6F6981ACFDE48642FB3866CA2EEAA24BF5F6F12FC81397`
- **Corresponding source tag:** `community-preview-3-src-9e2840f3` (`9e2840f391d0bc3db26d04b95bfab159b35a8fb6`)
- **Catalog:** `198/198` verified upstream profiles in CP3 (`main` retains the earlier CP1 catalog snapshot in [COMPATIBILITY.md](COMPATIBILITY.md)). Having a profile in the catalog does **not** mean a game is tested or playable on Mali.

**Highlights in CP3 (Mali-G925 `r49p1`):**
- **Hogwarts Legacy (`0100F7E00C70E000`):** Fixed `64×64` dark shadow / light-grid box (`DM_VK_MALI_TBUF_ATOMIC_SSBO=1`, default on Mali, off on Adreno/Turnip) and intermittent cloth/flag/Fig tearing (`DM_VK_DISPATCH_ORDER=1` in Recommended Profile v2).
- **DRAGON BALL: Sparking! ZERO (`010035F022078000`):** Added validated Recommended Profile v1 (`Classic RP=ON`, `TBUF_GW=ON`, `BCn GPU`, `BCn Alias=ON`, `ClipDistance Emulation=OFF`).
- **UI & cleanup:** Compacted Recommended Profile dialog copy for mobile screens; gated diagnostic hooks stay off by default. Upstream `v0.2.2.1-1` sync is deferred to a post-CP3 branch.

---

## Overview & Supported Hardware

**MaliPeanutGPT** forks [Peanuts Native](https://github.com/igawa6/peanuts-native) (built on [Banana Native](https://git.eden-emu.dev/moceure/BananaNative) and [nxnative](https://github.com/seedds/nxnative)) to run Nintendo Switch titles on ARM Mali stock Android Vulkan drivers that lack `VK_EXT_map_memory_placed`, opaque FD aliasing, or native `ClipDistance`. Adreno/Turnip paths remain preserved via capability gating.

- **Validated primary device:** Xiaomi 15T Pro · Dimensity 9400+ · ARM Immortalis-G925 MC12 · Stock Vulkan `1.3.278` (`v1.r49p1-03bet0`) · no root.
- **Other Mali GPUs (`G57`, `G68`, `G78`, `G610`, `G710`, `G715`, `G720`) & custom PanVK drivers:** **Unverified** — results on Mali-G925 `r49p1` do not guarantee identical behavior on other GPUs or drivers.
- **Recommended driver:** ARM **Stock System Driver** by default. Independent third-party PanVK drivers ([FristOneRR PanVK](https://github.com/FristOneRR/FristOneRR-Panvk-Driver), [PanVK G925 Android](https://github.com/adesyaefull/panvk-kbase-android-g925-release)) are optional, unbundled, and unverified.

---

## Compatibility & Profiles

- **CP3 validated Mali-G925 `r49p1` Recommended Profiles (6):** EA SPORTS FC 27 (`0100C49025D3E000`), Breath of the Wild (`01007EF00011E000`), Stray (`010075101EF84000`), Demon Slayer 2 (`0100AD80208A8000`), Hogwarts Legacy (`0100F7E00C70E000`), DRAGON BALL: Sparking! ZERO (`010035F022078000`).
- **Key features:** Copy-mode shadow sync (`DM_VK_MALI_STAGING`), `BCn Decoder` (`CPU`/`GPU`/`Auto`/`GPU Advanced`), `BCn Alias`, optional `ASTC 4×4`, `ZeroFG` (fixed x2 & FluidMotion), `FSR 1`/`SGSR 1` SR, experimental `ClipDistance` lowering, and Mali-only `DM_VK_MALI_TBUF_ATOMIC_SSBO`. See [docs/UPSTREAM_DIVERGENCES.md](docs/UPSTREAM_DIVERGENCES.md) for dormant/hidden upstream UI details.
- **References:** [docs/GAME_COMPATIBILITY.md](docs/GAME_COMPATIBILITY.md) · [COMPATIBILITY.md](COMPATIBILITY.md) · [docs/ENVIRONMENT_VARIABLES.md](docs/ENVIRONMENT_VARIABLES.md) · [docs/KNOWN_ISSUES.md](docs/KNOWN_ISSUES.md)

---

## Installation & Clean Migration

> [!WARNING]
> Back up saves before uninstalling older dev builds. Migrating to a Community Preview requires a clean install and **rebuilding shaders from scratch** for every game.

1. Back up saves (**Game Settings › Saves › Back up saves**) and note any custom `Extra environment` lines.
2. Verify your dumps, keys, firmware, and save backups live outside private app storage.
3. Uninstall the previous dev APK, install the CP3 APK, and verify its SHA-256 checksum above.
4. Grant **All files access**, reconfigure keys/firmware/game folder, and restore saves.
5. Run **Prepare** for each game to compile fresh shaders.

---

## Build, Documentation & Links

- **Build & setup:** [docs/mali-port/BUILD_GUIDE.md](docs/mali-port/BUILD_GUIDE.md) · [android/README.md](android/README.md) · [CONTRIBUTING.md](CONTRIBUTING.md)
- **Architecture & testing:** [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) · [docs/FEATURE_STATUS.md](docs/FEATURE_STATUS.md) · [docs/TEST_METHODOLOGY.md](docs/TEST_METHODOLOGY.md) · [docs/TEST_RESULTS.md](docs/TEST_RESULTS.md)
- **History & planning:** [CHANGELOG.md](CHANGELOG.md) · [docs/ROADMAP.md](docs/ROADMAP.md) · [docs/DEVELOPMENT_CHRONICLE.md](docs/DEVELOPMENT_CHRONICLE.md) · [docs/RESEARCH_INDEX.md](docs/RESEARCH_INDEX.md) · [docs/archive/](docs/archive/)
- **Bug reports:** [.github/ISSUE_TEMPLATE/](.github/ISSUE_TEMPLATE/) — strip personal info from logs; never upload keys, firmware, or copyrighted game files.

---

## Disclaimer, Credits & License

MaliPeanutGPT is an independent, community-driven, AI-assisted fork (ChatGPT, OpenAI Codex, Google Antigravity / Gemini), **not** affiliated with ARM, OpenAI, Nintendo, or any publisher. Compatibility and performance vary by GPU, driver, game, and configuration.

- **License:** Distributed as a whole under **`GPL-3.0-or-later`** (per [android/NOTICE.md](android/NOTICE.md); root [LICENSE](LICENSE) retains upstream `nxnative`'s `MIT` notice).
- **Upstream:** [Peanuts Native](https://github.com/igawa6/peanuts-native) (`igawa6`, `GPL-3.0-or-later`), [Banana Native](https://git.eden-emu.dev/moceure/BananaNative) (`moceure`, `GPL-3.0-or-later`), [nxnative](https://github.com/seedds/nxnative) (`seedds`, `MIT`), and contributors in [peanuts/contributors.tsv](peanuts/contributors.tsv) and [CREDITS.md](CREDITS.md).
- **Integrated components:** [ZeroFG](https://github.com/hy300leosquizz-ctrl/ZeroFG) (`Apache-2.0 OR GPL-2.0-or-later`), `bc_decoder` (`MPL-2.0`, Skyline Team / SwiftShader derivative).
- **Maintainer:** **Elphari97** — thanks to all community testers contributing Mali logs and reports.
