# Operation Guardian — Implementation Report

- **Date**: `2026-12-07`
- **Branch**: `operation-hyrule-ii`
- **Pre-Guardian Tag**: `ic-g19-validated` (`cdc9963f`)
- **APK**: `.mali-dev/artifacts/MaliPeanutGPT-0.22.0-guardian-nativepack-debug.apk`
  - **Package**: `dev.nxnative.peanutmali.m9b4.test` (`versionCode=2200000`, `versionName=0.22.0-guardian`)
  - **SHA-256**: `C31928B6DA3BD3511167CCEEEE52A4702FEFB3F14C2C88D1F05E83014E6D8B93`
  - **Signer**: `af3f1f346201c66db8c5fe7b22115a6707e8f3926a7f1a870ee8b0b0b8aceb4e` (matches baseline)
  - **Profiles**: `153/153`, `Generic host: True` (`verify_apk.py PASS`)

---

## Summary of Implemented Changes

1. **GU-B — Mali Compatibility Controls & ENV Hygiene**:
   - Registered `DM_VK_MALI_PASS_DUP_NULL` in `docs/env_switches.tsv` (resolving false `[RED] is not a switch` warning).
   - Added per-game `Prefs.tbufGw()`, `Prefs.maliPassDupNull()`, and `Prefs.maliClipEmu()` with automatic migration from existing `Extra environment` lines (`DM_VK_TBUF_GW`, `DM_VK_MALI_PASS_DUP_NULL`, `DM_VK_MALI_CLIP_EMU`).
   - Added **Texel Buffer GPU Writeback**, **Mali G-buffer Recovery**, and **ClipDistance Emulation** ON/OFF toggles + compatibility note in `GameSettings.java` and `GameAreas.java` (`ADVANCED / Mali Compatibility`).
   - Added key/value whitespace trimming in `GameActivity.envLines()` and last-wins deduplication in `GameActivity.dedupEnv()`, plus `DM_VK_MALI_UI_REQ` logging of requested states.
2. **GU-C — Simplified Mali Texture Settings**:
   - Retained `Mali backend profile` and `BCn Decoder` (`CPU` / `GPU` / `Auto`).
   - Converted `BCn Alias` (`DM_VK_MALI_BC_ALIAS`) and `ASTC Compression` (`DM_VK_MALI_TEX_OUTPUT`, 4x4) to simple ON/OFF toggles in `GameSettings.java` and `GameAreas.java` (`ADVANCED / Mali Texture`).
3. **GU-D — Data-Driven Recommended Game Profiles**:
   - Created `RecommendedProfiles.java` keyed by Title ID (`0100C49025D3E000` FC27, `01007EF00011E000` BOTW, `010075101EF84000` Stray, `0100AD80208A8000` Demon Slayer 2, `0100F7E00C70E000` Hogwarts Legacy) with consent popup (`Use Recommended Settings`, `Keep My Current Settings`, `Review Settings`, `Remember my choice for this game`).
4. **GU-E — Mali Driver UI Cleanup**:
   - Filtered Snapdragon/Adreno/Turnip download sources on Mali GPUs in `DriverActivity.java` (retaining backend `DriverFetch.REPOS` for Adreno/upstream parity).
   - Added third-party experimental Mali PanVK sources (`FristOneRR/FristOneRR-Panvk-Driver` and `adesyaefull/panvk-kbase-android-g925-release`) with verified GPU architecture notes in `DriverFetch.java`, `DriverActivity.java`, and `MaliDriver.java`.
5. **GU-G & GU-I — Documentation**:
   - Created `UPSTREAM_DIVERGENCES.md`, `GAME_COMPATIBILITY.md`, `KNOWN_ISSUES.md`, `BUG_REPORT_TEMPLATE.md`, `COMMUNITY_PREVIEW_RELEASE_NOTES.md`, and updated `README.md`.
