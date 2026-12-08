# M7B Upstream Game Profile Audit (Peanuts Native 0.1.9)

**Date**: 2026-12-01  
**Branch**: `m7a-upstream-019-fullstack`  
**APK**: `MaliPeanutGPT-M7B-019-87Games-NativePack-debug.apk` (`8B1F5A8C9BFCE8C994EC58CF7EE455F70C0E6D03CCA9C8A7185226E312101426`)

---

## 1. Profile Counts

| Source | Count | FC27 (`0100C49025D3E000`) Included? | Notes |
|---|---|---|---|
| Upstream `v0.1.9-1` (`peanuts/release-titles.txt`) | **87** | Yes | Authoritative upstream 0.1.9 list |
| Local `android/app/gradle.properties` (`nxGames`) | **87** | Yes | Verified 87/87 match via `test_android_games.py` |
| Previous M7A APK (`-PnxGames=0100C49025D3E000`) | **1** | Yes | Caused other 86 games to show `Unsupported` |
| New M7B APK (`-PnxApp=peanuts`, `nxGenericHost=true`) | **87** | Yes | 87 `.profile.bin` files in `assets/profiles/` + `tools.zip` + `BuildConfig.NX_PROFILES` |

---

## 2. Support Classification

- **Profile recognized (87/87)**: Launcher `Profile.java` and `GenericProfile` recognize all 87 upstream 0.1.9 Title IDs.
- **Game preparation supported**: All 87 profiles are packaged in `assets/pack/tools.zip` (`dm/games/<id>/`) with `libnxhost.so` generic runtime loader.
- **Runtime boot & gameplay compatible on Mali stock**: Verified on **EA SPORTS FC 27 (`0100C49025D3E000`)**; other 86 titles are **NOT** claimed playable on Mali without per-title device testing.
