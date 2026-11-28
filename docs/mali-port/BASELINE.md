# Phase 01 — Baseline & Preservation Report

Verified on `2026-11-26` in workspace `D:\malipeanutgpt`.

## 1. Workspace & Git Verification

- **Independent Workspace Confirmed**: `D:\malipeanutgpt` is a separate git working tree from upstream `peanuts-native` and from the older external path referenced in [PROJECT_CONTEXT.md](../../PROJECT_CONTEXT.md) (`<REPO>\build_test`).
- **`.git` Directory & History Preserved**: `.git` is intact with `649` commits in `HEAD` history and local identity `Lydang <<redacted>>`.
- **Remotes**:
  - `origin`: `https://github.com/Elphari97/peanuts-native-mali` (fetch & push).
  - No `upstream` remote for `https://github.com/igawa6/peanuts-native` is configured locally.
- **Branches & Refs**:
  - `origin/main`: `719d4f7b6ffdf7c5ecb6b7b4dc1d488411ea5b10` (`Peanuts Native 0.1.7: the version, and the games coming in it are now part of it`).
  - `main` / `GPT-branch`: `52f0934a23ac534cf0ccd43d731f730995f219e0` (`docs: update PROJECT_CONTEXT.md with staging sync on partial texture uploads`).
  - `exp-gpt`: `aad5e7122cdaa1b30905a59158772e449d852f39` (`chore: configure independent malipeanutgpt identity (exp-gpt baseline)`).
  - `mali-port-dev` (created in Phase 01 from `exp-gpt`): active development branch preserving `exp-gpt` untouched as the baseline ref.
- **Submodules**: None (`.gitmodules` does not exist; `git ls-files --stage` contains zero `160000` gitlink entries; `git submodule status` only failed because MSYS `sh.exe` hit sandbox `NtCreateDirectoryObject` restriction).

## 2. File & Ignored State Before Phase 01 Checkpoint

- **Staged**: None prior to Phase 01 staging.
- **Modified (before Phase 01)**: [AGENTS.md](../../AGENTS.md) (Milestone 0 rules/pointers).
- **Untracked (before Phase 01)**: `docs/mali-port/` (`README.md`, `STATE.md`, `ROADMAP.md`, `DECISIONS.md`).
- **Ignored (`git status --ignored -s`)**:
  - [android/app/local.properties](../../android/app/local.properties) (SDK, NDK `28.2.13676358`, CMake `3.22.1` paths).
  - `__pycache__/` directories under `dm/games/`, `dm/gfx/tools/`, `dm/tools/`, `scripts/`.
- **Safety Scan**: Confirmed zero game dumps (`.nup`, `.nsp`, `.xci`, `.nca`), zero captures (`.nvncap`), zero `prod.keys`/`title.keys`, and zero release keystores exist in `D:\malipeanutgpt`.

## 3. Gemini Mali Changes Present in Source (`origin/main..aad5e71`)

All 31 commits (`43ccd2c`..`aad5e71`) on top of `719d4f7` are preserved intact in `D:\malipeanutgpt`, touching 19 files:
- Build/Identity: [android/app/build.gradle](../../android/app/build.gradle) (`dev.nxnative.peanutmali.gpt`, `Peanut Mali GPT`), [android/host/CMakeLists.txt](../../android/host/CMakeLists.txt) (links `vka_bc_dec.cpp` + `dm/peanuts/third_party/bc_decoder/bc_decoder.cpp`).
- Vulkan replay (`dm/gfx/vk_android/`): `vka.h`, `vka_bc_dec.h`, `vka_bc_dec.cpp`, `vka_dev.c`, `vka_draw.c`, `vka_exec.c`, `vka_fmtlist.h`, `vka_gprof.c`, `vka_mem.c`, `vka_present.c`, `vka_pso.c`, `vka_t2tpath.h`, `vka_tex.c`.
- Host video: `dm/host/hle_codec_video.c` (pool/fallback init to `0xff000000u`).
- Docs/Config: `MALI_PLAN.md`, `PROJECT_CONTEXT.md`, `docs/env_switches.tsv` (`DM_VK_MALI_STAGING`).

