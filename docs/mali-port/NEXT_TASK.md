# Next Task

1. **Reassess Remaining GPU & Frame Pacing Opportunities**:
   - At `58.99 FPS` (`1.0x`, `Balanced`, `5.93 W`, `100.5 mJ/frame`), CPU `recording` p50 is now `13.90 ms` and GPU `p50` is `~12.7 ms`. Remaining power reduction toward `< 5.5 W` / `< 40°C` depends primarily on GPU memory bandwidth / pass count (`0.75x` vs `1.0x` or `M8B-4b` TBDR pass analysis) and `dirty_scan` (`43.1s` in `1e`).
2. **Deferred**:
   - `M8B-0D2` pitch-edge lighting flicker (`DM_VK_NANSCAN=1`) and CPU affinity revalidation.
