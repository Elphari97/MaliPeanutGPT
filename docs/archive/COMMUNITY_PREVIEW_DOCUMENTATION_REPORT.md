# MaliPeanutGPT — Community Preview Documentation Report

- **Date**: `2026-12-08`
- **Branch**: `operation-hyrule-ii`
- **Scope**: Public-facing documentation, Credits consolidation, evidence-based Compatibility matrix, Environment Variable Reference, Feature Transparency, and Clean Installation guidance (documentation-only).

---

## 1. Files Changed

- [README.md](README.md) — Consolidated Credits (upstream, imported/adapted, external research, optional third-party drivers, AI-assisted development, community contributors, project ownership), Feature Transparency table, Public Disclaimer, and Clean Installation guidance.
- [GAME_COMPATIBILITY.md](GAME_COMPATIBILITY.md) — Rewritten evidence-based compatibility matrix with 9 columns, consistent classifications, Primary Test Environment (`Xiaomi 15T Pro`, `Dimensity 9400+`, `Mali-G925 MC12`, `Vulkan 1.3.278` `v1.r49p1-03bet0`), and strict exclusion of unverified claims.
- [docs/ENVIRONMENT_VARIABLES.md](docs/ENVIRONMENT_VARIABLES.md) — Complete audited `DM_*` reference from `docs/env_switches.tsv`, `Prefs.java`, `GameActivity.java`, and `dm/gfx/vk_android/`, including Guardian precedence and copyable ENV blocks.
- [COMMUNITY_PREVIEW_DOCUMENTATION_REPORT.md](COMMUNITY_PREVIEW_DOCUMENTATION_REPORT.md) — This report.

---

## 2. Credits Added or Corrected

- Organized into clear categories: **Original Projects and Upstream Contributors**, **Imported / Adapted Code**, **Research and External References**, **Optional Third-Party Drivers**, **AI-Assisted Development** (`ChatGPT`, `OpenAI Codex`, `Google Antigravity / Gemini`), **Community Contributors**, and **Project Ownership** (`Elphari97`).
- Explicitly distinguished direct upstream projects (`Peanuts Native`, `Banana Native`, `nxnative`), imported/adapted code (`ZeroFG`, `bc_decoder`, plus upstream-carried components), external research references (`nx2android-mtk`, `BOTWRecompAndroid`, `TOTKDroid`, `xendroid-mali`, `leegao/bcn_layer`, `ARM-software/astc-encoder`, `Mesa / PanVK`), and independent optional drivers (`FristOneRR-Panvk-Driver`, `panvk-kbase-android-g925-release`).

---

## 3. Sources Used to Verify Attribution

- [android/NOTICE.md](android/NOTICE.md)
- [dm/third_party/README.md](dm/third_party/README.md)
- [peanuts/contributors.tsv](peanuts/contributors.tsv)
- [android/app/src/main/java/dev/peanuts/ui/AboutData.java](android/app/src/main/java/dev/peanuts/ui/AboutData.java)
- [docs/mali-port/CROSS_PROJECT_RESEARCH.md](docs/mali-port/CROSS_PROJECT_RESEARCH.md), [M11R_RESEARCH_REPORT.md](docs/mali-port/M11R_RESEARCH_REPORT.md), [M9C_RESEARCH.md](docs/mali-port/M9C_RESEARCH.md), [DECISIONS.md](docs/mali-port/DECISIONS.md)

---

## 4. Compatibility Status Changes

- **EA SPORTS FC 27 (`0100C49025D3E000`)**: `Playable` (Gate A: `57.74 FPS` avg / `59.92 FPS` med native, `5.07 W` at `0.75x`, `617.4s`, `0` crashes).
- **The Legend of Zelda: Breath of the Wild (`01007EF00011E000`)**: `Playable with workarounds` (Gate B: `24.51 FPS` avg native, `369.2s`, `DM_VK_MALI_PASS_DUP_NULL=1`, `DM_VK_CLASSIC_RP=1`, `DM_VK_TBUF_GW=0`).
- **Stray (`010075101EF84000`)**: `Playable with workarounds` (Gate C: `29.65 FPS` avg native, `324.3s`, `DM_VK_TBUF_GW=0`, `DM_VK_CLASSIC_RP=1`, `ASTC=1`).
- **Demon Slayer: The Hinokami Chronicles 2 (`0100AD80208A8000`)**: `Experimental` (Gate D3: `~27.6` native → `~60.2` presented FPS with `ZeroFG x2`, `DM_VK_MALI_CLIP_EMU=1`, `DM_VK_TBUF_GW=1` for flicker elimination in D3, `DM_VK_CLASSIC_RP=1`; `TBUF_GW=0` flickered in D1/D2).
- **Hogwarts Legacy (`0100F7E00C70E000`)**: `Boot only` *(short gameplay verified: `35.69 FPS` native / `62.6 FPS` ZeroFG x2 over `40.3s` with `DM_VK_CLASSIC_RP=0`, historical `Classic RP=ON` `SIGSEGV` documented)*.
- **DRAGON BALL: Sparking! ZERO**, **Pokémon Legends: Arceus**, **Pokémon Brilliant Diamond / Shining Pearl**, **Pokémon Sword / Shield**, and **143 other titles**: Explicitly classified **`Untested`** due to absence of validated MaliPeanutGPT test logs.

