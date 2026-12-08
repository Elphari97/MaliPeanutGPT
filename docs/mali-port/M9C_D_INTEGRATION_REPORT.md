# M9C-D — Experimental ASTC 4x4 Runtime Integration Report (Gate 3)

**Branch**: `m9c-operation-texture-compression`
**Device**: Xiaomi 15T Pro (`2506BPN68G`), Dimensity 9400+, ARM Mali-G925-Immortalis MC12 (`v1.r49p1-03bet0`), Stock Vulkan 1.3.278 (`driverID = 9`)
**Test APK**: `MaliPeanutGPT-0.8-m9c-d-test-debug.apk` (`dev.nxnative.peanutmali.m9b4.test`, `129,121,349` B, SHA-256 `FE5DE197060B9CCC2D826B2EBB1E2078CFEA84F572DF056582A848F5B11945E2`, `153/153` profiles/seeds, `verify_apk.py PASS`)

---

## 1. Validation Scope Distinction

1. **Host / Build Validation**: Android NDK CMake + Gradle build (`153/153` profiles/seeds, `verify_apk.py PASS`); pre-existing Windows Python test failures (`os.pread`, missing desktop `cc`, upstream `CONTRIBUTORS.md`/`hle_fpslock.c` line shift, pre-existing `env_switches.tsv` backlog) classified with 0 new M9C-D regressions.
2. **Physical GPU Selftest Validation** (`DM_VK_ASTC_TEST=1`, `NXHOST_VK_SELFTEST=1`, `DM_VK_BC_ALIAS_TEST=1`): Isolated compute/hardware-TMU/alias verification on Mali-G925.
3. **Actual Gameplay Smoke Validation**: Live EA SPORTS FC 27 (`0100C49025D3E000`) A/B smoke runs (`DM_VK_MALI_TEX_OUTPUT=0` vs `1`).

---

## 2. Phase D0 — Focused Verification of M9C-C

- **GPU Timing (`M9C-D ASTC_TIMER`)**: `timestampPeriod = 76.9231 ns` (`13.0 MHz`), `timestampValidBits = 64`, `queryPool = 1`. Repeated `11` timed iterations (+1 warmup) with full output buffer verification (`memset(0)` before each run + `astc_decode_block` over all `1,048,576` blocks at `4096x4096` -> `inv=0, zero=0`):
  - `64x64`: `cpuRecMed=0.004ms`, `gpuMed=0.063ms`, `gpuP95=0.069ms`, `e2eMed=0.216ms` (`246.5 MiB/s` GPU)
  - `256x256`: `cpuRecMed=0.004ms`, `gpuMed=0.135ms`, `gpuP95=0.976ms`, `e2eMed=0.287ms` (`1,851.9 MiB/s` GPU)
  - `512x512`: `cpuRecMed=0.004ms`, `gpuMed=0.325ms`, `gpuP95=0.340ms`, `e2eMed=0.484ms` (`3,075.5 MiB/s` GPU)
  - `1024x1024`: `cpuRecMed=0.004ms`, `gpuMed=1.100ms`, `gpuP95=1.911ms`, `e2eMed=2.069ms` (`3,635.3 MiB/s` GPU)
  - `2048x2048`: `cpuRecMed=0.024ms`, `gpuMed=4.209ms`, `gpuP95=5.010ms`, `e2eMed=5.061ms` (`3,801.1 MiB/s` GPU)
  - `4096x4096`: `cpuRecMed=0.024ms`, `gpuMed=9.146ms`, `gpuP95=10.533ms`, `e2eMed=10.397ms` (`6,997.5 MiB/s` GPU / `6,155.8 MiB/s` E2E, `64.00+16.00 MiB` temp)
- **Hardware Sampling & Quality**:
  - `srgb_grad_64` (`VK_FORMAT_ASTC_4x4_SRGB_BLOCK`) added to hardware TMU verification: `PASS invalid=0 PSNR=40.68dB SSIM=0.9992 hwDiff=1` (**21/21 hardware+software PASS**).
  - `corr_natural_256` (correlated shading/detail surface) achieved **`PSNR=40.95dB, SSIM=0.9971, MAE=1.38`**, confirming the `25.66 dB` score on `natural_256` was due to synthetic per-channel uncorrelated white noise (`h32 & 31`).

