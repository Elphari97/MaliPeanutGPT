# Operation Fidelity Phase 1 — Known Issues & Limitations (`Fixed x2`)

- **Date**: `2026-12-04`
- **Checkpoint**: `fidelity-fg-x2-validated`

1. **Perceived Smoothness & Latency vs Native 60 FPS**:
   - Bidirectional interpolation requires waiting for the next real frame (`~33.3 ms` at 30 FPS) plus FG compute (`~2.7–7.7 ms`), adding ~33–50 ms estimated display latency.
   - Fast camera pans and ball motion at 30 FPS base have larger inter-frame displacement than 60 FPS native; `ZeroFG x2` cannot match native 60 FPS responsiveness or artifact-free clarity.
2. **Validation Duration**:
   - Gate D/E/G FC27 runs on `0.9-fidelity-zerofg` were ~3 minutes (~2,877–3,394 frames) per configuration rather than 2 full 10-minute matches, per user time constraint.
3. **Deferred Unified FG Modes (Disabled / Not Yet Implemented)**:
   - `Custom Base / Target` (including `40->60` and `45->60` fractional temporal resampling, and `20->60`, `30->90/120`, `60->120`), `Auto Target`, and `ZeroFG x3 / x4` are deferred to Phase 1.2–1.4.
   - `24 / 25 / 50 FPS` Base FPS limits are unsupported in `FrameRateCaps.rateBit()` / `hle_fpslock.c`.
4. **LSFG on ARM Mali Stock (`r49p1`)**:
   - Preserved upstream, disabled in UI when `!nullDescriptor` (`VK_EXT_robustness2` absent on Mali stock).
