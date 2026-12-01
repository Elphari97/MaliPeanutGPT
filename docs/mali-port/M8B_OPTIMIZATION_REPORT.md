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
- **Measured Result (`0.6-m8b-2`, `10,500+` frames, `0100C49025D3E000-20261201-175721.log` + CSV `210` samples)**:
  - `DM_VK_PUSH_DELTA=1` active on Mali-G925: `partial pushes (DM_VK_PUSH_DELTA) wrote 21–25 % of their descriptors` (~75–79% push descriptor traffic eliminated, `0` crashes, `0` rendering regressions).
  - Discharge power (`210` samples, USB disconnected): overall avg dropped **`6.43 W -> 6.11 W`**; active gameplay (`>=45 FPS`, `157` samples) dropped **`7.01 W -> 6.54 W`** (`-0.47 W`).
  - `draw path`: `16.55 – 20.08 us/draw` (`sets 7.15–8.59 us`: `writes 6.17–7.36 us` still dominates before delta comparison).
  - Meanwhile `M8B gw_row_opt` had `119` hits (`842.4 MB` saved) vs `3,803` misses due to whole-buffer `has_pend` checks on ring `tbuf` textures -> motivating **M8B-1b** row-scoped pending check.
