# M5C.3 — Texture Prepare Optimization Report

- **M5C.3 Commit**: `142a753`
- **Baseline**: `texture prepare` cost `11.0–12.1 ms/frame` in FC 27 match gameplay (`190801.log`, >60% of total CPU replay time).

## 1. Phase Breakdown Instrumentation

`vka_tex_prepare()` now records per-phase CPU timers printed every 300 calls (`M5C texprof`):
- `gw_sync`: `vka_mali_sync_from_gpu` pre-pass over coalesced retired `g_gw` spans.
- `gw_up`: GPU-written texture re-uploads.
- `dirty_scan` / `dirty_up`: full live-image dirty scan and row/band/tracked uploads.
- `desc`: descriptor table updates (`vkUpdateDescriptorSets`).

## 2. Eliminated Redundant Shadow Memory Writes in `upload_rows_tracked` / `upload_bands_tracked`

- Both `upload_rows_tracked()` and `upload_bands_tracked()` copy guest RAM into `vka_scratch` (`s.ptr` / `s.buf`), which is already a dedicated `HOST_VISIBLE | HOST_COHERENT` staging buffer, and record `vkCmdCopyBufferToImage(cb, s.buf, im->img, ...)`.
- Previously, both functions **also** called `vka_mali_sync_to_gpu()` on the pool's `mali_mapped` shadow buffer (writing up to `12 MB/frame` to uncached device memory that `vkCmdCopyBufferToImage` never reads).
- Replaced that unconditional `vka_mali_sync_to_gpu()` with `vka_mali_sync_invalidate_range()` (gated by `DM_VK_MALI_TEX_SHADOW_SYNC=0`, reversible to `1`), preserving correctness for any buffer binding that aliases the same guest range.
