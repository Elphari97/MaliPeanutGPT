# Operation Guardian — Regression Report

- **Date**: `2026-12-07`
- **APK**: `MaliPeanutGPT-0.22.0-guardian-nativepack-debug.apk` (`C31928B6DA3BD3511167CCEEEE52A4702FEFB3F14C2C88D1F05E83014E6D8B93`)

## 1. Automated Host & Build Checks (`PASS`)
- Gradle unified build (`assembleDebug --offline`): **`BUILD SUCCESSFUL in 1m 28s`** (`0` errors).
- `verify_apk.py --pack-engine native`: **`PASS` (`153/153` profiles, `Generic host: True`)**.
- `apksigner verify --print-certs`: matches baseline `af3f1f346201c66db8c5fe7b22115a6707e8f3926a7f1a870ee8b0b0b8aceb4e`.
- Python launcher tests (`test_android_games.py`, `test_android_adbcontrol.py`, `test_android_recommend.py`): **`16` tests (`12` passed, `4` skipped, `0` failures)**.
- In-place `adb install -r`: **`Success`**, `launcher.xml` diff = `0`, all 5 packs/saves preserved.

## 2. On-Device UI & Game Regression Gates (`PENDING MANUAL VERIFICATION ON 0.22.0-guardian`)
*(IC-G19 Gates A–D passed on `0.21.1-icg19-clipemu` prior to UI/launcher changes; the following checks on `0.22.0-guardian` await Project Owner manual verification)*:
- **UI Checks**: Mali Compatibility toggles (`TBUF_GW`, `Mali G-buffer Recovery`, `ClipDistance Emulation`), simplified Texture toggles (`BCn Alias`, `ASTC Compression`), Recommended Profile popup (`Use Recommended Settings` / `Keep My Current Settings` / `Review Settings` / `Remember`), Driver UI (hidden Adreno/Turnip, PanVK links), ZeroFG `OFF -> ON -> OFF`, and before/after UI screenshots.
- **Game Gates on `0.22.0-guardian`**:
  - FC27 (`0100C49025D3E000`) full Kick Off match (native 60 FPS reference).
  - Zelda BOTW (`01007EF00011E000`) G-buffer recovery + grass + `+` menu.
  - Stray (`010075101EF84000`) Eclipse lighting regression.
  - Demon Slayer 2 (`0100AD80208A8000`) D3 config (`CLIP_EMU=1`, `TBUF_GW=1`, `ZeroFG x2`).
  - Hogwarts Legacy (`0100F7E00C70E000`) Dynamic Rendering smoke test.
