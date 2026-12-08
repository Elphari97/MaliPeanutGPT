# M8B Optimization Report — Road to 60 FPS / 4 Watts

## M8B-1: Texture Prepare Fast Path (`DM_VK_MALI_GW_ROW_OPT=1`, commit `4a35136c`)

- **Measured Bottleneck (`0.6-m8b-diag1`, `6,300` prepares)**:
  - `vka_tex_prepare()`: `gw_up 19,674.7 ms`, `gw_sync 3,738.7 ms`, `dirty_scan 5,226.4 ms`.
  - Top 3 GPU-write (`g_gw`) re-upload culprits were `NVN_TEXTURE_TARGET_BUFFER` (`tgt 10`) textures (`16384x34`, `16384x14`, `16384x4`), re-uploaded whole-image (`8.4 MB` / `3.3 MB` / `0.5 MB`) via `gw_content()` `malloc + memcpy` whenever a small GPU write landed in their range.
- **Change**:
  - Added `DM_VK_MALI_GW_ROW_OPT=1` (default `1` under `V.mali_staging`) in `dm/gfx/vk_android/vka_tex.c` to re-upload only the touched row span `[rlo, rhi)` via `upload_rows_tracked()` when no pending `g_gw` overlaps the texture range.
- **Measured Result (`0.6-m8b-1`, `6,900` prepares, `0100C49025D3E000-20261201-174949.log`)**:
  - `gw_up` dropped from `19,674.7 ms` (`6,300` prepares) to **`7,401.2 ms` (`6,900` prepares)** (`-62.4%` raw / `-65.6%` per-prepare).
  - `gw_sync` dropped from `3,738.7 ms` to **`897.1 ms`**.
  - `gw_row_opt`: `60` hits (`saved 192.5 MB`), `2,762` misses (caused by ring/arena `tbuf` textures having an active next-frame pending `g_gw` overlapping `[a, b)` -> follow-up candidate: range-scoped `gw_content` for `tbuf` rows).
  - Steady gameplay (`f6000`–`f6900`): `53.66 – 59.81 FPS`, `1% low 17.31 – 37.14 FPS`, `0` crashes / `0` `SIGSEGV`.

---

## M8B-2: Descriptor & Draw Path Optimization (`DM_VK_PUSH_DELTA=1` on Mali, commit `18d1f49e`)

- **Measured Bottleneck (`M8A`)**: `draw path` = `16.51 us/draw` (`sets 7.41 us`, `VB+dyn 4.26 us`). Upstream `vka_draw.c:1876` enabled `DM_VK_PUSH_DELTA` only on Turnip and Qualcomm (`0` on Mali).
- **Change**: Enabled `DM_VK_PUSH_DELTA` by default when `V.mali_staging` is active (reversible via `DM_VK_PUSH_DELTA=0`).
- **Measured Result (`0.6-m8b-1b`, `7,500` prepares, `0100C49025D3E000-20261201-181104.log` + CSV `150` samples)**:
  - `M8B gw_row_opt`: **`420` hits** (`3,177.3 MB` upload traffic saved in ~2 min), `2,434` misses; `gw_sync 1,555.9 ms`, `gw_up 11,182.1 ms`.
  - Steady gameplay (`f6300`–`f6900`): `55.33 – 59.16 FPS`, `1% low 27.06 – 31.52 FPS`, `0` crashes / `0` `SIGSEGV`.
  - Discharge power (`150` samples, USB disconnected): overall **`6.03 W`**, gameplay (`>=45 FPS`, `112` samples) **`6.48 W`**, peak **`7.86 W`** (`-1.13 W` peak vs `diag1`), battery temp `36.9°C -> 37.6°C`.

---

## M8B-1e: Memory Traffic & Readback Optimization (`DM_DIRTY_CHUNK=1` + `DM_VK_MALI_HOST_CACHED=1` on M6G)

- **Root Cause (`M8B-1d` full match)**:
  - `dirty_scan` (`47.5s`) scanned every 4 KiB page of tracked textures sharing the 512 MB `app_pool`.
  - `gw_sync` (`38.7s`, `30.88 GB` `bytes_from_gpu`) and `gw_up` (`22.6s`) read uncached `HOST_COHERENT` shadow memory (`s.mali_mapped`) via CPU `memcpy`.
- **Change (`nvn_dirty.c`, `Prefs.java`, `docs/env_switches.tsv`)**:
  - Added 64-page chunk generation summary (`cgen` in `nvn_dirty.c`, `DM_DIRTY_CHUNK=1`, reversible via `DM_DIRTY_CHUNK=0`) for O(1) clean-chunk skip in `nvn_dirty_since_span()` / `nvn_dirty_bounds_since()`.
  - Enabled `DM_VK_MALI_HOST_CACHED=1` for `MALI_BACKEND_M6G` in `Prefs.java` (preserving `0` for `FlowState` / `Basic Mali`, and reversible via `env.txt`), using existing `mali_flush_range()` / `mali_inval_range()` / `mali_inval_boundary_atoms()` in `vka_mem.c`.
