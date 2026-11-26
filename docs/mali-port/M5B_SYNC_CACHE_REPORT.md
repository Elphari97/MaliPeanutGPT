# M5B.1 & M5B.2 — Shadow Sync Cache Capacity & Range Invalidation Report

- **M5B.1 Commit**: `3427f2c` (`mali-port(m5b.1): increase MALI_SYNC_CACHE_SIZE from 128 to 1024 entries`)
- **M5B.2 Commit**: `96276f4` (`mali-port(m5b.2): replace mid-frame global sync cache resets with range-based invalidation`)

## 1. M5B.1 Capacity Sweep Results (Host Simulation, 2500 Syncs/Frame)

| Unique Buffers | Mid-Frame Resets | `cap=128` Hit / Coll / MB | `cap=512` Hit / Coll / MB | `cap=1024` Hit / Coll / MB | `cap=2048` Hit / Coll / MB |
|---:|---:|---:|---:|---:|---:|
| 160 | 0 | 76.1% / 78.5% / 9.08 MB | 93.6% / 0.0% / 2.38 MB | 93.6% / 0.0% / 2.38 MB | 93.6% / 0.0% / 2.38 MB |
| 384 | 0 | 31.5% / 92.5% / 25.12 MB | 84.6% / 0.0% / 5.72 MB | 84.6% / 0.0% / 5.72 MB | 84.6% / 0.0% / 5.72 MB |
| 640 | 0 | 18.8% / 93.7% / 30.80 MB | 66.4% / 39.2% / 12.53 MB | **74.9% / 0.0% / 9.33 MB** | 74.9% / 0.0% / 9.33 MB |
| 640 | 6 (M4C behavior) | 15.7% / 57.5% / 31.85 MB | 23.8% / 0.5% / 28.86 MB | 23.8% / 0.0% / 28.85 MB | 23.8% / 0.0% / 28.85 MB |

- **Selected capacity**: **`1024` entries** (`24 KiB` total footprint). It eliminates capacity/set-associative collisions (`0.0%`) even at 640 active buffers per epoch, whereas `512` still suffers `39.2%` collisions at 640 buffers and `2048` (`48 KiB`) yields zero additional hit-rate gain.
- **Key insight**: Even at `1024` entries, 6 mid-frame `vka_mali_sync_reset()` calls drop hit rate from `74.9%` to `23.8%`, proving range-based invalidation (M5B.2) is equally critical.

## 2. M5B.2 `vka_mali_sync_reset()` Caller Audit & Range Invalidation

| Caller | Previous Behavior | M5B.2 Behavior | Reason |
|---|---|---|---|
| `vka_draw_sub_begin` (`vka_draw.c`) | Global epoch reset | **Kept global epoch reset** | Guest CPU may write any buffer between submissions |
| `vka_rp_ub_defer` (`vka_draw.c`) | Global epoch reset | **`vka_mali_sync_invalidate_range(dst, n)`** | Inline uniform update only modifies `[dst, dst+n)` |
| `vka_mali_sync_from_gpu` (`vka_mem.c`) | Global epoch reset | **`vka_mali_sync_invalidate_range(addr, size)`** | GPU-to-host sync only affects `[addr, addr+size)` |
| `unplace` (`vka_mem.c`) | No cache invalidation | **`vka_mali_sync_invalidate_range(s.lo, n)`** | Prevents stale cache hits on pool destruction / address reuse |

- **Virtual Pool Aliasing Safety**: Cache entries resolved outside direct `mali_mapped` segments are tagged `is_vpool = 1` and invalidated on any range invalidation.
- **Reversibility**: Controlled by live env switch `DM_VK_MALI_RANGE_INVAL` (default `1`, `0` falls back to global epoch reset).
- **Correctness Verification**: Passed 7/7 host simulation tests (CPU->GPU, GPU->CPU, GPU->CPU->newer CPU, partial overlap, multi-entry overlap, unplace/reuse, multi-thread/multi-frame).
