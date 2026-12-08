# MaliPeanutGPT — Community Preview 1 Final Release Readiness Report

- **Date**: `2026-12-08`
- **Release Title**: **MaliPeanutGPT — Community Preview 1**
- **Version**: `0.22.0-community-preview.1` (`versionCode=2200001`)
- **Target Git Tag**: `community-preview-1`

---

## 1. Guardian Closure & Source Checkpoints

- **Operation Infinity Castle**: Formally closed (`cdc9963ffab1af14be43ca015d2c02c41b7c9af4`, `ic-g19-validated`).
- **Operation Guardian**:
  - Precedence bug (`Extra environment` vs UI toggles) resolved in `Prefs.java` (`clearEnvKey()`) and `GameActivity.java` (`DM_VK_CLASSIC_RP=0`).
  - Project Owner confirmed on-device UI & 5-game regression on `0.22.0-guardian`.
  - Pre-branding Guardian freeze commit: `0001be5476e55d1bc0f8ba9816bc3159fcc0c5d5` (`operation-hyrule-ii`).
- **Final Release Source Commit**: `ac0804e0f4a7f043a29f66f945d6f7cd0ac26dcc` (branding, approved logo assets, public docs, chronicle, and issue templates).
- **Upstream Base**: `Peanuts Native v0.1.11-1` (`663e598b3c9381410eae6ba66be1afe7dbf587ce`).

---

## 2. APK Identity, Checksum & Signing

- **APK Filename**: `MaliPeanutGPT-CommunityPreview-1.apk`
- **Location**: `.mali-dev/artifacts/MaliPeanutGPT-CommunityPreview-1.apk`
- **Package ID**: `dev.nxnative.peanutmali.m9b4.test`
- **App Name**: `MaliPeanutGPT`
- **Size**: `116,472,663` bytes (~111.1 MiB)
- **SHA-256**: `5BA48F78CE133763A26A94B142816F5ED8EEDC6E7F86D8AE4A8051B836196A3D`
- **Signing Status**: Signed with **Android Debug Keystore** (`C=US, O=Android, CN=Android Debug`, SHA-256 `af3f1f346201c66db8c5fe7b22115a6707e8f3926a7f1a870ee8b0b0b8aceb4e`), matching all prior MaliPeanutGPT preview/Guardian builds. Explicitly documented as a Community Preview pre-release.

---

## 3. Verification & Acceptance Checklist

| Check | Status | Details |
|---|---|---|
| `verify_apk.py --pack-engine native` | **PASS** | `Generic host: True \| Profiles: 153/153 \| Seeds: 153` |
| `aapt2 dump badging` | **PASS** | `MaliPeanutGPT`, `0.22.0-community-preview.1` (`2200001`), adaptive icon `ic_launcher.xml` |
| `apksigner verify --print-certs` | **PASS** | Matches baseline certificate `af3f1f34...` |
| Python & JVM Unit Tests | **PASS** | `23/23` passed (`test_android_games.py`, `test_android_recommend.py`, `test_peanuts_cracked.py`) |
| Guardian UI Decisions Preserved | **PASS** | Exact descriptions (`BOTW needs this ON.`, `OFF for FC27, BOTW and Stray. ON for Demon Slayer 2.`, `Feel free to experiment. Restart to apply changes.`), `ZeroFG`-only FG UI, hidden Upscaler, `BCn Alias`/`ASTC` ON/OFF, `RecommendedProfiles` consent |
| License & Attribution Audit | **PASS** | Upstream Peanuts Native, Banana Native, nxnative, ZeroFG, `bc_decoder`, PanVK links, `android/NOTICE.md` preserved |
| Security & Privacy Audit | **PASS** | Zero API keys, tokens, keystores, `.keys`, ROMs, or private credentials in Git history or tracked files |
| Clean Installation Guide | **PASS** | Backup-first & shader-rebuild-from-scratch instructions in `README.md` & `COMMUNITY_PREVIEW_RELEASE_NOTES.md` |
| On-Device Smoke Test (`CommunityPreview-1.apk`) | **PENDING** | No ADB device attached during build; native backend unchanged since Guardian (`0001be54`), only branding/docs/manifest added in `ac0804e0` |

---

## 4. Release Assets

1. `MaliPeanutGPT-CommunityPreview-1.apk`
2. `MaliPeanutGPT-CommunityPreview-1.apk.sha256`
3. `MaliPeanutGPT-CommunityPreview-1.build-manifest.md`
4. `COMMUNITY_PREVIEW_RELEASE_NOTES.md`
5. `android/NOTICE.md` & `dm/third_party/README.md` (in-repo license notices)

---

## 5. Rollback Instructions

If any issue arises, users can back up saves, uninstall Community Preview 1, and reinstall `.mali-dev/artifacts/MaliPeanutGPT-0.22.0-guardian-nativepack-debug.apk` (`C31928B6DA3BD3511167CCEEEE52A4702FEFB3F14C2C88D1F05E83014E6D8B93`) or `MaliPeanutGPT-0.21.1-icg19-clipemu-nativepack-debug.apk`, or checkout `0001be54` / `ic-g19-validated` (`cdc9963f`).

---

## 6. Final Readiness Verdict

**READY WITH DOCUMENTED LIMITATIONS**

- All code, branding, 153/153 profiles, documentation, security/license audits, and APK build verifications are complete.
- Remaining non-blocking item before public announcement: Project Owner to run a quick on-device smoke test of `MaliPeanutGPT-CommunityPreview-1.apk` (verifying app icon, launcher branding, and FC27 launch) and confirm before publishing the GitHub draft release.