- **Measured Results (`0.6-m8b-1e`, Native `1.0x`, `Balanced`)**:
  - **2-min `Test 1` (`DM_DIRTY_CHUNK=1`, `HOST_CACHED=0`)**: `scan_only` dropped **`1,009.8 -> 606.4 ms / 1k prepares`** (**`-40.0%`**), `rec_p50 10.20 ms`, `59.21 FPS` (`48.5` 1% low), `5.95 W` (`100.5 mJ/frame`).
  - **Full Match (`595s`, `33,000` prepares, `DM_DIRTY_CHUNK=1` + `DM_VK_MALI_HOST_CACHED=1`)**:
    - `gw_sync`: **`38,690.7 ms -> 3,711.8 ms`** (**`10.4x` faster, `-90.4%`**).
    - `gw_up`: **`22,561.8 ms -> 2,325.2 ms`** (**`9.7x` faster, `-89.7%`**).
    - `bytes_to_gpu`: **`606.86 -> 300.98 GB`** (**`-50.4%`**); `bytes_from_gpu`: **`30.89 -> 9.95 GB`** (**`-67.8%`**).
    - CPU `recording` p50: **`15.80 -> 13.90 ms`**; sustained FPS: **`58.99 FPS`** (`46.1` 1% low); Gameplay Power: **`5.93 W`** (**`100.5 mJ/frame`**); `0` crashes / `0` rendering regressions.

---

## M8B-1d: Dirty Scan & GPU-Write Sync Optimization (`nvn_dirty max_gen` + `DM_VK_MALI_PREP_OPT=1`)

- **Phase 1 Counter Audit (`573.8 GB` in `M8B-1c`)**:
  - `g_m8b_gw_row_saved` (`573,785.0 MB` in `M8B-1c`) sums `im->L.size - slice_len` per retired `g_gw` write (`60,196` writes on `16384x34` at `8.91 MB` each). In `M8B-2b`, `gw_content()` set `im->gw_seen = g_gwseq - 1` so multiple retired writes in one frame collapsed into 1 full upload (`8,843` writes = `~78.8 GB` frame-level full uploads). Thus `573.8 GB` reflects per-write avoided full-image uploads, while `gw_up` (`79.0s -> 19.4s`, `-75.5%`) and `CPU recording p50` (`17.40 -> 15.40 ms`) reflect the real CPU savings.
- **Phase 2 Root-Cause Findings (`gw_sync 28.4s`, `dirty_scan 46.5s`)**:
  - `M8B-1c` `upload_rows_tracked_ovr()` still called `vka_mali_sync_to_gpu()` on `[sync_off, sync_len)` after `mali_gw_sync_spans_locked` had just copied those bytes from `s.mali_mapped`, adding `+194 GB` of redundant `bytes_to_gpu`, plus `90,545` `nvn_dirty_protect()` (`mprotect`) calls on `8.91 MB`.
  - `dirty_scan` looped over all `g_live` textures and scanned every 4 KiB page in `nvn_dirty_since_span()`, though most tracked textures live in one shared 512 MB `app_pool` (`range_t`).
- **Change (`nvn_dirty.c`, `vka_tex.c`, `vka_ctl.c`, `docs/env_switches.tsv`)**:
  - Added atomic `max_gen` per `range_t` in `nvn_dirty.c` for O(1) clean-pool early exit in `nvn_dirty_since_span()` / `nvn_dirty_bounds_since()`.
  - Added `DM_VK_MALI_PREP_OPT=1` (default `1` when `V.mali_staging` is active, reversible via `DM_VK_MALI_PREP_OPT=0`) in `vka_tex.c`: skips redundant `vka_mali_sync_to_gpu()` when `from_gw && !ovr`, avoids advancing `im->stamp` / calling `mprotect` on 8.91 MB during `from_gw` row-slice uploads, and skips non-tracked static images before `img_pool_dead()` in `dirty_scan`.
