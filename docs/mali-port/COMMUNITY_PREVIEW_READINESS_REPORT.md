# Community Preview Readiness Report

- **Date**: `2026-12-07`
- **Target Release**: `MaliPeanutGPT-0.22.0-guardian` (`C31928B6DA3BD3511167CCEEEE52A4702FEFB3F14C2C88D1F05E83014E6D8B93`)

## Checklist Status

| Item | Status | Notes |
|---|---|---|
| Build & Signing Identity | **READY** | `0.22.0-guardian` (`2200000`), `153/153` profiles, `Generic host: True`, native packer included |
| Mali Compatibility & Texture UI | **READY** | Implemented & installed on Xiaomi 15T Pro |
| Recommended Game Profiles | **READY** | 5 Title-ID-keyed profiles with consent popup |
| Driver UI Cleanup & PanVK Links | **READY** | Adreno/Turnip hidden on Mali; `FristOneRR` & `adesyaefull` links added with verified arch notes |
| Release Docs (`README`, `UPSTREAM_DIVERGENCES`, `GAME_COMPATIBILITY`, `KNOWN_ISSUES`, `BUG_REPORT_TEMPLATE`, `COMMUNITY_PREVIEW_RELEASE_NOTES`) | **READY** | Backup/clean-install warnings, attribution, and Developer Note included |
| On-Device Guardian UI & 5-Game Regression | **PENDING** | Awaiting Project Owner manual verification on `0.22.0-guardian` |
| Public GitHub Release / Repo Rename | **HOLD** | Held pending Project Owner approval |

## Rollback Instructions
If any issue occurs on `0.22.0-guardian`, reinstall `.mali-dev/artifacts/MaliPeanutGPT-0.21.1-icg19-clipemu-nativepack-debug.apk` (`SHA-256: A95CB7520864E576ACFCA2A9E8BD3A3AF0E4F7D6333317613418CC5F3EF9FDA8`) or `git checkout ic-g19-validated`.

## Verdict
**CODE & DOCS READY — AWAITING PROJECT OWNER ON-DEVICE GUARDIAN REGRESSION & RELEASE APPROVAL.**
