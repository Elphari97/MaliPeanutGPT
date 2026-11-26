# M5C.2 — Texture Dirty Tracking & GPU-Write Re-upload Report

- **M5C.2 Commit**: `142a753` (`mali-port(m5c.2-4): texprof, gw sync coalescing, skip redundant tex shadow sync, batch readback fences`)

## 1. Baseline Evidence (`190801.log`)

- By frame 1800: `tex_reup gw/dirty/sparse/vid = 1230 / 11737 / 159 / 0`, `gw_syncs = 81178`, `bytes_from_gpu = 9830.27 MB` (`~12.5 MB/frame` copied from uncached `HOST_COHERENT` shadow memory into guest RAM).
- Notice `longframe` reported `0 re-uploads` because `upload_rows_tracked` / `upload_bands_tracked` / `upload_tracked` inside `vka_tex_prepare()` did not increment `g_reup`, even though `12.0 MB` was uploaded on multiple match frames.

## 2. Changes Implemented

1. **Bounded Per-Resource Texture Profiler (`m5c_tstat_note`)**:
   - Tracks top textures by total re-uploaded bytes (`serial`, `w x h`, `format`, `target`, `gw_n`, `dirty_n`, `bytes`) and prints Top 4 every 300 `vka_tex_prepare()` calls (`M5C texprof top#1..4`).
2. **Retired `g_gw` Span Coalescing in `vka_tex_prepare()`**:
   - Collects all retired `g_gw` ranges (`w->fence && w->fence <= done`), sorts by `lo`, merges overlapping/adjacent ranges, and invokes `vka_mali_sync_from_gpu()` **once per merged span** instead of once per `g_gw` entry (`~169` times/frame).
