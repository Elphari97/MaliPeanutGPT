# MaliPeanutGPT — Current Status

Updated: `2026-11-26` (Phase 01 complete).

## Active Branch & Baseline

- **Active branch**: `mali-port-dev` (branched from `exp-gpt` at `aad5e71`).
- **Preserved refs**: `exp-gpt` (`aad5e71`), `main` (`52f0934`), `GPT-branch` (`52f0934`), `origin/main` (`719d4f7`).
- **Runtime source modifications**: None yet (Phase 00 & Phase 01 are preservation/audit only).

## What Works (Reported Externally, Pending Reproduction from `mali-port-dev`)

- Previously built Gemini APK reportedly launches EA SPORTS FC 27 (`0100C49025D3E000`) and reaches an active match while execution continues without crashing.
- **Not yet reproduced locally**: No APK is present in `D:\malipeanutgpt`; `HEAD` (`aad5e71`) includes post-`1e401fa` changes (`d44b76a`, `52f0934`, `aad5e71`) that must be built and tested on Xiaomi 15T Pro.

## Known Graphical Symptoms to Diagnose

- Menus are missing.
- Football pitch is invisible.
- Players are invisible.
- Banners and intro graphics are black or striped.
- Some objects only display outlines.
- The game continues executing.

## Verified Code Audit Summary (Detailed in [STATE.md](STATE.md))

- **Sparse Virtual Pool Sync Gap**: `vka_mali_sync_ro()` / `vka_mali_sync_to_gpu()` look up `sg_find((uintptr_t)addr)` without resolving virtual pool addresses (`nvn_sparse_run()`), even though Frostbite buffers (pitch, players, ball, stands) use sparse pool bindings (`vka_gpu_addr_run()`).
- **Sync Cache & Size Clamp**: `vka_mali_sync_ro()` probes 4 ways but always writes slot `h`, clamps at 16 MiB, and has no GPU->CPU sync callers (`vka_mali_sync_from_gpu()` unused).
- **`mali_bc_dec` Render-Target Flush**: `bcrt_flush()` writes shadow blocks via `vkCmdCopyImageToBuffer` into the shadow buffer and marks `gpu_owned = 1` without updating the decoded `im->img`.
- **Zero-Copy vs Copy Mode Untested on Mali-G925**: `place()` allocates `HOST_VISIBLE | HOST_COHERENT` without preferring `HOST_CACHED` or probing zero-copy extensions (`VK_EXT_external_memory_host`, etc.) on the Xiaomi 15T Pro stock Vulkan driver.