- **Measured Result (`0.6-m8b-1d`, `705s` full match at `1.0x`, `Balanced`, `SW_CACHE=1`, `36,300` prepares, warm start `37.4 -> 44.3°C`)**:
  - Normalized `dirty_scan`: **`1,435 -> 1,309 ms / 1k prepares`** (`-8.8%` vs `1c`).
  - Gameplay Power: **`6.36 W -> 6.01 W`** (**`-0.35 W` / `-5.5%`**), session **`5.73 W`**, **`104.9 mJ/frame`** (`-4.1%` vs `1c`).
  - Performance: **`57.27 FPS`** avg (`46.7` 1% low, `15.80 ms` recording p50, `3.40 ms` tex_prep p50), `0` crashes.
  - Remaining bottleneck: `gw_sync` (`38.7s`, `30.88 GB` uncached `HOST_COHERENT` reads in `vka_mali_sync_from_gpu`) and `dirty_scan` inside the shared 512 MB `app_pool`.

---

## M8B-1c: Row-Slice Pending GPU-Write Upload (`DM_VK_MALI_GW_ROW_OPT2=1`)

- **Measured Bottleneck (`0.6-m8b-2b` full match, `29,700` prepares)**:
  - `M8B gw_row_opt` had `2,413` hits vs **`25,692` misses**, causing `gw_up 79,002.4 ms` (`79.0s`), `texture prepare` `5.00 ms` p50 (`9.40 ms` max), CPU `recording` `17.40 ms` p50 / `21.70 ms` p90, and late-match FPS drift to `54.74 FPS`.
  - Root cause: `M8B-1b` fell back to full-image `upload_tracked()` (`gw_content()` `8.91 MB` / `3.67 MB` copy + upload) whenever any pending `g_gw` overlapped `[row_lo, row_hi)` or had `x->seq <= w->seq` in `[a, b)`.
- **Change (`vka_tex.c`, `vka_ctl.c`, `docs/env_switches.tsv`)**:
  - Added `DM_VK_MALI_GW_ROW_OPT2=1` (default `1` when `V.mali_staging` and `DM_VK_MALI_GW_ROW_OPT` are active, reversible via `DM_VK_MALI_GW_ROW_OPT2=0`): `gw_content_slice()` + `upload_rows_tracked_ovr()` / `tbuf_rows_copy_ovr()` copy and upload only the touched `[row_lo, row_hi)` slice even when pending GPU writes exist, capping `im->gw_seen` safely at `min(w->seq, earliest_unapplied_pending_seq - 1)`. Added per-reason miss counters (`op`, `kn`, `seq`, `full`, `oth`).
- **Measured Result (`0.6-m8b-1c`, `595s` full match at `1.0x`, `Balanced`, `SW_CACHE=1`, `32,400` prepares)**:
  - `gw_row_opt`: **`90,545` hits (`84.1%`)** (`81,425` `opt2` hits), `17,071` misses (`100%` genuine `full_span`, `0` `op`/`kn`/`seq`/`oth`), saving **`573,785.0 MB`**.
  - `gw_up`: dropped **`79.0s -> 19.4s`** (**`-75.5%`**); `texture prepare` p50 dropped **`5.00 -> 3.00 ms`** (`9.40 -> 4.40 ms` max).
  - CPU `recording`: dropped **`17.40 / 21.70 ms` -> `15.40 / 18.20 ms`** (p50 now `< 16.67 ms`).
  - Sustained Full-Match FPS: **`54.74 -> 58.18 FPS`** (**`+3.44 FPS`**, `46.5` 1% low), `6.36 W` (`109.4 mJ/frame`, temp `34.4 -> 42.1°C`), `0` crashes.
  - Next bottleneck exposed in `vka_tex_prepare()`: `dirty_scan` (`46.5s`) + `gw_sync` (`28.4s`) = `74.9s` of `94.2s` prepare time.

---

## M8B-2b: Stage Writes Optimization (`DM_VK_MALI_SW_CACHE=1`)

- **Measured Bottleneck (`0.6-m8b-0b3` at `1.0x`, Kick Off `f2270..f4324`)**:
  - `stage_writes` (`writes`): **`5.81–7.03 us/draw`** (median **`6.05 us/draw`**), of which `15.3 images` = `1.73–2.19 us` and `driver segments` = `0.40–0.45 us`. The remaining **`~3.8 us/draw`** came from repeating `vka_tex_gw_sync_cpu_to_gpu()`, `g_tmu` mutex + `g_ngw` scan, `vka_gpu_addr_run()`, and `g_mali_ivs` search for unchanged UBO/SSBO bindings within the same submission.
- **Change (`vka_draw.c`, `vka_tex.c`, `vka_mem.c`, `vka.h`, `vka_ctl.c`, `docs/env_switches.tsv`)**:
  - Added `DM_VK_MALI_SW_CACHE=1` (default `1` when `V.mali_staging` is active, independently reversible via `DM_VK_MALI_SW_CACHE=0`): a 256-entry submission-scoped direct-mapped buffer descriptor cache (`g_sw_buf`) for `ubo_desc()` and `ssbo_desc()`, keyed by `(addr, size, storage, sub, gw_epoch, iv_gen, seg_gen, ub_seq)`.
  - Preserves `vka_tex_gw_opaque()` on `DMSH_VK_BF_RW` SSBOs, `UB.seq` inline updates, `vka_seg_gen` segment unplace invalidation, and `g_mali_iv_gen` shadow invalidation.
