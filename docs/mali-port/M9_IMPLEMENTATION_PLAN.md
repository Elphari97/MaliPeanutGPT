# M9 — Operation Texture: Implementation & Validation Plan

**Baseline**: `m8b-final` (`e4ae538e`, `58.72 FPS` gameplay, `5.95 W`, `101.3 mJ/frame`, `87/87` profiles).  
**Rule**: Execute one sub-milestone at a time; never break M8B Final or Adreno/Turnip compatibility.

---

## Phase M9A — Research, Profiling Instrumentation & Architecture (Current)
- **Status**: Research & architecture complete (`M9_BCN_RESEARCH.md`, `M9_ARCHITECTURE.md`, `M9_IMPLEMENTATION_PLAN.md`).
- **Immediate pre-M9B step**: Add `DM_VK_BC_PROF=1` aggregated counters to `vka_tex.c` / `vka_bc_dec.cpp` and measure FC27's actual BCn workload on Xiaomi 15T Pro before tuning thresholds.

## Phase M9B — GPU BCn Decoder (Uncompressed Output)
1. **SPIR-V Shader Integration**:
   - Import MIT-licensed `s3tc.comp`, `rgtc.comp`, `bc6.comp`, `bc7.comp` (+ `bitextract.h`, `rgtc.h`) from `leegao/bcn_layer` (preserving Granite MIT license headers).
   - Compile offline with `glslc` into `dm/gfx/vk_android/bcn_spv/*_spv.h` C arrays.
2. **Compute Pipeline Module (`vka_bc_gpu.c/.h`)**:
   - Initialize 4 compute pipelines (`s3tc`, `rgtc`, `bc6`, `bc7`), descriptor set layout (`STORAGE_BUFFER` in, `STORAGE_BUFFER` out), and 40-byte push constants.
   - Use `vka_scratch` for input BCn blocks and decoded output; emit `COMPUTE -> TRANSFER` barrier before `vkCmdCopyBufferToImage`.
3. **Narrow `vka_tex.c` & `vka_exec.c` Hooks**:
   - Gate behind `DM_VK_MALI_BC_DECODE` (`0=CPU` default initially, `1=GPU`, `2=Auto`).
   - Hook `upload_()`, `upload_sparse_parts()`, `copy_bt()` (`to_tex`), and `mali_bc_alias_sync_locked()` (eliminating synchronous `vcap_cb_run()`).
   - Add `DM_VK_MALI_BC_FMT_EXACT=1` option for `R8_UNORM/SNORM` (BC4), `R8G8_UNORM/SNORM` (BC5), `R8G8B8A8_SNORM` (BC4/5 fallback).
4. **Validation**:
   - Unit tests for format mapping & dispatch math; device A/B on FC27 (`CPU` vs `GPU`) measuring FPS, 1% low, GPU busy, CPU recording, power (`W`), `mJ/frame`, and visual correctness (alpha, sRGB, normal maps, HDR).

## Phase M9C — Optional ASTC Transcoding
1. **Feasibility & Scope**:
   - Evaluate `BOTWRecompAndroid/bc1_astc.c` (lossless CPU BC1 -> ASTC 4x4) and `leegao/bcn_layer` `astc_encoder.slang` (GPU BCn -> ASTC 4x4) for **eligible sampled-only** textures (`BC1/2/3/7` UNORM/SRGB).
   - Evaluate ASTC 6x6 / 8x8 feasibility (note: `bcn_layer` only implements 4x4; 6x6/8x8 would require a custom encoder and higher quality loss).
2. **Validation**:
   - Measure texture memory reduction, bandwidth, PSNR/visual quality, and transcode GPU cost vs M9B uncompressed.

## Phase M9D — Hybrid Decoder & Generation-Aware Cache
1. **Band-Level BCn Updates**:
   - Enable `upload_bands_tracked()` / `vka_tex_write_region()` for `mali_bc_dec` textures so partial CPU/pool writes decode only touched GOB bands instead of the full surface.
2. **Hybrid Auto Selector & Cache**:
   - Route small/infrequent textures (`< threshold` pixels) to CPU and large/repeated/alias textures to GPU.
   - Track `(mem, size, fmt, generation)` to eliminate redundant re-decodes across frames.

## Phase M9E — Settings & Integrated Validation
- Expose only validated options in per-game settings (`GameSettings.java` / `Prefs.java`):
  - **BCn Decoder**: `Auto` / `CPU` / `GPU`
  - **BCn Output**: `Auto` / `Uncompressed` / (validated ASTC modes only)
- Full-match regression test on FC27 (`87/87` profiles, `verify_apk.py`, `0` crashes, `<= M8B Final` power/FPS regression).

---

## Rollback Strategy
- Every phase is gated by independent `DM_VK_MALI_BC_*` env switches defaulting to M8B behavior until validated.
- `m8b-final` (`e4ae538e`) remains the protected rollback tag; `DM_VK_MALI_BC_DECODE=0` instantaneously restores legacy CPU decoding.
