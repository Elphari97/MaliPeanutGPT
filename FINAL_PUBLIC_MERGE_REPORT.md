# Final Public Repository Merge Report

- **Date**: `2026-12-08`
- **Repository**: `https://github.com/Elphari97/MaliPeanutGPT`
- **Source Branch**: `operation-hyrule-ii` (`aca94348ea883e21efbfc431567dcab255ad7c3d`)
- **Target Branch**: `main` (prior HEAD: `1bbaa48384922c8f8f017450c2c3e556fa8cd1ea`)

---

## 1. Preserved Checkpoints

- `backup/pre-merge-main-1bbaa483` → `1bbaa48384922c8f8f017450c2c3e556fa8cd1ea` (`origin/main` before merge)
- `backup/pre-merge-hyrule-aca94348` → `aca94348ea883e21efbfc431567dcab255ad7c3d` (`operation-hyrule-ii` before merge)
- `backup/pre-chronicle-438ebb01` → `438ebb01a9ad1ad719cabf8d924c4564d48985c4` (Operation Compliance Phase II)

---

## 2. Conflict & Auto-Merge Resolution Summary

Inspected all differences from merge-base `e97d8bfa` between `origin/main` (`1bbaa483`) and `operation-hyrule-ii` (`aca94348`):

1. **10 Conflicting Files Resolved**:
   - `android/app/src/main/java/dev/nxnative/android/GameActivity.java`: Inspected `origin/main`'s unique diff (an obsolete `v0.3-preview` hardcoded `0100C49025D3E000` `DM_FPS_TARGET=60` block, superseded by `v0.1.11-1` `Profile` + `RecommendedProfiles` + Guardian). Selected the verified `operation-hyrule-ii` version.
   - `scripts/mali_build.ps1`: Selected `operation-hyrule-ii` (Community Preview build script).
   - `MALI_PLAN.md`, `PROJECT_CONTEXT.md`: Removed from root (archived in `docs/archive/`).
   - `.github/ISSUE_TEMPLATE/config.yml`, `COMPATIBILITY.md`, `README.md`, `docs/mali-port/{BASELINE,BUILD_GUIDE,STATE}.md`: Selected `operation-hyrule-ii` Community Preview + Chronicle versions.
2. **Silent Auto-Merge Caught & Reverted**:
   - `dm/gfx/vk_android/vka_mem.c`: Auto-merge from `origin/main` would have changed `VKA_ENV("DM_VK_MALI_UPLOAD_OPT", 0)` and `VKA_ENV("DM_VK_MALI_ARCH_OPT", 0)` back to `1`. Reverted to `aca94348` so runtime code matches Community Preview 1 (`08647d5c`) byte-for-byte.
   - `scripts/mali_fault_watch.ps1`: Kept `origin/main`'s portable `$env:LOCALAPPDATA` / `.mali-dev\logs\m6dv` paths (no personal machine paths).
3. **Personal Path Sanitization**:
   - Replaced remaining `C:\Users\lydan` / `D:\malipeanutgpt` strings in 16 `docs/mali-port/*.md` files with `<USER_HOME>` / `<REPO_ROOT>` without rewriting Git history.

---

## 3. Verification Results

- **Runtime & Profile Parity (`git diff aca94348 -- android/ dm/ peanuts/`)**: **0** files changed (`153/153` game profiles and all runtime/renderer/shader/backend files identical to `08647d5c` / `aca94348`).
- **Unit Tests**: `23/23` PASS (`test_android_games.py`, `test_android_recommend.py`, `test_peanuts_cracked.py`).
- **Markdown Links**: `0` broken links across checked root and `docs/` files.
- **Sensitive Data Scan (`scan_sensitive.py`)**: `0` tokens, `0` user paths, `0` repo local paths, `0` ADB serials, `0` personal emails.
- **Release Integrity**: `MaliPeanutGPT-CommunityPreview-1.apk` (`885D2E2C...`), `community-preview-1`, and `community-preview-1-src-08647d5c` untouched.

---

## 4. Rollback Instructions

If `main` ever needs to be reverted to its pre-merge state:
```sh
git checkout main
git reset --hard backup/pre-merge-main-1bbaa483
# (and push only with Project Owner authorization)
```
