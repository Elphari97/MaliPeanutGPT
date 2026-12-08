# FM-A — Motion Quality and Latency Audit

- **Date**: `2026-12-04`
- **Branch**: `operation-fidelity-fluidmotion` (branched from `fidelity-fg-x2-validated` `28ba2331`)
- **Audited Sources**:
  - `dm/peanuts/third_party/zerofg/src/df/df_context.cc` (`ReallyZero` / `DenseFlow`)
  - `dm/peanuts/third_party/zerofg/src/rc7/rc7_context.cc` (`Zero Light` / `Zero Full`)
  - `.mali-dev/tmp/ZeroFG/shaders/df/df_common.glsl`, `.mali-dev/tmp/ZeroFG/shaders/rc7/rc7_common.glsl`
  - `dm/gfx/vk_android/vka_present.c`, `vka_framegen.c`, `vka_zerofg.cpp`
- **Gate A Verdict**: **PASS**

---

## 1. ZeroFG Preset Architecture Comparison

| Property | `ReallyZero` (`Mode::kReallyZero`) | `Zero Light` (`Mode::kZero \| kZeroLight`) | `Zero Full` (`Mode::kZero`) |
|---|---|---|---|
| **Core Algorithm** | DIS inverse search (`8x8` patches / `4 px`, 2 Gauss-Newton steps, bidirectional) + coarse-to-fine pyramid (`24 px` floor) + `df_cam` (`±12 px` coarsest = `±380 px` @ `720p`) + `df_halo` VTF | Half-res `DenseFlow` (`kFlowLevel=1`, solved to `1/4` res) + RC7 coarse lattice (`step=8` @ `720p`) with **1 background surface**, 1 render pass, lattice mattes (no guided filter) | Half-res `DenseFlow` + full RC7 layered engine: **up to 6 homography surfaces** (`H[18]`), front-moving-object matte, guided filter mattes, screen/HUD layer, judge blending, Advanced VTF |
| **Motion Search & Precision** | `R16F` luma pyramid, `RGBA16F` fine flow, FP32 `FlowBuf`, 8-lane quad shuffle (`df_patch_q8` on Mali `subgroup=16`) | Half-res `DenseFlow` + simplified RC7 lattice | Half-res `DenseFlow` + full RC7 multi-surface + fine step |
| **Occlusion & Confidence** | `df_cut` scene-cut + `df_clist` doubt tiles + `df_halo` VTF trail fill; HUD hold (`6` pairs `< 0.01` luma) | `DenseFlow` + single-surface matte + judge | Forward/backward `rc7_cons` + `rc7_alpha` front matte + guided filter + `rc7_judge` fallback to dense base |
| **Arbitrary Phase (`ZFG_PHASE`)** | **Yes** (`df_final_phase`, `phase` in `(0, 1)`) | **Yes** (`rc7_render_phase`, `rc7_tile_phase`, `PH_A=pc.p.x, PH_B=1-pc.p.x`) | **Yes** (`rc7_render_phase`, `rc7_tile_phase`) |
| **Working VRAM (`720p`)** | `16.95 MB` | `30.87 MB` | `30.87 MB` |
| **FC27 `fg_gpu` (`720p`)** | `2.65–3.30 ms` | `5.33–6.07 ms` | `5.47–7.74 ms` |

---

## 2. Root Causes of Perceived Micro-Warp in FC27 (`30 -> 60 FPS`)

1. **Quarter-Res Base Flow vs Small Fast Objects (`30 FPS` Displacement)**:
   - `Zero Full` runs `DenseFlow` at `kFlowLevel=1` (`640x360` -> solved at `320x180`). A `10–16 px` football at `720p` is `2.5–4 px` at `1/4` res. At `30 FPS` (`33.3 ms` step), fast passes move the ball `15–25+ px` per frame, causing it to drop out of the patch/front-matte window and show ghosting/micro-warp.
2. **Fast Camera Pans (`ReallyZero` vs `Zero Full`)**:
   - Confirmed in F1C `PanHud` (`16 px` pan): `ReallyZero` falls back to frame `B` when cold/large-pan doubt triggers, producing a 1-frame repeat, whereas `Zero Full` fits global camera surfaces (`H[18]`).
3. **Unavoidable Algorithmic Lookahead (`33.3 ms` at `30 FPS`)**:
   - Bidirectional interpolation (`A, B -> phase`) must wait for frame `B` to complete before generating `phase`. Moving Base FPS to **`40 FPS` (`25.0 ms`)** or **`45 FPS` (`22.2 ms`)** directly cuts lookahead by `8.3–11.1 ms` AND reduces per-frame pixel displacement by `25–33%`.

---

## 3. End-to-End Latency & Overhead Audit

1. **Algorithmic Lookahead (Unavoidable for Bidirectional)**: `1` real-frame period (`33.3 ms` @ 30 FPS; `25.0 ms` @ 40 FPS; `22.2 ms` @ 45 FPS).
2. **GPU Compute Latency**: `2.65–7.74 ms` depending on preset.
3. **Avoidable Internal Blit (`Z.out` Format)**:
   - Currently `Z.out` in `vka_framegen.c` (`out_new`) is `VK_FORMAT_R8G8B8A8_UNORM`. Per ZeroFG `INTEGRATION.md:91-94`, any output format other than `VK_FORMAT_A2B10G10R10_UNORM_PACK32` causes ZeroFG to write into an internal `A2B10G10R10` image and execute an extra full-res `vkCmdBlitImage` to `Z.out`. Switching `Z.out` to `A2B10G10R10_UNORM_PACK32` (natively supported on Mali-G925 with `0x7dd83`) eliminates that extra blit pass.
4. **Avoidable CPU/Present Serialization**:
   - `present_one(&gi)` blocks on `vka_tl_wait(V.tl, it.fence)` (`DM_LSFG_GEN_PREWAIT=1`) before acquiring swapchain image `idx` and submitting `gi` + `it`. Pre-acquiring or separating `Z.out` blit overhead reduces scheduling tail latency.
5. **Guest Motion Vectors Research (`FM-C 4.5`)**:
   - **Classification**: **Not currently feasible / Game-specific**. In `dm/gfx/vk_android`, NVN replay only receives guest draw commands and anonymous render targets; FC27's Frostbite velocity/G-buffer targets are not tagged with standardized engine motion-vector semantics across builds/scenes.

---

## 4. Next Steps (FM-B -> FM-E)

1. **FM-B**: Implement **Custom Base / Target** (`30->60`, `40->60`, `45->60`, `50->60`) with timestamp-driven fractional temporal resampling (`2/3, 1/3` for `40->60`; `0.75, 0.50, 0.25` for `45->60`) and verified HLE `DM_FPS_LIMIT` support.
2. **FM-E**: Eliminate the extra `A2B10G10R10 -> RGBA8` output blit by using `A2B10G10R10_UNORM_PACK32` directly for `Z.out` + measure per-pass GPU timestamps.
