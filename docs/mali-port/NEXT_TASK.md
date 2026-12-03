# Next Task

1. **M9C — Operation Texture Compression (In Progress on `m9c-operation-texture-compression`)**:
   - **Baseline**: `v0.7-alias-testing` (`m9b4-gemini-rework`, `dev.nxnative.peanutmali.m7a.fullstack`, `153/153` profiles, SHA-256 `A193AD9D...`, Drive ID `1zsmoad4Z5F0egfI5EcZ3kKuW7L0jBzNI`).
   - **Active Phase**: **M9C-D+ Extended ASTC 4x4 Validation Complete** (`m9c-d-extended-validated` — `-358 MiB` process RAM, `-266.9 MB` BCn VRAM, neutral `58.59 FPS`, 3 ASTC view/`copy_t2t` `[RED]` edge cases identified).
   - **Closed Phase: M9C-D++ (`m9c-dpp-validated`)**:
     - Fixed ASTC view format selection (`view_of()`), GPU-preserving `vka_tex_demote_astc_locked()` (`vka_astc_gpu_decode_2d`), `copy_t2t` src+dst demote, `copy_bt` & `bc_sync_flush_locked` fallback demotes, `g_img_bytes` / `astc_prof` accounting, and `inline_reg[64]` zero-init in `mali_bc_alias_ordered_locked()`.
     - Verified on Xiaomi 15T Pro (`0.8-m9c-dpp-test`, `BD454A87...`, `153/153`): Alias `gpu`/`cpu`/`auto`/`off` all **7/7 PASS**, ASTC **21/21 PASS** (`fails=0`), FC27 full match (`670.4s`, `TEX_OUTPUT=1`, `1.0x`, `GPU BCn`, `Alias OFF`, unplugged): `58.48 FPS`, `5.65 W`, `35.3->39.6°C`, `dem=4`, `saved=248.48MB`, **0 ASTC `[RED]`s**, `0` crashes; `DM_VK_MALI_TEX_OUTPUT=0` remains default.
   - **Next Priority**: **M11 — Operation Hyrule** (BOTW rendering correctness and shared backend fixes). Do not begin M11 until authorized; `M9C-E..K` remain deferred.
2. **Protected Baseline (`M8B Final`, `0.6-m8b-final`, `87/87` profiles)**:
   - Validated on Xiaomi 15T Pro (`58.72 FPS` gameplay, `43.5` 1% low, `12.31 ms` GPU p50, `15.26 ms` GPU p95, `5.95 W`, `101.3 mJ/frame`, `41.7°C` peak, `0` crashes).
3. **Deferred**:
   - `M8B-0D2` pitch-edge lighting flicker (`DM_VK_NANSCAN=1`) and CPU affinity revalidation.
   - Future milestones (`M10` custom driver, `M11` BOTW) not yet started.
