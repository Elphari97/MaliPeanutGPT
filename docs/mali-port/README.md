# MaliPeanutGPT — Project Memory & Navigation

**MaliPeanutGPT** is an independent Android Vulkan compatibility effort (branch `exp-gpt`, package `dev.nxnative.peanutmali.gpt`, app name `Peanut Mali GPT`) forked from `peanuts-native` / Banana Native (`nxnative`). Its goal is to achieve complete, correct rendering and stable execution on **ARM Mali GPUs using the stock Android Vulkan system driver**, while preserving original Adreno/Turnip compatibility.

## Target Device & Scope

- **Device**: Xiaomi 15T Pro (MediaTek Dimensity 9400+, ARM Mali-G925)
- **Driver**: Stock Android Vulkan System Driver (no root, no SELinux bypasses, no kernel modifications)
- **Current Focus Title**: EA SPORTS FC 27 (`0100C49025D3E000`, Frostbite 2025.1.2, SDK 22.2.0)

## Primary Objectives

1. Preserve existing progress without deleting working code or APKs.
2. Reproduce the APK build cleanly from verified source in `<REPO_ROOT>`.
3. Identify verified root causes of rendering failures before writing fixes.
4. Support Mali using the stock system driver (preferring functional zero-copy memory when supported; implementing correct Copy Mode when necessary).
5. Restore complete graphics (menus, banners/intro, pitch, players, objects) before optimizing performance.
6. Preserve original Adreno/Turnip behavior (`mali_staging == 0`).

## Non-Negotiable Engineering Rules

- **Workspace**: Work only inside `<REPO_ROOT>` and approved reference directories. Never modify the original project or use destructive Git commands without explicit approval.
- **No Fake Capabilities / Silent Skips**: Never fake Vulkan capabilities, bypass readiness checks without implementing required functionality, or silently skip unsupported rendering operations. Never invent function names or environment variables.
- **Evidence First**: Never assume source matches an external APK—verify first. Never claim a test passed unless it actually ran.
- **Reversibility & Scope**: Keep experimental Mali changes gated (e.g. `DM_VK_MALI_STAGING=1` or capability-gated) and independently reversible; do not rewrite unrelated components or HLE/CPU loader logic unless verified necessary.
- **License & Privacy**: Verify third-party licenses before copying code. Never commit game files, keys, firmware, signing credentials, or private captures.
- **Language**: Write code/docs/logs in English; **explain all manual operations to the user in Vietnamese**.

## 10-Step Milestone Workflow

Execute **one milestone at a time** (never auto-advance without user approval):

1. Read project documentation (`AGENTS.md`, `docs/mali-port/*`).
2. Inspect the actual source.
3. Identify relevant functions and dependencies.
4. Explain the verified problem.
5. Propose a minimal implementation.
6. Implement only the assigned milestone.
7. Build and run available tests.
8. Review the Git diff.
9. Document actual results and unresolved risks in `docs/mali-port/`.
10. Create a Git checkpoint after verification.

## How to Resume in a New Conversation

Read these files in order before doing any work:

1. [AGENTS.md](../../AGENTS.md) — Global repository and MaliPeanutGPT rules.
2. [BASELINE.md](BASELINE.md) — Phase 01 workspace, Git, APK, and upstream base preservation report.
3. [BUILD_GUIDE.md](BUILD_GUIDE.md) — Phase 02 reproducible build instructions, toolchain versions, and APK checksums.
4. [CURRENT_STATUS.md](CURRENT_STATUS.md) — Current active branch, symptoms, and status summary.
5. [STATE.md](STATE.md) — Detailed codebase audit and verified vs hypothetical root causes.
6. [ROADMAP.md](ROADMAP.md) — Milestone plan and current active milestone.
7. [UPSTREAM_DIFF.md](UPSTREAM_DIFF.md) — Phase 03 function-by-function upstream diff audit (`719d4f7` -> `aad5e71`).
8. [MEMORY_AUDIT.md](MEMORY_AUDIT.md) — Phase 03 guest/GPU memory, virtual pool, and sync audit.
9. [GRAPHICS_AUDIT.md](GRAPHICS_AUDIT.md) — Phase 03 graphics, shader, BCn RT, and skip-path audit.
10. [CROSS_PROJECT_RESEARCH.md](CROSS_PROJECT_RESEARCH.md) — Phase 04 cross-project source research (`nx2android-mtk`, `nx2android`, `BOTWRecompAndroid`, `MHGURecomp`).
11. [M4A_BASELINE_REPORT.md](M4A_BASELINE_REPORT.md) — Milestone 4A baseline preservation, Phase 04 validation, `test_docs.py` investigation, and shader library audit.
12. [M4A_AB_TEST_MATRIX.md](M4A_AB_TEST_MATRIX.md) — Milestone 4A single-variable A/B diagnostic matrix (`A0`–`A5`).
13. [M4B_INTEGER_RT_REPORT.md](M4B_INTEGER_RT_REPORT.md) — Milestone 4B Mali narrow integer RT audit, hardware selftest, fix, and FC 27 negative validation.
14. [NEXT_TASK.md](NEXT_TASK.md) — Exact next milestone checklist.
14. [DECISIONS.md](DECISIONS.md) — Architectural decisions, license checks, and checkpoint log.

Legacy context documents ([PROJECT_CONTEXT.md](../archive/PROJECT_CONTEXT.md), [MALI_PLAN.md](../archive/MALI_PLAN.md)) are preserved in `docs/archive/` for reference only; `docs/mali-port/` is the authoritative, verified source of truth.