---

## 5. Verified ENV Names and Mappings

Audited directly from [docs/env_switches.tsv](docs/env_switches.tsv), [Prefs.java](android/app/src/main/java/dev/nxnative/android/Prefs.java), and [GameActivity.java](android/app/src/main/java/dev/nxnative/android/GameActivity.java):
- `DM_VK_MALI_PASS_DUP_NULL=1/0` (**Mali Compatibility › G-buffer Recovery**)
- `DM_VK_TBUF_GW=1/0` (**Mali Compatibility › Texel Buffer GPU Writeback**, default `0` on Mali)
- `DM_VK_MALI_CLIP_EMU=1/0` (**Mali Compatibility › ClipDistance Emulation**, default `0`)
- `DM_VK_CLASSIC_RP=1/0` (**Advanced › Classic render passes**, default `1` on Mali)
- `DM_VK_MALI_BC_DECODE=0/1/2` (**Mali Texture › BCn Decoder**)
- `DM_VK_MALI_BC_ALIAS=0/1` (**Mali Texture › BCn Alias**)
- `DM_VK_MALI_TEX_OUTPUT=0/1` (**Mali Texture › ASTC Compression**, `1`=ASTC 4×4, `0`=disabled)
- `DM_VK_MALI_POLICY`, `DM_FG_ENGINE`, `DM_FG_MODE`, `DM_ZEROFG_MODE`, `DM_FG_HUD`, `DM_VK_FSR`, `DM_VK_PRESENT_SGSR`, `DM_VK_MALI_STAGING`, `DM_VK_MALI_HOST_CACHED`, `DM_VK_MALI_READBACK_OPT`, `DM_VK_MALI_UPLOAD_OPT`, `DM_VK_MALI_ARCH_OPT`, `DM_VK_WB_MALI_SYNC`, `DM_MEM_FILEBACK`, `DM_DIRTY_CHUNK`.

---

## 6. Evidence Supporting Major Compatibility Claims

- [IC_G19_FINAL_VALIDATION_REPORT.md](docs/mali-port/IC_G19_FINAL_VALIDATION_REPORT.md) (Gates A–D)
- [GUARDIAN_HOGWARTS_REVERSE_VALIDATION_REPORT.md](docs/mali-port/GUARDIAN_HOGWARTS_REVERSE_VALIDATION_REPORT.md) & [GUARDIAN_RECOMMENDATION_PRECEDENCE_AUDIT.md](docs/mali-port/GUARDIAN_RECOMMENDATION_PRECEDENCE_AUDIT.md)
- [STATE.md](docs/mali-port/STATE.md) (exact Xiaomi 15T Pro driver string `v1.r49p1-03bet0.4505ac1771886c7c25f13653ad4cdff7`)

---

## 7. Unverified Information Excluded from Publication

- Excluded unverified compatibility claims for `DRAGON BALL: Sparking! ZERO`, `Pokémon Legends: Arceus`, `Pokémon Brilliant Diamond / Shining Pearl`, `Pokémon Sword / Shield`, and `Mario Kart 8 Deluxe` (no validated MaliPeanutGPT logs exist; classified `Untested`).
- Excluded `Peanuts Native Mali by Pixel King Group` from code/research attribution because no documented relationship exists in the repository.
- Excluded unverified `Demon Slayer 2` combinations (`FG=OFF + TBUF_GW=1` and `ASTC=1 + ZeroFG x2 + TBUF_GW=1`).
- Excluded planned future features (`AHardwareBuffer` zero-copy, `Operation Hyrule III`, `M10D`, anti-aliasing) from completed-feature lists.

---

## 8. Remaining Documentation Gaps

- On-device compatibility logs for non-G925 Mali GPUs (`G57`–`G720`) and third-party PanVK drivers await community feedback.
- 148 of 153 catalog titles remain untested on Mali.

---

## 9. Preservation Confirmation

- **No** renderer, shader, Vulkan backend, driver, ENV default, runtime precedence, game profile (`153/153` preserved), package ID, or signing changes were made.
- **No** APK installation, data migration, or destructive device steps were performed.
