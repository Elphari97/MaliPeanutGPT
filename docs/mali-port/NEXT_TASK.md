# Next Task

Milestone 5D memory correctness, resource lifetime fixes, and deterministic selftests are implemented on `mali-port-dev`.

## Next Priorities

1. **On-device M5D validation (if APK build/test is requested)**:
   - Build debug APK (`-PnxGames=0100C49025D3E000`) and run `NXHOST_VK_SELFTEST=1` + EA SPORTS FC 27 smoke test on Xiaomi 15T Pro (`DM_VK_MALI_STAGING=1`) to confirm all 5 `m5d` selftest checks pass and verify whether startup `GROUP_ERROR_FATAL` or black flickering still occurs.
   - Preserve Adreno/Turnip parity (`V.mali_staging == 0`).
2. **Long-session stability**:
   - Validate extended matches and repeated menu/match transitions on Xiaomi 15T Pro without memory exhaustion, pool eviction hazards, or GPU faults.
   - Keep intermittent nighttime brightness flickering tracked until root-caused or explicitly accepted.
3. **`HOST_CACHED` versus `HOST_COHERENT` benchmark (Milestone 6)**:
   - Benchmark `HOST_CACHED` (`memoryType 1: 0xb`) with explicit `vkInvalidateMappedMemoryRanges` / `vkFlushMappedMemoryRanges` against `HOST_COHERENT` (`memoryType 0: 0x7`) for `gw_sync` / CPU readback throughput.
4. **Targeted GPU-to-CPU synchronization**:
   - Restrict `vka_mali_sync_from_gpu()` to ranges actually read by CPU / `vka_tex_prepare()` rather than syncing all retired `g_gw` spans unconditionally.
5. **Dirty range scanning optimization**:
   - Reduce `dirty_scan` (`1319.9 ms` per 1,800 prepares in `215559.log`) on large `tgt 10` buffer textures (`serial 5204`, `5187–5189`).
