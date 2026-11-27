# Milestone 6A — Synchronization Hotspots

Date: `2026-11-27`  
Source: `0100C49025D3E000-20261127-085949.log` (`28,826` frames, `29,100` `vka_tex_prepare()` calls)

## 1. CPU-to-GPU Synchronization (`bytes_to_gpu = 1,000,014.69 MB`)

- **Interval Sync Cache (`vka_mali_sync_ro`)**:
  - `70,805,581` hits / `15,050,400` misses (**82.5% hit rate**), `0` collisions, `29,239` resets (1 per submission), `1,090,322` range invalidations (`99.986%` triggered by `vka_mali_sync_from_gpu`).
  - Despite 82.5% hit rate, **15.05M misses** still copied **`~1.0 TB`** (~`34.7 MB/frame`, `~69.7 KB/miss` average).
- **Primary CPU->GPU Call Sites** (via `vka_tex_gw_sync_cpu_to_gpu()`):
  1. `ubo_desc()` (`vka_draw.c:1051`) — **uncached `vka_mali_sync_to_gpu`** on every UBO bind (no Interval Sync Cache).
  2. `upload()` / `upload_rows_tracked()` / `upload_bands_tracked()` (`vka_tex.c:1218, 1251, 2516`) — **uncached `vka_mali_sync_to_gpu`** on every texture upload / re-upload (`52,957 gw_reup` + `288,151 dirty_reup`).
  3. `ssbo_desc()` (`vka_draw.c:1324`) — cached `vka_mali_sync_ro`, invalidated on `g_gw` readbacks (`1.09M` invalidations).
  4. `vin_bind()` (`vka_draw.c:2144`) — cached `vka_mali_sync_ro` for vertex streams.
  5. `draw_indexed` / `inst_ib()` (`vka_draw.c:2341, 3224, 3232`) — cached `vka_mali_sync_ro` for index buffers.
  6. `vka_tbuf_view()` & `vka_tbuf_refresh()` (`vka_tbuf.c:53, 175`) — buffer-texture syncs.
  7. `buf_copy()` & `copy_bt()` (`vka_exec.c:937, 1313`) — transfer source syncs.
  8. `mdi_ranges()` / `draw_indirect` / `dispatch_indirect` (`vka_draw.c:2655, 3199, 3237, 3638`) — small uncached indirect arg syncs.

## 2. GPU-to-CPU Synchronization & Texture Prepare (`bytes_from_gpu = 309,811.74 MB`)

`M5C texprof (29,100 prepares)` total = **`110,298.3 ms` (`110.3 s`, ~3.79 ms/prepare)**:
1. **`gw_up` (`55,248.9 ms`, 50.1% of prepare)**: Re-uploading `52,957` textures after GPU writes (`g_gw`).
2. **`dirty_scan` (`28,025.9 ms`, 25.4% of prepare)**: Scanning dirty-tracked images (`288,151` re-uploads, `dirty_up 5,748.0 ms`).
3. **`gw_sync` (`26,884.8 ms`, 24.4% of prepare)**: `1,090,171` `vka_mali_sync_from_gpu()` calls copying **`309,811.74 MB`** out of uncached `HOST_COHERENT` shadow memory (`~11.5 GB/s` effective? Note: `26.88 s` includes `vka_tex_prepare` `gw_sync` only; `copy_bt` readback `bytes_from_gpu` is outside `gw_sync` timer).
4. **`readback_wait` (`10,247.9 ms` across `3,538` calls)**: Concentrated 100% in Match 1 Load (`4,381.2 ms`) and Restart/Menu (`5,816.9 ms`) for `copy_bt` (`mali_bc_dec`) `GW_OPAQUE` readbacks.

## 3. Top Resource Categories (`M5C texprof` Top 4)

All 4 top consumers are **`tgt 10` (`NVN_TEXTURE_TARGET_BUFFER`, `fmt 0x2e`)** buffer textures re-uploaded via `gw_up`:
1. `serial 18474` (`16384x34`, `gw 8966`): **`75,479.89 MB`** (Match 2)
2. `serial 4148` (`16384x34`, `gw 3945`): **`33,210.81 MB`** (Match 1)
3. `serial 18612` (`16384x14`, `gw 8966`): **`29,721.76 MB`** (Match 2)
4. `serial 4366` (`16384x14`, `gw 3946`): **`13,080.76 MB`** (Match 1)
- Combined, just these 4 buffer-texture objects drove **`151,493.22 MB` (`151.5 GB`)** of `gw_up` traffic.
