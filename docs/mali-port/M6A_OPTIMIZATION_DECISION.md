# Milestone 6A — Optimization Assessment & Decision

Date: `2026-11-27`

## 1. Candidate Optimization Assessment

| Candidate | Expected Benefit | Implementation Risk | Verdict |
|---|---|---|---|
| **`HOST_CACHED` (`memoryType 1: 0xb`) + explicit `vkFlushMappedMemoryRanges` / `vkInvalidateMappedMemoryRanges`** | **High**: `gw_sync` (`26.88 s`) and CPU `memcpy` readback/scan throughput on Dimensity 9400+ L1/L2/L3 cache vs uncached `HOST_COHERENT` (`0x7`). | **Low–Medium**: Requires strict flush before GPU submit and invalidate before CPU read; completely reversible via `DM_VK_MALI_HOST_CACHED` gate. | **RECOMMENDED NEXT (M6B)** |
| **Targeted GPU->CPU readback** (sync `vka_mali_sync_from_gpu` only when CPU/texture/readback actually reads the range, instead of all retired `g_gw`) | **High**: Cuts `309.8 GB` `bytes_from_gpu`, `26.88 s` `gw_sync`, and `1.09M` RO-cache invalidations. | **Medium**: Must ensure no guest CPU read or `vka_tex_prepare()` upload reads stale guest RAM (depends on `nvnSyncWait` / `copy_bt` / texture overlap checks). | **RECOMMENDED (M6C)** |
| **Reduced CPU->GPU copying** (dirty/hash or UBO staging deduplication, avoid redundant `upload()` shadow syncs) | **Medium–High**: Reduces `1,000 GB` `bytes_to_gpu` (`36–39 MB/f`). | **Medium**: Must preserve M5D partial-overlap & newer-CPU semantics. | **M6C / M6D** |
| **Improved dirty tracking / `tgt 10` `gw_up` reduction** (`55.25 s` `gw_up` + `28.03 s` `dirty_scan`) | **High**: Targets `83.3 s` (`75.5%` of `vka_tex_prepare()`). Note `tgt 10` `tbuf` `gw_up` is already bypassed when `vka_tbuf` binds directly, unless `tbuf` falls back to 2D image copy. | **Medium**: Requires careful `vka_tbuf` / `vka_tex` interaction audit. | **M6C / M6D** |
| **GPU BCn decoding (compute shader)** | **Low–Medium** for steady-state match (`mali_bc_dec` readback waits only occur `10.25 s` during match loads). | **High**: Complex compute pipelines & format edge cases. | **Defer** |
| **BC-to-ASTC transcoding** | **Low** for Mali-G925 steady-state frame time; mainly saves VRAM (`1.6 GB` images well within `11 GB`). | **High**: Quality/artifact risk & heavy transcoding complexity. | **Defer** |
| **`AHardwareBuffer` zero-copy** | **Low/Uncertain**: Probe in M2 showed `AHB` allocates its own gralloc buffer rather than importing existing guest `mmap` pools. | **Very High**: Major memory backend rewrite, violates M5D/M6 stability focus. | **Reject / Not Planned** |

## 2. Recommended Next Implementation Milestone: **M6B — `HOST_CACHED` Shadow Memory Benchmark & Validation**

- **Why first**: Lowest implementation risk, strictly capability-gated and reversible (`DM_VK_MALI_HOST_CACHED=1`), directly accelerates **Rank #1** (`1.31 TB` cumulative uncached `HOST_COHERENT` traffic and `26.88 s` `gw_sync`) without altering `g_gw` or texture invalidation semantics.
- **Validation plan**: Run M5D selftests (`NXHOST_VK_SELFTEST=1`) + A/B benchmark on EA SPORTS FC 27 (`0100C49025D3E000`) comparing `HOST_CACHED` vs `HOST_COHERENT` on `gw_sync`, `bytes_to_gpu`, `bytes_from_gpu`, `replay recording`, and `whole frame` p50/p95.
