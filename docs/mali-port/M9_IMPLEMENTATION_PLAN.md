# M9 — Operation Texture: Implementation & Validation Plan

**Baseline**: `m8b-final` (`e4ae538e`, `58.72 FPS` gameplay, `5.95 W`, `101.3 mJ/frame`, `87/87` profiles).  
**Rule**: Execute one sub-milestone at a time; never break M8B Final or Adreno/Turnip compatibility.

---

## Phase M9A — Research, Profiling Instrumentation & Architecture (Current)
- **Status**: Research & architecture complete (`M9_BCN_RESEARCH.md`, `M9_ARCHITECTURE.md`, `M9_IMPLEMENTATION_PLAN.md`).
- **Immediate pre-M9B step**: Add `DM_VK_BC_PROF=1` aggregated counters to `vka_tex.c` / `vka_bc_dec.cpp` and measure FC27's actual BCn workload on Xiaomi 15T Pro before tuning thresholds.

## Phase M9B-0 / M9B-1 — BCn Profiling & Isolated GPU Decoder (Completed)
- **M9B-0 (`DM_VK_BC_PROF=1`)**: Measured FC27 (`0100C49025D3E000`) on Xiaomi 15T Pro (`prep=2700`):
  - **36,614 BCn decodes**, **473.80 MB** compressed -> **2,451.39 MB** decoded output, **4,150.2 ms** CPU decode, **1,429.5 MB** peak decoded BCn image memory.
  - Sites: `upload_sparse_parts()` 33,826 calls (2,059.3 MB, 3,322.9 ms CPU), `copy_bt()` 2,231 calls (306.7 MB, 575.8 ms CPU, max 20.9 ms), `upload_()` 557 calls (85.4 MB, 251.5 ms CPU), `mali_bc_alias_sync_locked()` 0 calls.
  - Dimension buckets: `S (<=128x128)` 32,314; `M (<=512x512)` 4,210; `L (>512x512)` 90 (max `8192x2048`).
- **M9B-1 (`vka_bc_gpu.c/.h`, `bcn_spv/*_spv.h`)**:
  - Isolated compute pipelines (`s3tc`, `rgtc` with Khronos SNORM fix, `bc6`, `bc7`) verified on Xiaomi 15T Pro: all formats (`0x42..0x50`) passed across `4x4`, `13x7`, `5x3`, `2x2`, `1x1`, and `16x16x2` arrays; `BC1_RGB` (`0x41`/`0x45`) confirmed Khronos `A=255` semantics (fixing legacy CPU `DecodeBc1` `A=0` bug).
  - **CPU vs GPU Crossover**:
    - `64x64`: CPU `0.007–0.065 ms` vs GPU_wall `0.45–0.86 ms` (**keep CPU**).
    - `512x512`: CPU `1.54–5.48 ms` vs GPU_kernel `0.16–0.51 ms` / GPU_wall `0.80–1.49 ms` (**GPU wins 1.6x–3.7x**).
    - `2048x2048`: CPU `10.52–52.35 ms` vs GPU_kernel `2.57–6.91 ms` / GPU_wall `4.03–8.95 ms` (**GPU wins 2.4x–7.5x**, up to `6,239 MB/s` kernel).

## Phase M9B-2 — `upload_()` Integration & User Setting (Completed, `m9b-2`)
- **UI & Config (`Prefs.java`, `GameSettings.java`, `GameActivity.java`)**: Added per-game `BCn Decoder` (`CPU=0` default, `GPU=1`, `Auto=2` with `DM_VK_MALI_BC_MIN_PX=65536`).
- **Integration (`vka_tex.c`)**: Integrated `vka_bc_gpu_dispatch()` into `upload_()` only, using `vka_scratch` + `vka_up_point()` batching and safe CPU fallback; extended `DM_VK_BC_PROF=1`.
- **Device A/B (`0.7-m9b-2`, FC27 `1.0x`, `Balanced`, `60 FPS`, `0` new `RED`)**:
  - `GPU` (`mode=1`, `114705`): `399` GPU calls (`8` batches), `0` fallbacks, `57.75 FPS`, `6.38 W` — blocky grass pitch artifact on `< 65,536 px` textures/tail mips.
  - `Auto` (`mode=2`, `115007`): `77` GPU calls (`6` batches), `335` threshold fallbacks, `56.81 FPS`, `7.45 W` — **clean rendering**.
  - `CPU` (`mode=0`, `115211`): `0` GPU calls, `55.63 FPS` *(incoming call)*, `7.31 W` — **clean rendering (protected default)**.

## Phase M9B-3 — Sparse, `copy_bt`, and Alias Integration (Next on Approval)
1. Isolate and fix the `< 65,536 px` / tail-mip artifact seen in `GPU` (`mode=1`) on FC27.
2. Integrate `vka_bc_gpu_dispatch()` into `upload_sparse_parts()` (33,826 calls / 2.06 GB on FC27), `copy_bt()` (`to_tex`, 2,231 calls / 306.7 MB), and `mali_bc_alias_sync_locked()` (GPU-to-GPU decode eliminating `vcap_cb_run()`).
3. Run full-match FC27 A/B (`CPU` vs `Auto`) preserving `m8b-final` (`58.72 FPS`, `5.95 W`, `87/87` profiles).

## Phase M9C — Adaptive Texture Transcoding
1. Evaluate equal-block-size native Mali compressed targets for **eligible sampled-only** textures:
   - `BC1 RGB` -> `ETC2_R8G8B8`, `BC1 RGBA` -> `ETC2_R8G8B8A1`
   - `BC2/BC3/BC7` -> `ASTC_4x4` or `ETC2_R8G8B8A8`
   - `BC4` -> `EAC_R11_UNORM/SNORM`, `BC5` -> `EAC_R11G11_UNORM/SNORM`
   - `BC6H` -> `ASTC_4x4_SFLOAT_BLOCK` (only if HDR encoder & driver `ASTC_HDR` verified)
2. Measure VRAM reduction (targeting FC27's **1,429.5 MB** peak BCn memory), quality (PSNR), and transcode cost.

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
