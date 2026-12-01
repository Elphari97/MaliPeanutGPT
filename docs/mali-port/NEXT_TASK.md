# Next Task

**M7C Release Stabilization (`v0.5-preview-rc1`)** and **M8A Operation Deep Scan** are complete on branch `m7a-upstream-019-fullstack`.

## 1. Pending On-Device Extended Verification (Gates F, G, H, K) on `v0.5-preview-rc1`

1. **Gate F**: Launch FC27 on `Peanut Mali v0.5 RC` (without `env.txt`, verify `mali-config` = `M6G`) and play **2 consecutive Kick Off matches** at 60 FPS.
2. **Gate G**: Test **Manager Mode** gameplay, menus, and transitions.
3. **Gate H**: Measure sustained device temperature and battery drain (`dumpsys battery` delta + ADPF `headroom`).
4. **Gate K**: Test **Prepare Pause/Resume** / interruption recovery on a game pack.

## 2. M8B — Targeted Stutter & Power Optimization

Proceed to **M8B** using `docs/mali-port/M8A_DEEP_SCAN_REPORT.md`:
1. Reduce `vka_tex_prepare()` per-frame CPU cost (`5.5–6.8 ms/frame`).
2. Optimize `draw path` descriptor set writes & VB/driver-segment state tracking (`11.67 us/draw`).
3. Investigate Mali TBDR render-pass/barrier coalescing (`39 passes`, `71 barriers`, `GPU p95 16.83 ms`).
