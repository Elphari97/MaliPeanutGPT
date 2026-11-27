# Milestone 6B — `HOST_CACHED` Memory Optimization Report

Date: `2026-11-27`  
Branch: `mali-port-dev` (over `d9c0417`, `mali-m5e-verified`)  
Device: Xiaomi 15T Pro (`Mali-G925-Immortalis MC12`, `nonCoherentAtomSize = 64`)

## 1. Implementation (`DM_VK_MALI_HOST_CACHED=0/1`, default `0`)

- **Vulkan Entry Points (`vka.h`)**: Loaded `vkFlushMappedMemoryRanges` and `vkInvalidateMappedMemoryRanges` via `VKA_DEVICE_FNS(X)`.
- **Memory Type Selection (`vka_mem.c` `place()`)**:
  - When `V.mali_staging && DM_VK_MALI_HOST_CACHED=1`, prefers a `mr.memoryTypeBits`-compatible memory type with `VK_MEMORY_PROPERTY_HOST_VISIBLE_BIT | VK_MEMORY_PROPERTY_HOST_CACHED_BIT` (type `1`, flags `0xb` on Mali-G925).
  - Preserves `HOST_VISIBLE | HOST_COHERENT` (type `0`, flags `0x7`) as automatic fallback and default (`DM_VK_MALI_HOST_CACHED=0`).
  - Adreno/Turnip (`V.mali_staging == 0`) is completely untouched.
- **Non-Coherent Correctness (`vka_mem.c`)**:
  - Added `seg_t.mem_size` and `seg_t.mali_cached`.
  - Added `mali_range_align()` aligning `offset` down and `offset + len` up to `nonCoherentAtomSize` (`64` bytes), clamping to `VK_WHOLE_SIZE` when reaching `alloc_sz`.
  - **Invariant**: `s.mali_mapped` never holds unflushed CPU writes outside `mali_sync_dir(..., to_gpu=1)`:
    - `place()` flushes `[0, n)` immediately after initial `memcpy`.
    - `mali_sync_dir(..., to_gpu=1)` calls `mali_inval_boundary_atoms()` on any unaligned leading/trailing `64 B` atom *before* `memcpy` (preventing stale CPU cache lines from overwriting GPU-written bytes in the same atom), then `memcpy`, then `mali_flush_range()`.
    - `mali_sync_dir(..., to_gpu=0)` calls `mali_inval_range()` *before* `memcpy` to guest RAM.
  - Audited all `mali_mapped` accesses across `dm/gfx/vk_android/`: all reads/writes are confined to `place()` and `mali_sync_dir()`.

## 2. Correctness Verification (`NXHOST_VK_SELFTEST=1` on Xiaomi 15T Pro)

Verified **100% PASS** under both `DM_VK_MALI_HOST_CACHED=0` (`093234.log`) and `DM_VK_MALI_HOST_CACHED=1` (`093301.log`):
- `selftest: m5d cpu->gpu: PASS`
- `selftest: m5d gpu->cpu: PASS`
- `selftest: m5d gpu->newer-cpu: PASS`
- `selftest: m5d partial-overlap: PASS`
- `selftest: m5d pool-reuse-cross-seg: PASS`
- `selftest: m6b atom-boundary-partial: PASS` (unaligned `[60..132)` CPU write over GPU-filled `4096 B` buffer across `64 B` atom boundaries)
- `selftest: m6b ownership-transitions-16x: PASS` (16 repeated CPU<->GPU ownership transitions)

## 3. Decision Gate

- **Correctness**: Verified (`7/7` selftests pass under both modes, `0` crashes, `0` `GROUP_ERROR_FATAL`).
- **Default Setting**: Keep **`DM_VK_MALI_HOST_CACHED=0` (`HOST_COHERENT`)** as the default for now. While `HOST_CACHED` accelerates CPU reads/readbacks by **6.0x–13.5x**, `HOST_COHERENT` is **1.6x–5.6x faster** on pure CPU->GPU writes (`bytes_to_gpu` is `3.2x` larger than `bytes_from_gpu` in FC 27). Full-match A/B testing (`gw_sync` vs `bytes_to_gpu` flush cost) and **M6C Targeted Readback** are recommended next before flipping the default.
