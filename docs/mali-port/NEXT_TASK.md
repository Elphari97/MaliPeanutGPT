# Next Task

1. **P4 — CPU Affinity Optimization (`0.6-m8b-2b` at Native `1.0x`)**:
   - Benchmark `Auto` vs `Balanced` (`cpu0..6`, excluding prime core) vs `Efficiency` vs `Performance` at native `1.0x` while unplugged (measuring FPS, 1% low, frame pacing, Watt, mJ/frame, and temperature).
2. **P5 — Remaining M8B Roadmap (`M8B-3b..7`, `M8B-0D2`, Gates G & K)**:
   - Measure barrier deduplication (`M8B-3b`), Mali TBDR pass consolidation (`M8B-4b`), submission/frame pacing (`M8B-5b/6b`), pitch-edge lighting flicker (`DM_VK_NANSCAN=1`), Manager Mode, and Pause/Resume.
