# Next Task

1. **M9C — Operation Texture Compression (In Progress on `m9c-operation-texture-compression`)**:
   - **Baseline**: `v0.7-alias-testing` (`m9b4-gemini-rework`, `dev.nxnative.peanutmali.m7a.fullstack`, `153/153` profiles, SHA-256 `A193AD9D...`, Drive ID `1zsmoad4Z5F0egfI5EcZ3kKuW7L0jBzNI`).
   - **Active Phase**: **Gate 2 (`M9C-C`) Complete** (`m9c-c-astc4x4-validated` — standalone ASTC 4x4 GPU compute encoder verified 20/20 on Xiaomi 15T Pro, `fails=0`, `0` invalid blocks, `hwDiff <= 1`).
   - **Next Gate**: **Gate 3 (`M9C-D`)** — integrate optional ASTC 4x4 transcoding into `vka_tex.c` behind `DM_VK_MALI_TEX_OUTPUT=1` (preserving default `0 = Uncompressed/Legacy` and `BCn Decoder` / `BCn Alias` independence) when authorized.
2. **Protected Baseline (`M8B Final`, `0.6-m8b-final`, `87/87` profiles)**:
   - Validated on Xiaomi 15T Pro (`58.72 FPS` gameplay, `43.5` 1% low, `12.31 ms` GPU p50, `15.26 ms` GPU p95, `5.95 W`, `101.3 mJ/frame`, `41.7°C` peak, `0` crashes).
3. **Deferred**:
   - `M8B-0D2` pitch-edge lighting flicker (`DM_VK_NANSCAN=1`) and CPU affinity revalidation.
   - Future milestones (`M10` custom driver, `M11` BOTW) not yet started.
