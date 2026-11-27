# Next Task

**M6E — Operation Overdrive (Upload & Dirty Tracking Optimization)** is **VERIFIED (PASS)** on branch `m6e-overdrive` (`DM_VK_MALI_UPLOAD_OPT=0/1`, default `0`; `-64.6%` `bytes_to_gpu` vs FlowState baseline across 2 consecutive FC 27 matches with `0` `GROUP_ERROR_FATAL`).

## Decision Gate & Next Priorities

1. **M6E Approval**: Keep `DM_VK_MALI_UPLOAD_OPT=0` by default until explicitly approved to flip for `v0.3-Overdrive` preparation.
2. **M6F (Future — Do Not Start Without Approval)**:
   - Address `dirty_scan` overhead (`54.9 s` per `38.1k` prepares) and `vka_tex_prepare` (`gw_up` / `tgt 10`).
   - Mali architecture-aware optimization, Vulkan synchronization, and CSF-aware submission strategy.
3. **Preserve Invariants**:
   - Never overwrite `D:\MaliPeanutGPT-Releases\MaliPeanutGPT-v0.1-FirstKickoff.apk` or `MaliPeanutGPT-v0.2-FlowState.apk`.
   - Keep `V.mali_staging == 0` (Adreno/Turnip) untouched.
   - Keep deferred known issues (Manager Mode news scenes, lighting/cutscene issues, occasional startup banner black screen, LSFG, other games/GPUs) out of scope.
