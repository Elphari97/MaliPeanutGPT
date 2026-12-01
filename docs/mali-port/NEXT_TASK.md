# Next Task

1. **P2 — Limited Upstream Dynamic Resolution & Upscaler Audit**:
   - Inspect upstream `peanuts-native` / `nxnative` (`DM_NVN_GPU_TS=segment`, Dynamic Resolution 0–100%, Native upscaler vs FSR1/SGSR1) and document applicability to FC27 on Mali.
2. **P3 — M8B-2b Stage Writes Optimization**:
   - Profile `stage_writes` (`6.16–6.77 us/draw`) in `dm/gfx/vk_android/vka_draw.c` and implement correctness-preserving fast paths (dirty-state tracking, descriptor preparation reuse, redundant staging elimination) under an independent feature flag.
3. **P4 / P5 — CPU Affinity A/B & Remaining M8B Roadmap**:
   - Run controlled native `1.0x` CPU Affinity A/B (`Auto` vs `Balanced` / `Efficiency` / `Performance`), `M8B-3b..6b`, `M8B-0D2` (`DM_VK_NANSCAN=1`), and Gates G & K.