## 4. APKs, Build Artifacts & SHA-256 Checksums

- **Pre-existing APKs in `D:\malipeanutgpt` (Phase 01)**: **0** (`android/app/out/` and pre-Phase-02 `android/app/build/outputs/apk/` did not exist).
- **Reproduced Baseline APK (Phase 02)**:
  - Gradle output: `android/app/build/outputs/apk/debug/nxnative-debug.apk` (`17,063,894` bytes)
  - Archived path: `.mali-dev/artifacts/peanut-mali-gpt-0100C49025D3E000-baseline-3d42b0e-dirty-debug.apk` (plus `.sha256` and `.info.txt`)
  - Package ID: `dev.nxnative.peanutmali.gpt` (`Peanut Mali GPT`, `versionCode=1`, `versionName=0.1-bringup`)
  - Source commit: `3d42b0ef5983` (`+dirty` from `.gitignore` update `/.mali-dev/` during Phase 02 build)
  - APK SHA-256: `8847425A410D2E1B2B37FD74858124EBB63FF71F498AA3A143E98E5CFCBD7F7A`
  - Signing cert SHA-256: `af3f1f346201c66db8c5fe7b22115a6707e8f3926a7f1a870ee8b0b0b8aceb4e` (`CN=Android Debug`)
- **Note on External Gemini APK**: Any external APK held on the phone or in another folder was not present in `D:\malipeanutgpt`; its SHA-256 should still be recorded before any replacement.
- **Shader Chain Versions in Tree**:
  - `DMSH_CHAIN`: `cdcf140b1558` ([dmsh_chain.h](../../dm/gfx/nvn/dmsh_chain.h))
  - `DMSH_VK_CHAIN`: `c679ddfbc5db`, `DMSH_VK_ABI`: `3d4e8bb1e1e8` ([dmsh_chain_vk.h](../../dm/gfx/nvn/dmsh_chain_vk.h))

## 5. Upstream Commit Identification & Recorded Uncertainties

- **Identified Base Commit**: `719d4f7b6ffdf7c5ecb6b7b4dc1d488411ea5b10` (`Peanuts Native 0.1.7`, matching [peanuts/VERSION](../../peanuts/VERSION) = `0.1.7`), currently tagged/tracked as `origin/main` in `Elphari97/peanuts-native-mali`.
- **Uncertainty 1 (Upstream Sync)**: `https://github.com/igawa6/peanuts-native` is not configured as a git remote in `.git/config`, and upstream updates are prohibited in this phase. Therefore, it is not locally verified whether `719d4f7` equals the current `igawa6/peanuts-native` `0.1.7` tag or HEAD, or whether downstream `peanuts-native-mali` omitted/modified any commit before `719d4f7`.
- **Uncertainty 2 (APK Source Correspondence)**: Because no APK or `build_test/` exists in `D:\malipeanutgpt` and `PROJECT_CONTEXT.md` cites commit `1e401fa` while `HEAD` is `aad5e71` (including `d44b76a`, `52f0934`, `aad5e71`), it is **not verified** that the previously tested APK matches `aad5e71`.

## 6. Safe Ignore Rules Configured

Updated root [.gitignore](../../.gitignore) with anchored build directories (`/build/`, `/build_*/`, `/out/`, `/.gradle-local/`, `/.android-local/`) and artifact/private patterns (`*.apk`, `*.aab`, `*.apks`, `*.nup`, `*.nsp`, `*.xci`, `*.nca`, `*.nvncap`, `*.keystore`, `*.jks`, `*.p12`, `*.pem`, `prod.keys`, `title.keys`, `env.txt`, `env-*.txt`, `ctl.txt`, `last-exit.txt`, `nxnative-logcat*.txt`). Verified against `git ls-files` that zero tracked files match these rules (source package `android/app/src/main/java/dev/peanuts/build/` remains tracked).
