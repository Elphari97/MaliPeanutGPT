# Operation Compliance — Phase II: License and Distribution Remediation Report

- **Date**: `2026-12-08`
- **Repository**: `D:\malipeanutgpt` (`Elphari97/MaliPeanutGPT`, branch `operation-hyrule-ii`)
- **Mode**: Local documentation & licensing remediation (no public push, no tag overwrite, no release deletion, no runtime/renderer/profile/DRM code changes).

---

## 1. P0 — Exact APK-to-Source Correspondence (GPL-3.0-or-later)

- **Distributed APK**: `.mali-dev/artifacts/MaliPeanutGPT-CommunityPreview-1.apk`
  - **Size**: `118,240,273` bytes
  - **SHA-256**: `885D2E2CD48697E5D669EAF19F099653965E0017B0FAC5871B5781E44ACCD946`
  - **Exact Build Commit**: `08647d5c` (`ui(branding): refine rounded MaliPeanutGPT logo and build identity`, built cleanly with `NX_DIRTY=""`, native-pack stage `libdmsh_xlate.so` tree `b7dd533fc98c15bc`, `153/153` profiles).
- **Tag Mismatch Explained**:
  - Public tag `community-preview-1` (`a84bb74e0ab178f580a23e25a4b60cf835d1b203`) points to `ac0804e0f4a7f043a29f66f945d6f7cd0ac26dcc`.
  - `08647d5c` added 7 file changes over `ac0804e0`: `COMMUNITY_PREVIEW_FINAL_REPORT.md`, `android/app/build.gradle`, `MainActivity.java`, `Prefs.java`, `Ui.java`, `PUi.java`, and `ic_malipeanutgpt_inapp.png`.
- **Prepared Corresponding Source Archive (Local)**:
  - **File**: `.mali-dev/artifacts/MaliPeanutGPT-CommunityPreview-1-source-08647d5c.tar.gz` (generated via `git archive 08647d5c`)
  - **SHA-256**: `C45F1198791E68742CBA645026B8A88ADB476FF617F11F1D49D52B32FDA5A5B0`
- **Proposed Immutable Public Remediation (Awaiting Approval)**:
  - Push `operation-hyrule-ii` (including `08647d5c` and later docs commits).
  - Create a new immutable tag `community-preview-1-src-08647d5c` pointing to `08647d5c` (without overwriting `community-preview-1`), and attach `MaliPeanutGPT-CommunityPreview-1-source-08647d5c.tar.gz` + `.sha256` to the `community-preview-1` GitHub Release.

---

## 2. P1 — Updated License Inventory & Third-Party Notices

Updated [android/NOTICE.md](android/NOTICE.md) and [README.md](README.md) to clarify the relationship between root `MIT` [LICENSE](LICENSE) and the combined `GPL-3.0-or-later` Android APK, and added full attribution/license details for:

| Component | Path | Upstream / Author | License | Redistribution Status |
|---|---|---|---|---|
| **ZeroFG** | `dm/peanuts/third_party/zerofg/` | `hy300leosquizz-ctrl/ZeroFG` | `Apache-2.0 OR GPL-2.0-or-later` | `LICENSE` + `LICENSE-GPL-2.0` in-tree; GPL-3.0-compatible |
| **`bc_decoder`** | `dm/peanuts/third_party/bc_decoder/` | Skyline Team / SwiftShader Authors | `MPL-2.0` | Compatible with GPL-3.0-or-later under MPL-2.0 §3.3 |
| **ASTC Software Decoder** | `dm/peanuts/third_party/astc/` | Eden Emulator Project / UNC FasTC | `GPL-3.0-or-later` + `Apache-2.0` | GPL-3.0-compatible |
| **`ankerl::unordered_dense`** | `dm/peanuts/third_party/ankerl/` | Martin Leitner-Ankerl (`v4.8.1`) | `MIT` | Header notice intact |
| **`nlohmann/json`** | `dm/peanuts/third_party/nlohmann/` | Niels Lohmann (`v3.12.0`) | `MIT` | Header notice intact |
| **`stb`** (`stb_image*`) | `dm/peanuts/third_party/stb/` | Sean Barrett (`v2.28`) | Public Domain / `MIT` | Header notice intact |
| **FSR 1 / 3.1 & SGSR 1 / 2** | `dm/third_party/fidelityfx-*`, `dm/gfx/vk_android/{sgsr,gsr2}/` | AMD (`MIT`), Qualcomm (`BSD-3-Clause`) | `MIT` / `BSD-3-Clause` | Already documented in `android/NOTICE.md` |

