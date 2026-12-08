# Operation Fidelity — True Super Resolution Known Issues

1. **`0.5x` (`640x360`) Base Detail Limit**:
   - Spatial Super Resolution (`FSR 1`, `SGSR 1`) visibly sharpens edges over bilinear (`OFF`), but cannot hallucinate missing fine detail at `0.5x` (`640x360`). `0.75x` (`960x540`) provides a much stronger quality/performance balance.
2. **Baked 2D HUD**:
   - FC27's 2D HUD, radar, and scoreboard are rendered into the guest color target before `vka_present.c`, so `DM_RES_SCALE < 1.0` scales them together with 3D geometry.
3. **Smoke Tests Deferred**:
   - BOTW and Stray smoke tests were not re-run on `0.10-fidelity-superresolution` (previously validated on `fidelity-fg-x2-validated` `28ba2331`).
4. **Track B (Temporal) & Track C (NPU)**:
   - Temporal GPU upscalers (`FSR 3.1`, `Arm ASR`, `SGSR 2`) remain blocked on FC27 due to missing guest MV/depth/jitter; MediaTek NPU 890 (`LiteRT + NeuroPilot + QuickSRNet`) remains a separate future PoC.
