# Operation Compliance — Final Report

- **Date**: `2026-12-08`
- **Repository**: `https://github.com/Elphari97/MaliPeanutGPT` (`operation-hyrule-ii`)

## 1. GPL-3.0-or-later Corresponding Source Publication (VERIFIED)
- **Distributed APK**: `MaliPeanutGPT-CommunityPreview-1.apk` (`118,240,273` bytes, SHA-256 `885D2E2CD48697E5D669EAF19F099653965E0017B0FAC5871B5781E44ACCD946`).
- **Exact Source Commit**: `08647d5c` (verified clean tree `NX_DIRTY=""`, `153/153` profiles, native-pack stage `b7dd533fc98c15bc`).
- **Immutable Source Tag**: `community-preview-1-src-08647d5c` (pushed to GitHub without modifying `community-preview-1`).
- **Source Archive**: `MaliPeanutGPT-CommunityPreview-1-source-08647d5c.tar.gz` (`7076` entries, SHA-256 `C45F1198791E68742CBA645026B8A88ADB476FF617F11F1D49D52B32FDA5A5B0`), attached to GitHub Release `community-preview-1` with updated release notes.

## 2. License, Notices & Cleanup
- Published `438ebb01`: updated `android/NOTICE.md` (`ZeroFG`, `bc_decoder`, `astc`, `ankerl`, `nlohmann`, `stb`, MIT vs GPL-3.0-or-later clarification), `README.md` trademark non-affiliation, and `wiki/` release links.
- Removed **128** inherited upstream commercial game screenshots from `docs/images/` (retaining `malipeanutgpt-logo.png` and `gallery.tsv` for `test_docs.py`). Note: removing files from the current tree does not erase them from historical Git commits; history was preserved untouched per policy.
- Archived `MALI_PLAN.md` and `PROJECT_CONTEXT.md` to `docs/archive/` with historical banners.

## 3. Unresolved Legal Review Items
- `dm/peanuts/import/` (`libnximport.so` key derivation / NCA decryption) and `dm/tools/nso.py` / `patch_nso.py` remain documented as requiring qualified legal review under applicable anti-circumvention laws.