---

## 3. P2 — Screenshot, Branding, Trademark & Wiki Audit

- **Upstream Screenshots (`docs/images/`, ~129 files)**:
  - Provenance: Inherited from upstream Banana Native / Peanuts Native (`docs/images/gallery.tsv` drives `docs/nxnative.md` via `dm/tools/docs_gallery.py`).
  - Purpose: Upstream game showcase gallery.
  - Licensing Status: Commercial Nintendo Switch game screenshots without explicit publisher permission; **not** used by MaliPeanutGPT's `README.md` or Android APK.
  - **Proposed Action (Awaiting Approval)**: Remove or exclude unnecessary upstream commercial game screenshots from `docs/images/` (keeping `docs/images/malipeanutgpt-logo.png`) in a dedicated cleanup commit if Project Owner wishes to minimize third-party copyright exposure.
- **Logo (`docs/images/malipeanutgpt-logo.png`)**:
  - Original black/green/cream/yellow Peanut Native-inspired artwork approved by Project Owner; does not copy OpenAI or ARM logos.
- **Trademarks**:
  - Added explicit non-affiliation disclaimer in [README.md](README.md) clarifying that `ARM`, `Mali`, `Immortalis`, `GPT`, `Nintendo`, and `Nintendo Switch` are used strictly descriptively and imply no endorsement by ARM Limited, OpenAI, Nintendo Co., Ltd., or game publishers.
- **Wiki Links Fixed**:
  - Updated `https://git.eden-emu.dev/moceure/BananaNative/releases` → `https://github.com/Elphari97/MaliPeanutGPT/releases` in [wiki/FAQ.md](wiki/FAQ.md), [wiki/Installation.md](wiki/Installation.md), and [wiki/Updates.md](wiki/Updates.md).

---

## 4. P3 — DRM & Anti-Circumvention Legal Review Record

- **Components Identified**:
  - `dm/peanuts/import/nx_nca.c` & `nx_ncz.c` (`libnximport.so`): Parses user-supplied `prod.keys` / `title.keys`, derives key-area/title keys from `master_key_*`, and decrypts NCA CTR/BKTR sections / NSZ/XCZ containers.
  - `dm/tools/nso.py` & `dm/tools/patch_nso.py` & `android/ondevice/`: Decompresses (LZ4/ZBIC via `libzbicdec.so`) and statically rewrites user-supplied ARM64 NSO executables.
- **Upstream Provenance & Architectural Separation**:
  - Inherited from upstream `nxnative` / `Peanuts Native`; architecturally separate from MaliPeanutGPT's Vulkan graphics compatibility layer (`dm/gfx/vk_android/*`).
- **Unresolved Legal Status**:
  - User-supplied keys and the absence of bundled copyrighted game files do **not** automatically establish compliance with anti-circumvention statutes (e.g., DMCA §1201, EU InfoSoc Art. 6). Qualified legal counsel review is required.

---

## 5. Final Git Diff Summary & Approval Checkpoint

Local changes prepared (no public push, no tag/release modification):
- `android/NOTICE.md` (P1 third-party notices & MIT/GPL clarification)
- `README.md` (P1/P2 license clarification & trademark non-affiliation disclaimer)
- `wiki/FAQ.md`, `wiki/Installation.md`, `wiki/Updates.md` (P2 release links updated)
- `OPERATION_COMPLIANCE_REMEDIATION_REPORT.md` (this report)
- `.mali-dev/artifacts/MaliPeanutGPT-CommunityPreview-1-source-08647d5c.tar.gz` + `.sha256` (local GPL corresponding source archive)

**Stopping at approval checkpoint**: Ready for Project Owner approval before pushing commits, creating immutable tag `community-preview-1-src-08647d5c`, attaching the source archive to the GitHub release, or removing `docs/images/` upstream screenshots.
