# M6E.2 — Upload & Dirty Tracking Optimization Report

- **Branch**: `m6e-overdrive` (over `c345669`, `mali-v0.2-flowstate`)
- **Feature Flag**: `DM_VK_MALI_UPLOAD_OPT=0/1` (default **`0`**, Mali `V.mali_staging` only; Adreno/Turnip untouched)
- **Diagnostic Flag**: `DM_VK_MALI_UPLOAD_ATTRIB=0/1` (default **`0`**)
- **Status**: **VERIFIED (PASS)** — Selftest `10/10 PASS`, A/B Benchmark `-39.3% bytes_to_gpu`, 2-Match Final Verification (`37,859` frames) **`-64.6% bytes_to_gpu`** vs FlowState baseline, `0` `GROUP_ERROR_FATAL`.

---

## 1. Selected Optimization (`DM_VK_MALI_UPLOAD_OPT=1`)

Based on M6E.1 attribution (`53.6%` from `TBUF` + `UBO` bypassing/resetting the RO cache, `89.2%` unchanged bytes):

1. **Same-Submission RO Caching for `UBO` (`vka_draw.c:1055`)**:
   - `ubo_desc()` passes `ro = 1` when `vka_mali_upload_opt_on()`, eliminating `~97.8%` of redundant intra-submission UBO copies (`9,710.66 -> 268.41 MB` in 60s attribution) with zero `mprotect` overhead.
2. **RO Caching + Cross-Submission Dirty-Tracked Persistence for `TBUF` & Large Static Buffers (`vka_tbuf.c:175`, `vka_mem.c`)**:
   - `vka_tbuf_refresh()` (`vka_tbuf.c:175`) passes `ro = 1` when `vka_mali_upload_opt_on()`.
   - `vka_mali_sync_ro()` write-protects `TBUF` (`M6E_SRC_TBUF`) and large read-mostly buffers (`size >= 65536`, excluding `UBO`/`SSBO`) using the `stamp, protect, then read` invariant (`nvn_dirty_now()` + `nvn_dirty_protect()` for physical pools, `nvn_sparse_gen()` + `nvn_sparse_protect()` for virtual pools).
   - `vka_mali_sync_reset()` preserves clean intervals across submissions, dropping only intervals where `nvn_dirty_since_span()` / `nvn_sparse_since()` detects a CPU write or virtual-pool remap.
   - `mali_invalidate_range_one()` preserves stamped `is_vpool` intervals when unrelated physical ranges are invalidated.
   - `mali_sync_dir(..., to_gpu=0)` wraps GPU→CPU readbacks in `nvn_dirty_hold()` / `nvn_dirty_unhold()`.

---

## 2. Rejected Alternatives (Measured & Discarded)

1. **`nvn_dirty_protect` on `UBO`s + per-draw dirty check (M6E-Opt1)**:
   - Caused `5.84M` `dirty_misses` / `mprotect`↔`SIGSEGV` thrashing on dynamic UBO pages; `bytes_to_gpu` doubled (`83.8 -> 182.3 GB`) and `draws` CPU time rose (`8.60 -> 20.96 ms`).
2. **`nvn_dirty_protect` on small `< 64 KiB` `VERTEX` / `INDEX` buffers in virtual pools (M6E-Opt3)**:
   - Small `1–2 KB` dynamic vertex/index buffers share `4 KiB` pages with dynamic CPU-written data, causing `553,742` `dirty_misses` and `g_vp_mu` contention (`recording 13.19 -> 15.04 ms`).

---

## 3. Correctness Invariants Preserved

- **No M6C stale-memory regression**: `mali_sync_ro_subtract_gpu_auth()` continues to subtract `g_gpu_auth` on every sync; `vka_mali_sync_from_gpu()` calls `vka_mali_sync_invalidate_range()` and `nvn_dirty_hold()`.
- **Guest CPU & host write tracking**: `nvn_dirty_protect()` / `nvn_sparse_protect()` catch direct guest CPU writes (via `SIGSEGV` fault handler) and host pre-writes (`dm_guest_write_prep`).
- **Virtual pool remapping**: `nvn_sparse_since()` checks `e->gen > iv.vgen` in addition to physical page generations.
- **Pool reuse & destruction**: `nvn_dirty.c` `r->born` invalidates older stamps on address reuse; `mtl_pool_del` clears `g_mali_ivs`.
- **Reversibility**: `DM_VK_MALI_UPLOAD_OPT=0` (compiled default) preserves exact FlowState behavior; Adreno/Turnip (`V.mali_staging == 0`) is untouched.

---

## 4. Modified Source Files

- `dm/gfx/vk_android/vka.h`
- `dm/gfx/vk_android/vka_mem.c`
- `dm/gfx/vk_android/vka_tex.c`
- `dm/gfx/vk_android/vka_draw.c`
- `dm/gfx/vk_android/vka_exec.c`
- `dm/gfx/vk_android/vka_tbuf.c`
- `dm/gfx/vk_android/vka_selftest.c`
- `dm/gfx/nvn/hle_nvn.c` (export `nvn_sparse_protect` removed duplicate; already present)
