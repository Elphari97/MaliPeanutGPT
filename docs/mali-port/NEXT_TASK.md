# Next Task

1. **M9A Complete (`m9a-research`) — Awaiting Approval for M9B**:
   - Research, license verification, stall root-cause analysis, profiling plan, and architecture design are complete in [M9_BCN_RESEARCH.md](M9_BCN_RESEARCH.md), [M9_ARCHITECTURE.md](M9_ARCHITECTURE.md), and [M9_IMPLEMENTATION_PLAN.md](M9_IMPLEMENTATION_PLAN.md).
   - Next on approval: add `DM_VK_BC_PROF=1` counters to measure FC27's actual BCn workload, then implement **M9B (GPU BCn Compute Decoder)** behind `DM_VK_MALI_BC_DECODE` (defaulting to CPU until A/B validated).
2. **Protected Baseline (`M8B Final`, `0.6-m8b-final`, `87/87` profiles)**:
   - Validated on Xiaomi 15T Pro (`58.72 FPS` gameplay, `43.5` 1% low, `12.31 ms` GPU p50, `15.26 ms` GPU p95, `5.95 W`, `101.3 mJ/frame`, `41.7°C` peak, `0` crashes).
3. **Deferred**:
   - `M8B-0D2` pitch-edge lighting flicker (`DM_VK_NANSCAN=1`) and CPU affinity revalidation.
   - Future milestones (`M10` custom driver, `M11` BOTW) not yet started.
