# Next Task

1. **Device Diagnostic Baseline (`0.6-m8b-diag1`)** (once Xiaomi 15T Pro cools `< 38°C`, off-charger / wireless ADB for power):
   - Verify `PowerMonitor` Watt overlay (`Compact` & `Detailed`) and CSV log accuracy while discharging.
   - Run FC27 at `1.0x`, `0.75x`, `0.5x` and inspect `[vk] res-diag:` to confirm whether `g_rs_deny` / `RS_WHY_STORAGE` / `RS_WHY_FETCH_MIX` blocks scaling.
   - Benchmark `Auto` vs `Performance` / `Balanced` / `Efficiency` CPU affinity (`M8B-0C`).
   - Capture a pitch-edge lighting flicker test with `DM_VK_NANSCAN=1` (`M8B-0D`).
2. **Proceed to `M8B-1` .. `M8B-6`** (one commit per optimization):
   - `M8B-1`: `vka_tex_prepare()` fast path (`5.4 ms/frame`).
   - `M8B-2`: Descriptor & draw path optimization (`16.51 us/draw`).
   - `M8B-3..6`: Barrier deduplication, Mali TBDR pass consolidation, submission batching, frame pacing.
