# Next Task

1. **M11 — Operation Hyrule (`m11-operation-hyrule`, checkpoint `m11b-bcrt-validated`)**:
   - **Completed**:
     - **M11A — Diagnostic Baseline**: Captured BOTW (`01007EF00011E000`) and Stray (`010075101EF84000`) baselines (`M11A_BASELINE_REPORT.md`).
     - **M11B — BCn Render Target Correctness (`m11b-bcrt-validated`)**: Fixed `bcrt_attach()` / `bcrt_flush()` on Mali (`addr_fail` `4 -> 0`, GPU BCn decode `sh->img -> im->img` + ASTC/uncompressed upload); Step 0 proved `DM_VK_MALI_BC_DECODE=0` vs `1` is visually identical and `0` `tid == 0` placeholders occurred; FC27 passed short regression (`58.4–60.1 fps`, full-match validation pending); BOTW remains dark silhouettes ([M11B_BCRT_REPORT.md](M11B_BCRT_REPORT.md)).
   - **Next Milestone**: **M11R — External Mali Architecture Research** (investigate `BOTWRecompAndroid` and `TOTKDroid`) before proceeding with **M11C**.
   - **Preserved BOTW Candidates for M11C**:
     1. Deferred texture binding and handle resolution (`nvnCommandBufferBindTexturesDeferred`, non-zero `tid`s referencing stale/incorrect resources).
     2. G-buffer, `format 0x25`, render-target coherence, and deferred-lighting composite passes.
2. **Closed Checkpoint: M9C-D++ (`m9c-dpp-validated`, `dbca7b24` on `m9c-operation-texture-compression`)**:
   - Verified on Xiaomi 15T Pro (`0.8-m9c-dpp-test`, `BD454A87...`, `153/153`): Alias `gpu`/`cpu`/`auto`/`off` all **7/7 PASS**, ASTC **21/21 PASS**, FC27 full match (`670.4s`, `TEX_OUTPUT=1`): `58.48 FPS`, `5.65 W`, `35.3->39.6°C`, `dem=4`, `saved=248.48MB`, **0 ASTC `[RED]`s**, `0` crashes; `DM_VK_MALI_TEX_OUTPUT=0` remains default.
2. **Protected Baseline (`M8B Final`, `0.6-m8b-final`, `87/87` profiles)**:
   - Validated on Xiaomi 15T Pro (`58.72 FPS` gameplay, `43.5` 1% low, `12.31 ms` GPU p50, `15.26 ms` GPU p95, `5.95 W`, `101.3 mJ/frame`, `41.7°C` peak, `0` crashes).
3. **Deferred**:
   - `M8B-0D2` pitch-edge lighting flicker (`DM_VK_NANSCAN=1`) and CPU affinity revalidation.
   - Future milestones (`M10` custom driver, `M11` BOTW) not yet started.