---

## 3. Phase D1–D3 — Runtime Integration, Legacy Alias Fix & Instrumentation

- **Runtime Pipeline (`vka_tex.c`, `vka_exec.c`, `vka.h`)**:
  - `DM_VK_MALI_TEX_OUTPUT=0` (default) preserves full pre-M9C behavior.
  - `DM_VK_MALI_TEX_OUTPUT=1` converts eligible sampled BCn color textures (`vka_astc_eligible()`, excluding sparse, render targets, storage images, linear, aliased, BC6H HDR, BC4/BC5 SNORM/data) via `vka_astc_encode_and_copy()` in `upload_()` and `copy_bt()`.
  - Preserves independent `CPU / GPU / Auto` BCn decoding (`DM_VK_MALI_BC_DECODE`), keeping GPU-decoded intermediates GPU-resident in `vka_scratch` with `COMPUTE -> COMPUTE` memory barriers and zero CPU readback.
  - Fixed `srgb_twin()` / `raw_unorm_twin()` for `ASTC_4x4_UNORM_BLOCK <-> ASTC_4x4_SRGB_BLOCK` and `same_shape()` texture-cache identity.
- **Phase D2 Legacy Alias OFF Fix (`vka_tex.c` `mali_bc_alias_sync_locked`)**:
  - Replaced separate `vcap_cb_begin()/vcap_cb_run()` readback with in-order `vkCmdCopyImageToBuffer(cb, ...)` + `vka_rp_bc_alias_readback(cb)` and `<= 16 MiB` row-band chunking + `vka_bc_decode_alias()`.
  - Verified with `NXHOST_VK_SELFTEST=1` & `DM_VK_BC_ALIAS_TEST=1` & `DM_VK_MALI_BC_ALIAS=0`: **7/7 PASS** (`same-CB draw PASS`, `4488x4488 synthetic atlas PASS`, `suite passed`).
- **Phase D3 Instrumentation (`M9C-D astc_prof`)**:
  - Logs `elig`, `inel`, `transcodes`, `rep`, `rec`, `sync`, `interm/peak`, `out`, `alloc`, `uncomp_est`, `saved`, and `fb(*)` under `DM_VK_BC_PROF=1` or `DM_VK_MALI_TEX_OUTPUT>0`.

---

## 4. Phase D4 — FC27 Smoke Test Comparison (Xiaomi 15T Pro)

| Metric (FC27, `1.0x`, `GPU` BCn, `prep=1500..1800`) | A: Uncompressed (`TEX_OUTPUT=0`) | B: ASTC 4x4 (`TEX_OUTPUT=1`) | Delta |
|---|---|---|---|
| **BCn VRAM (`mem_cur` / `mem_peak`)** | `279.2 MB` / `286.7 MB` | `67.4 MB` / `75.6 MB` | **`-211.8 MB` / `-211.1 MB` (`-73.6%`)** |
| **ASTC Eligible / Ineligible** | `0` / `0` | `696` / `156` (`use=312`) | — |
| **ASTC Transcodes (`rep`)** | `0` | `1,467` (`rep=83`) | — |
| **ASTC Alloc vs Uncompressed Est.** | — | `57.83 MB` vs `227.22 MB` | **`169.39 MB` saved (`-74.5%`)** |
| **ASTC CPU Rec / Sync Overhead** | — | `3.79 ms` / `0.51 ms` | Negligible |
| **ASTC Interm Peak / Fallbacks** | — | `20.00 MB` / `scr=0 disp=0` | `0` fallbacks |
| **GPU Busy (`p50` / `p95`)** | `8.17 ms` / `11.52 ms` (f900) | `5.79–7.12 ms` / `7.81–10.44 ms` | Lower GPU time |
| **Gameplay FPS / Crashes** | `59.99 FPS` / `0` crashes | `60.01 FPS` (`45.90` 1% low) / `0` crashes | Smooth |

---

## 5. Gate 3 Verdict

**PASS (`m9c-d-astc4x4-smoke-validated`)**. Smoke test gate passed; stopped before full-match benchmarking and ASTC 6x6/8x8 per milestone scope.
