# M6D-F — GPU Fault Isolation & Final Authority Stabilization Report

## 1. Executive Summary & Decision Gate

- **Device**: Xiaomi 15T Pro (Dimensity 9400+, ARM Mali-G925-Immortalis MC12, stock Vulkan 1.3.278 driver `0xc401000`).
- **Branch**: `mali-port-dev` (over M6D-R `82895bd`).
- **Default Flag**: `DM_VK_MALI_READBACK_OPT=0` (unchanged).
- **Decision**: **PARTIAL PASS** — **Keep `DM_VK_MALI_READBACK_OPT=0` by default; do not tag `mali-m6d-verified` yet.**
  - **Confirmed Forensic Finding**: Host-side `logcat` + `mali_fault_watch.ps1` proved that single `GROUP_ERROR_FATAL` (`status 0x...2c2`) events occur **even with `DM_VK_MALI_READBACK_OPT=0`** at boot/MapMemory (`frame 28`), and the MediaTek/Mali driver intercepts them via `[MTK_SUPPRESS_DEVICE_LOST] recreating vkqueue`. Thus, single `GROUP_ERROR_FATAL` driver events are **not** caused by `DM_VK_MALI_READBACK_OPT=1` or `g_gpu_auth`.
  - **Remaining Blocker**: The late Match 2 cascading stall (`14` `GROUP_ERROR_FATAL` `0x...2c3` + flicker/hang at `934–935 s` in `gateC_2match.log` under `READBACK_OPT=1`) has not yet been cleared by a clean 2-consecutive-match verification run.

## 2. M6D-F.1 — First-Fault Forensic Evidence

- **`fb_alias` Semantics Confirmed**: `fb_alias` (`auth_alias_fallbacks` in `vka_mem.c:mali_auth_resolve_spans`) counts sparse virtual-pool queries where `nvn_sparse_run()` encounters an unmapped page or >16 physical runs. In `gateC_2match.log`, it incremented steadily (`0 -> 1544` before frame `24,600`, `1550` after) and is **not** a framebuffer-aliasing error or fault trigger.
- **Driver Behavior Confirmed (`logcat-20261127-115822.txt`)**:
  - `W/mali: ==>[WARN] Received a GROUP_ERROR_FATAL error on group(0)`
  - `I/utmali.gpt:game: [MTK_SUPPRESS_DEVICE_LOST] m_num_queues =1, vkqueue[0] = 0x765b4972d8, tag as needs_reinitialization`
  - `I/utmali.gpt:game: [MTK_SUPPRESS_DEVICE_LOST] recreating vkqueue 0x765b4972d8, successfully`
  - Because the vendor driver suppresses `VK_ERROR_DEVICE_LOST` internally, in-process Vulkan error checks do not fire on single `GROUP_ERROR_FATAL` events; host-side ADB `logcat` capture (`scripts/mali_fault_watch.ps1`) is required.
- **Controlled Baseline vs Isolation Comparison (`m6d-f-test`)**:
  - `OPT_SCOPE=2` (`READBACK_OPT=1`, `FAULT_TRACE=1`): `GROUP_ERROR_FATAL` (`0x270002c2`) at frame `36` (`game-20261127-115822.log`).
  - `OPT_SCOPE=1` (`READBACK_OPT=1`, `FAULT_TRACE=1`): `GROUP_ERROR_FATAL` (`0x10002c2`) at frame `37` (`game-20261127-120030.log`).
  - `READBACK_OPT=0` (`FAULT_TRACE=0`): `GROUP_ERROR_FATAL` (`0x2b0002c2`) at frame `28` (`game-20261127-120255.log`).

## 3. M6D-F.2 / M6D-F.3 — Diagnostics & Isolation Implemented

- **Bounded Flight Recorder (`DM_VK_MALI_FAULT_TRACE=0/1`, default `0`)**:
  - Lockless 8,192-event circular ring buffer (`~320 KiB`, allocated lazily only when enabled) in `vka_mem.c`, recording `RESET`, `MARK_GPU`, `CLEAR_AUTH`, `RECONCILE`, `RO_SKIP`, `RB_SKIP_W`, `RB_SKIP_P`, and `INDIRECT` events with frame/tid/timestamp/range.
  - Dumps on `fence-stall` or `VK_ERROR_DEVICE_LOST` in `vka_dev.c`, paired with host-side ADB watcher `scripts/mali_fault_watch.ps1`.
- **Startup Isolation Scopes (`DM_VK_MALI_OPT_SCOPE=0|1|2`, default `0`)**:
  - `0`: Full M6D-R (`mtl_wait` + `mtl_wait_acq` + `vka_tex_prepare` skip + `g_gpu_auth`).
  - `1`: `vka_tex_prepare` skip only (`mtl_wait` and `mtl_wait_acq` sync normally).
  - `2`: `mtl_wait_acq` (`nvnWindowAcquireTexture`) + `vka_tex_prepare` skip (`mtl_wait` syncs normally).

## 4. Regression Test Matrix (`m6d-f-test`, Xiaomi 15T Pro)

| Flag Combination | Selftest Result | Log |
|---|---|---|
| `HOST_CACHED=0, READBACK_OPT=0` (+ internal `READBACK_OPT=1` in M6C/M6D tests) | **9/9 PASS** (`return code 0`, `0` `GROUP_ERROR_FATAL`) | `.mali-dev/logs/m6df/selftest_m6df_coherent_off.log` |
| `HOST_CACHED=1, READBACK_OPT=1, FAULT_TRACE=1` | **9/9 PASS** (`return code 0`, `0` `GROUP_ERROR_FATAL`) | `.mali-dev/logs/m6df/selftest_m6df_cached_opt.log` |

Covers `m5d` (5/5), `m6b` (2/2), `m6c readback-opt`, and `m6d cross-frame-authority` (SSBO + `OP_CLEAR_BUF` across 3 resets, partial `[60..132)` CPU overwrite, `reconcile` fallback, pool reuse, `indirect ro=0` preservation, and `>64` disjoint intervals batch flush).

## 5. Modified Files

- `dm/gfx/vk_android/vka.h`
- `dm/gfx/vk_android/vka_mem.c`
- `dm/gfx/vk_android/vka_tex.c`
- `dm/gfx/vk_android/vka_exec.c`
- `dm/gfx/vk_android/vka_dev.c`
- `dm/gfx/vk_android/vka_draw.c`
- `dm/gfx/vk_android/vka_selftest.c`
- `docs/env_switches.tsv`
- `scripts/mali_fault_watch.ps1`
