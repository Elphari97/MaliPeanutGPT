# M6D-R — Authority Stabilization, Alias Correctness & Extended Validation Report

## 1. Executive Summary & Decision Gate

- **Device**: Xiaomi 15T Pro (Dimensity 9400+, ARM Mali-G925-Immortalis MC12, stock Vulkan 1.3.278 driver `0xc401000`).
- **Branch**: `mali-port-dev` (over M6D `2f7d716`).
- **Default Flag**: `DM_VK_MALI_READBACK_OPT=0` (unchanged).
- **Decision**: **PARTIAL PASS** — **Keep `DM_VK_MALI_READBACK_OPT=0` by default; do not tag `mali-m6d-verified` yet.**
  - Fixed virtual alias unmap authority clearing (`mtl_pool_del`), removed fixed 64-fragment upload batch cap (`mali_sync_ro_subtract_gpu_auth`), and added peak/eviction diagnostics (`auth_peak_ranges`, `auth_peak_bytes`, `auth_evictions`).
  - **Selftests (`HOST_CACHED=1`)**: **9/9** Mali selftests **PASS** (`graphics selftest returned 0: PASS`, `0` `GROUP_ERROR_FATAL`).
  - **2-Match Extended Validation (`READBACK_OPT=1`, `HOST_CACHED=0`)**:
    - Match 1 (full match) + Menu + Match 2 up to frame `24,653` (`931 s`, `15.5 min`) ran cleanly with **`0` `GROUP_ERROR_FATAL`**, bounded `g_gpu_auth` (`1,028` active ranges, peak `1,449` / `84.09 MB`, `0` evictions, `0.50 ms/frame`), **`94%` readback reduction** (`17.94 GB` vs `309.81 GB` in M5E), and **`-63.4%` normalized longframes** (`127.6` vs `348.5 / 1k frames` in M5E).
    - **Blocker**: In the final ~5 seconds of Match 2 (frames `24,660–24,703`, `934–935 s`), **`14` `GROUP_ERROR_FATAL` (`status 0x...2c3`)** events occurred alongside flickering and a temporary hang/stall (`frame 24703 whole frame 421.4 ms`, `fb_alias=1550`).

## 2. M6D-R.1 — Fatal Events & Alias Audit

- **Fatal Event Details**:
  - Gate B (`gateB_runB_pass.log`): `2` `GROUP_ERROR_FATAL` events 68 ms apart at frame `2637` (`155.07 s`), `(mali-event-hand) BASE: basep_event_dump_error <unknown>`, `status(0x270002c3)` and `status(0x50002c3)`.
  - Gate C (`gateC_2match.log`): `0` `GROUP_ERROR_FATAL` for `24,653` frames (`15.5 min`), then `14` `GROUP_ERROR_FATAL` events at `934–935 s` (`status 0x10002c3..0xd0002c3`).
  - Earlier baselines (`gateA_runA.log`, `M5E 085949.log`) had `0` `GROUP_ERROR_FATAL` events.
- **Root Cause & Alias Fixes Applied (M6D-R.2)**:
  1. **Virtual alias unmap (`vka_mem.c:mtl_pool_del`)**: Unmapping one virtual pool subrange previously called `vka_mali_auth_clear_range()`, resolving virtual->physical and clearing `g_gpu_auth` for the underlying physical pool even while other aliases remained live. Fixed by only clearing `g_gpu_auth` when a physical pool (`e.segs.n > 0 || vka_addr(...)`) is destroyed.
  2. **Batch flush in `mali_sync_ro_subtract_gpu_auth`**: Replaced the fixed `nup < 64` cap with batch flushing so fragments beyond 64 are never dropped.
  3. **Remaining Uncertainty**: The late `status 0x...2c3` Mali CSF faults under `READBACK_OPT=1` (`fb_alias=1550` in 2 matches) did not occur in Match 1 or the first 15.5 minutes, and remain an unresolved correctness blocker before enabling `READBACK_OPT=1` by default.

