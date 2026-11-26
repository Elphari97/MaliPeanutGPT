# Next Task

Milestone 5C playable alpha checkpoint is finalized on `mali-port-dev` (clean APK: `peanut-mali-gpt-0100C49025D3E000-m5c-verified-73a77b1-dirty-debug.apk`, SHA-256: `0781AA3328E571221FC88ADDD10C5A80A6267EF2524BA046A5FEF173200BAC88`).

## Next Priorities

1. **Memory correctness and resource lifetime validation**:
   - Audit shadow segment unplacement/retirement, virtual/sparse pool lifetimes, and remaining causes of startup black flickering and earlier Mali `GROUP_ERROR_FATAL (0xb0002c2)`.
   - Preserve Adreno/Turnip parity (`V.mali_staging == 0`).
2. **Long-session stability**:
   - Validate extended matches and repeated menu/match transitions on Xiaomi 15T Pro without memory exhaustion, pool eviction hazards, or GPU faults.
   - Keep intermittent nighttime brightness flickering tracked until root-caused or explicitly accepted.
3. **`HOST_CACHED` versus `HOST_COHERENT` benchmark**:
   - Benchmark `HOST_CACHED` (`memoryType 1: 0xb`) with explicit `vkInvalidateMappedMemoryRanges` / `vkFlushMappedMemoryRanges` against `HOST_COHERENT` (`memoryType 0: 0x7`) for `gw_sync` / CPU readback throughput.
4. **Targeted GPU-to-CPU synchronization**:
   - Restrict `vka_mali_sync_from_gpu()` to ranges actually read by CPU / `vka_tex_prepare()` rather than syncing all retired `g_gw` spans unconditionally.
5. **Dirty range scanning optimization**:
   - Reduce `dirty_scan` (`1319.9 ms` per 1,800 prepares in `215559.log`) on large `tgt 10` buffer textures (`serial 5204`, `5187–5189`).
