# Next Task

**M6F — Operation Overdrive: Mali Architecture-Aware Optimization** is complete on branch `m6f-overdrive` with `DM_VK_MALI_ARCH_OPT=0` default (`vka_exec.c`, `vka_mem.c`, `vka.h`, `vka_selftest.c`).

## Decision Gate & Next Priorities

1. **Preserve Experimental Defaults**: Keep `DM_VK_MALI_UPLOAD_OPT=0` and `DM_VK_MALI_ARCH_OPT=0` by default until explicitly approved to flip for a future `v0.3-Overdrive` release.
2. **Future CPU Recording Optimization (Pending Approval)**:
   - Draw path (`27.38 us/draw`, `11.20 ms/frame`, `71%` of recording) — specifically descriptor set walking/writes (`14.29 us/draw`) and vertex buffer/dynamic state binding (`7.89 us/draw`) — remains the #1 CPU bottleneck.
3. **Preserve Invariants**:
   - Never overwrite `D:\MaliPeanutGPT-Releases\MaliPeanutGPT-v0.1-FirstKickoff.apk`, `MaliPeanutGPT-v0.2-FlowState.apk`, `D:\MaliPeanutGPT-Backups\FlowState-c345669\`, or `D:\MaliPeanutGPT-Backups\M6E-28a81d1\`.
   - Keep `V.mali_staging == 0` (Adreno/Turnip) untouched.
   - Keep deferred known issues out of scope.