## 3. M6D-R.3 — Regression Tests & Authority Overhead

- Tested flag combinations on Xiaomi 15T Pro (`m6d-r-test`):
  - `DM_VK_MALI_STAGING=1`, `DM_VK_MALI_HOST_CACHED=1` (`.mali-dev/logs/m6d/selftest_m6dr_cached.log`): **9/9 PASS** (`m5d` 5/5, `m6b` 2/2, `m6c readback-opt`, `m6d cross-frame-authority` including SSBO, `OP_CLEAR_BUF`, 3 resets, partial `[60..132)` CPU overwrite, `reconcile` fallback, pool reuse, and `indirect ro=0` preservation).
  - `DM_VK_MALI_STAGING=1`, `DM_VK_MALI_READBACK_OPT=1`, `DM_VK_MALI_HOST_CACHED=0`: Gate C 2-match run (`24,900` frames).
- **Authority Tracking Overhead (`gateC_2match.log`, 24,900 frames)**:
  - Active ranges: `1,028` (`83.63 MB`); Peak: `1,449` ranges (`84.09 MB`) vs `8,192` cap (`0` evictions).
  - Transitions: `906,156`; Surviving resets: `25,243`; Stale uploads prevented: `13,232,836` (`196,999.99 MB` gross avoided); CPU time: `12,638.68 ms` (`0.50 ms/frame`).

## 4. M6D-R.4 — Normalized Performance & FPS Cap Interpretation

- **30 FPS Game Cap**: Although the display pacer runs at `16.62 ms` (`60 fps` window on `120.3 Hz` panel), FC 27 itself caps gameplay at **`30.0 fps`** (`28.66–29.88 fps` steady-state even when `GPU busy p50` is `15.53 ms`). Thus `READBACK_OPT=1` cannot raise FPS above 30 fps; gains appear in memory traffic and longframe frequency.
- **Normalized Longframe & Traffic Comparison (Active Gameplay, frames `>= 3000`)**:

| Metric | M5E Baseline (`085949.log`, OFF) | Gate A (`gateA_runA.log`, OFF) | Gate C 2-Match (`gateC_2match.log`, ON) |
|---|---|---|---|
| Gameplay frames / mins | `25,762` / `15.57 min` | `3,299` / `1.92 min` | `21,716` / `12.55 min` |
| Steady FPS | `28.66 fps` | `29.88 fps` | `29.00 fps` |
| GPU busy p50 / p90 | — | `15.53 / 20.57 ms` | `18.05 / 23.49 ms` |
| Rec->GPU end p50 / p90 | — | `28.23 / 37.94 ms` | `30.82 / 36.52 ms` |
| Longframes / 1k frames | `348.5` (`576.7 / min`) | `374.4` (`642.7 / min`) | **`127.6` (`220.9 / min`)** |
| Longframe `>50 / >100 / >200 ms` | `6,629 / 70 / 29` | `597 / 4 / 1` | `586 / 56 / 33` |
| Longframe p50 / p90 / p95 / p99 | `54.3 / 62.6 / 65.2 / 91.0 ms` | `49.8 / 58.1 / 60.5 / 67.3 ms` | `46.4 / 53.6 / 59.9 / 237.4 ms` |
| Total `bytes_from_gpu` | `309,811.74 MB` (28.8k f) | `47,568.32 MB` (6.3k f) | **`17,939.81 MB` (24.9k f)** |

- **Gross vs Net Upload Accounting**: `auth_upload_bytes_avoided` (`196,999.99 MB` in 24.9k frames) counts gross logically skipped bytes at every `vka_mali_sync_ro()` / `preserve_auth()` call hitting `g_gpu_auth`; net `bytes_to_gpu` dropped `12.0%` (`40.03 -> 35.23 MB/frame` in Gate A vs Gate B) because `tgt 10` `gw_up` and CPU-accessible buffers still dominate `bytes_to_gpu`.
