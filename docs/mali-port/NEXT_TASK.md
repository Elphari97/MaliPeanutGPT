# Next Task

1. **M9C — Operation Texture Compression (In Progress on `m9c-operation-texture-compression`)**:
   - **Baseline**: `v0.7-alias-testing` (`m9b4-gemini-rework`, `dev.nxnative.peanutmali.m7a.fullstack`, `153/153` profiles, SHA-256 `A193AD9D...`, Drive ID `1zsmoad4Z5F0egfI5EcZ3kKuW7L0jBzNI`).
   - **Active Phase**: **M9C-D+ Extended ASTC 4x4 Validation Complete** (`m9c-d-extended-validated` — `-358 MiB` process RAM, `-266.9 MB` BCn VRAM, neutral `58.59 FPS`, 3 ASTC view/`copy_t2t` `[RED]` edge cases identified).
   - **Next Gate**: Address the 3 ASTC view/`copy_t2t` edge cases and evaluate sparse-pool ASTC or `6x6`/`8x8` (`M9C-E..I`) upon user authorization. Keep `DM_VK_MALI_TEX_OUTPUT=0` default.
2. **Protected Baseline (`M8B Final`, `0.6-m8b-final`, `87/87` profiles)**:
   - Validated on Xiaomi 15T Pro (`58.72 FPS` gameplay, `43.5` 1% low, `12.31 ms` GPU p50, `15.26 ms` GPU p95, `5.95 W`, `101.3 mJ/frame`, `41.7°C` peak, `0` crashes).
3. **Deferred**:
   - `M8B-0D2` pitch-edge lighting flicker (`DM_VK_NANSCAN=1`) and CPU affinity revalidation.
   - Future milestones (`M10` custom driver, `M11` BOTW) not yet started.