- **Measured Result (`0.6-m8b-2b` at `1.0x`, same-binary A/B + full-match validation)**:
  - **Same-Binary A/B (`0.6-m8b-2b` + `Balanced` + `1.0x`, Kick Off `f2200..f4500`, `n=8` windows each)**:
    - `DM_VK_MALI_SW_CACHE=0`: `stage_writes` median **`6.45 us/draw`**, `draw path` median **`15.62 us/draw`**, `56.43 FPS` (`46.2` 1% low), `6.19 W` (`109.6 mJ/frame`).
    - `DM_VK_MALI_SW_CACHE=1`: `stage_writes` median **`4.97 us/draw`** (**`-22.9%`**), `draw path` median **`13.13 us/draw`** (**`-15.9%`**), **`59.33 FPS`** (`48.5` 1% low), **`6.08 W`** (`102.4 mJ/frame`, **`-6.6%`** energy/frame).
  - **`Auto` vs `0.6-m8b-0b3` (`1.0x`, `m8b-2b-1x.log`, `232` gameplay samples)**: `sw_cache` **`65%` hit rate** (`806,218 / 1,246,188`), `stage_writes` `6.05 -> 4.64 us/draw` (`-23.3%`), `draw path` `14.78 -> 12.26 us/draw` (`-17.1%`), `59.10 FPS` avg, `47.3` 1% low, `6.57 W`, `0` crashes.

---

## M8B-3 / M8B-4 / M8B-5 / M8B-6 Source Audits (Upstream 0.1.9 Baseline)

- **M8B-3 Barrier Deduplication**: `DM_VK_BAR_KEEP=1` is already active (`13.0 / 16.0` in-pass barriers kept inside the render pass; only `3.0` end the pass due to genuine feedback/memory hazards). Blindly removing remaining barriers risks Mali TBDR alias/RAW corruption; kept intact.
- **M8B-4 Render Pass Consolidation**: `DM_VK_PASS_KEEP=1` is already active (`39–41` passes/frame). Encoder pass cost is `0.25 ms/frame`. Incompatible pass merging was rejected to preserve rendering correctness.
- **M8B-5 Submission Batching**: Verified `vka_enc.c:541`: `"part submits"` (`81–88/frame`) counts internal command-encoder chunk switches, **not** Vulkan queue submissions. Actual `vkQueueSubmit` count is `2.0–3.0/frame` (`queue submit 0.0–0.1 ms/frame`). `DM_VK_ENC_BATCH=4096` is already active.
- **M8B-6 Frame Pacing**: Dominant `25–33.3 ms` stutter remains vsync quantization when `GPU p90` (`14.3–16.3 ms`) + `replay recording` (`14.2–17.1 ms`) approach `16.67 ms`.

---

## Remaining Limitations & Rejected / Deferred Items

- Remaining `2,434` `gw_row_opt` misses occur when a ring `tbuf` has a pending write inside the same touched row span or `seq <= w->seq`.
- `DM_RES_SCALE=0.5x` on FC27 only scales `2.0 / 19.2` passes because primary `1280x720` targets pair with unscalable storage/mixed targets (`RS_WHY_PASS_MIX`).
- Gameplay power improved from `7.01 W` to **`6.48 W`** (`~6.03 W` session avg), which reduces peak heat (`36.9 -> 37.6°C` over 2 min) but has not yet reached the `4.0 W` engineering goal at native 60 FPS `1.0x`.
  - `DM_VK_PUSH_DELTA=1` active on Mali-G925: `partial pushes (DM_VK_PUSH_DELTA) wrote 21–25 % of their descriptors` (~75–79% push descriptor traffic eliminated, `0` crashes, `0` rendering regressions).
  - Discharge power (`210` samples, USB disconnected): overall avg dropped **`6.43 W -> 6.11 W`**; active gameplay (`>=45 FPS`, `157` samples) dropped **`7.01 W -> 6.54 W`** (`-0.47 W`).
  - `draw path`: `16.55 – 20.08 us/draw` (`sets 7.15–8.59 us`: `writes 6.17–7.36 us` still dominates before delta comparison).
  - Meanwhile `M8B gw_row_opt` had `119` hits (`842.4 MB` saved) vs `3,803` misses due to whole-buffer `has_pend` checks on ring `tbuf` textures -> motivating **M8B-1b** row-scoped pending check.
