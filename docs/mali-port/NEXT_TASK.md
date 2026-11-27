# Next Task

Milestone 5E stability validation is complete on `mali-port-dev` (clean baseline APK: `peanut-mali-gpt-0100C49025D3E000-m5d-clean-ee86deb-debug.apk`, SHA-256: `85980D29B69C64EF55407A12CF1CA4CB77E40BA188BE4A6F4E6C11C368FF646A`). Proceed to **Milestone 6A — Performance Profiling**.

## Next Priorities (M6A Performance Profiling & Optimization)

1. **M6A Performance Profiling**:
   - Profile Copy Mode CPU copy hotspots (`bytes_to_gpu 1.0 TB` and `bytes_from_gpu 310 GB` over 28,826 frames in `085949.log`, `gw_sync`, `dirty_scan`, `readback_wait`).
   - Preserve Adreno/Turnip parity (`V.mali_staging == 0`).
2. **`HOST_CACHED` versus `HOST_COHERENT` benchmark**:
   - Benchmark `HOST_CACHED` (`memoryType 1: 0xb`) with explicit `vkInvalidateMappedMemoryRanges` / `vkFlushMappedMemoryRanges` against `HOST_COHERENT` (`memoryType 0: 0x7`) for `gw_sync` / CPU readback throughput.
3. **Targeted GPU-to-CPU synchronization**:
   - Restrict `vka_mali_sync_from_gpu()` to ranges actually read by CPU / `vka_tex_prepare()` rather than syncing all retired `g_gw` spans unconditionally.
4. **Dirty range scanning optimization**:
   - Reduce `dirty_scan` overhead on large `tgt 10` buffer textures (`serial 5204`, `5187–5189`).
5. **Visual tracking**:
   - Keep nighttime brightness flickering and daytime replay/cutscene flickering tracked until root-caused.
