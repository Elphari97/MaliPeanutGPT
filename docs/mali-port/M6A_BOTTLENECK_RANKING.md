# Milestone 6A — Bottleneck Ranking

Date: `2026-11-27`  
Session: `085949.log` (`28,826` frames, `1157.95 s`)

| Rank | Bottleneck | Measured Cost | Impact on Frame Pacing |
|---|---|---|---|
| **1** | **Uncached `HOST_COHERENT` (`0x7`) CPU<->Shadow `memcpy` bandwidth** (`1,000 GB` `to_gpu` + `310 GB` `from_gpu`) | `~45.5 MB/frame` (`~1.13 GB/s` sustained); `gw_sync` alone = `26.88 s` CPU on replay thread | Directly inflates `replay recording` (`p50 10.1 ms`, spikes `32–58.6 ms`) and `whole frame` (`p50 53.9 ms`). |
| **2** | **Unconditional `gw_up` re-uploads on `tgt 10` buffer textures** (`52,957` `gw_reup`, `151.5 GB` in top 4 `16384x34`/`16384x14` objects) | **`55.25 s`** (`50.1%` of `vka_tex_prepare()`) | Largest single contributor to `vka_tex_prepare()` (`110.3 s` total). |
| **3** | **`dirty_scan` overhead across live textures** (`288,151` `dirty_reup`) | **`28.03 s`** (`25.4%` of `vka_tex_prepare()`, + `5.75 s` `dirty_up`) | Adds ~`1 ms` per prepare on the replay thread every frame. |
| **4** | **Unconditional `vka_mali_sync_from_gpu()` on all retired `g_gw` ranges** (`1,090,171` `gw_syncs`) | **`26.88 s`** (`24.4%` of `vka_tex_prepare()`) + `1.09M` cache invalidations | Copies GPU-written SSBOs back to guest RAM even when CPU never reads them, and invalidates RO cache. |
| **5** | **Synchronous `copy_bt` (`mali_bc_dec`) `readback_wait`** (`3,538` waits) | **`10.25 s`** (`4.38 s` Match 1 Load, `5.82 s` Restart/Menu) | Stalls match loading and transitions; `0.0 ms` during steady-state match gameplay. |
| **6** | **Heavy-scene GPU execution (`p95`)** | `GPU p50 = 20.5 ms`, `p95 = 37.4 ms` (`15.4 ms` Docked vs `12.5 ms` Handheld in menu) | Exceeds `33.3 ms` 30 fps budget on `p95` complex scenes (amplified by 1-invocation subgroup rewrites). |
| **7** | **Uncached `ubo_desc` & `upload()` `vka_mali_sync_to_gpu` misses** | Part of `15.05M` misses / `1,000 GB` `to_gpu` | Redundant CPU->shadow copies of unchanged UBO/texture bytes. |
