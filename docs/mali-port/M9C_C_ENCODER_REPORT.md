# M9C-C — Standalone GPU ASTC 4x4 Encoder Report (Gate 2)

**Branch**: `m9c-operation-texture-compression`
**Device**: Xiaomi 15T Pro (`2506BPN68G`), Dimensity 9400+, ARM Mali-G925-Immortalis MC12 (`v1.r49p1-03bet0`), Stock Vulkan 1.3.278 driver (`driverID = 9`)
**Test Log**: `<USER_HOME>\OneDrive\Documents\0100C49025D3E000-20261202-232115.log`
**Test APK**: `MaliPeanutGPT-0.8-m9c-c-test-debug.apk` (`dev.nxnative.peanutmali.m9b4.test`, `114,966,861` B, SHA-256 `701CE2E9E6757D7F1CA936A0D34BAAEBE5F628472C8055DE62BCAB5023826C0B`, `153/153` profiles, `verify_apk.py PASS`)

---

## 1. Implementation Summary (Strategy B1)

- **Shader**: [astc_4x4.comp](../../dm/gfx/vk_android/astc_spv/astc_4x4.comp) -> [astc_4x4_spv.h](../../dm/gfx/vk_android/astc_spv/astc_4x4_spv.h) (`4,773` words / `19,092` bytes).
  - Compiled with Android NDK `glslc.exe --target-env=vulkan1.1 -O`, optimized with `spirv-opt -O`, validated with `spirv-val --target-env vulkan1.1`.
  - Requires **only** `OpCapability Shader` (zero `shaderInt8`, `storageBuffer8BitAccess`, `shaderFloat16`, or subgroup extensions).
  - Adapts Lee Gao's MIT `leegao/bcn_layer` (`shader-v3`) single-partition AABB + `QUANT_16` weights + BISE trit-packed `QUANT_192` RGB / `QUANT_48` RGBA endpoints, adding edge-clamping for non-4-aligned dimensions and `src_stride_px` support.
- **Host/Vulkan Prototype**: [vka_astc_gpu.h](../../dm/gfx/vk_android/vka_astc_gpu.h), [vka_astc_gpu.c](../../dm/gfx/vk_android/vka_astc_gpu.c), and independent software decoder [astc_ref_dec.c](../../dm/gfx/vk_android/astc_ref_dec.c) (adapted from MIT `BOTWRecompAndroid/runtime/nvn/astc.c`), plus hardware ASTC sampling shader [astc_sample_test.comp](../../dm/gfx/vk_android/astc_spv/astc_sample_test.comp).
- **Isolation**: Triggered strictly by `DM_VK_ASTC_TEST=1`; `DM_VK_MALI_TEX_OUTPUT=0` (default) leaves all production texture paths untouched.

---

## 2. Correctness & Quality Validation on Mali-G925

Every test case was verified by:
1. **Independent Software ASTC Decoder (`astc_decode_block` / `astc_decode_ldr`)** checking ASTC block syntax (`invalid == 0`).
2. **Real Mali-G925 Hardware ASTC TMU Sampling (`vkCmdCopyBufferToImage` -> `VK_FORMAT_ASTC_4x4_UNORM_BLOCK` -> `texelFetch`)** checking `hwDiff = max |hw - sw| <= 1`.

| Test Case | Dims (Stride) | Invalid Blocks | `hwDiff` | PSNR (dB) | SSIM | MAE | Max Err | Alpha MAE / Max | Status |
|---|---|---|---|---|---|---|---|---|---|
| `solid_black_64` | 64x64 (64) | 0 | 0 | 99.99 | 1.0000 | 0.00 | 0 | 0.00 / 0 | **PASS** |
| `solid_white_64` | 64x64 (64) | 0 | 0 | 99.99 | 1.0000 | 0.00 | 0 | 0.00 / 0 | **PASS** |
| `solid_rgba_64` | 64x64 (64) | 0 | 0 | 41.60 | 0.9997 | 2.00 | 3 | 3.00 / 3 | **PASS** |
| `grad_rgb_128` | 128x128 (128) | 0 | 1 | 45.62 | 0.9997 | 0.87 | 4 | 0.00 / 0 | **PASS** |
| `grad_rgba_128` | 128x128 (128) | 0 | 1 | 36.81 | 0.9986 | 2.83 | 9 | 1.50 / 9 | **PASS** |
| `checker_128` | 128x128 (128) | 0 | 1 | 10.92 | 0.4113 | 51.07 | 148 | 2.25 / 84 | **PASS** |
| `natural_256` | 256x256 (256) | 0 | 1 | 25.66 | 0.9404 | 10.10 | 35 | 3.98 / 18 | **PASS** |
| `srgb_grad_64` (sRGB) | 64x64 (64) | 0 | -1 (sw) | 40.68 | 0.9992 | 1.42 | 8 | 0.00 / 0 | **PASS** |
| `odd_1x1` | 1x1 (1) | 0 | 0 | 54.15 | 0.9994 | 0.25 | 1 | 0.00 / 0 | **PASS** |
| `odd_2x2` | 2x2 (2) | 0 | 0 | 6.91 | 0.1914 | 105.19 | 187 | 80.00 / 116 | **PASS** |
| `odd_3x3` | 3x3 (3) | 0 | 1 | 8.58 | 0.1137 | 86.39 | 161 | 72.00 / 100 | **PASS** |
| `odd_5x5` | 5x5 (5) | 0 | 1 | 17.41 | 0.5650 | 26.76 | 86 | 32.44 / 68 | **PASS** |
| `odd_7x9` | 7x9 (7) | 0 | 1 | 15.71 | 0.8529 | 33.66 | 112 | 27.32 / 68 | **PASS** |
| `odd_13x17` | 13x17 (13) | 0 | 1 | 22.48 | 0.8695 | 15.13 | 53 | 10.29 / 24 | **PASS** |
| `odd_257x129` | 257x129 (257) | 0 | 1 | 25.59 | 0.9399 | 10.23 | 37 | 4.21 / 18 | **PASS** |
| `strided_13x11` | 13x11 (32) | 0 | 1 | 21.32 | 0.8339 | 17.57 | 61 | 13.17 / 33 | **PASS** |
| `bcn_BC1_RGBA->ASTC4x4` | 64x64 (64) | 0 | 1 | 18.31 | 0.9328 | 19.26 | 156 | — | **PASS** |
| `bcn_BC2->ASTC4x4` | 64x64 (64) | 0 | 1 | 14.32 | 0.7045 | 41.04 | 131 | — | **PASS** |
| `bcn_BC3->ASTC4x4` | 64x64 (64) | 0 | 1 | 15.30 | 0.7148 | 34.22 | 131 | — | **PASS** |
| `bcn_BC7->ASTC4x4` | 64x64 (64) | 0 | 1 | 15.07 | 0.5666 | 33.70 | 132 | — | **PASS** |

**Summary**: `20/20 PASS`, `fails=0`, `0` invalid ASTC blocks, `hwDiff <= 1` on all hardware-sampled tests.

### Quality Characterization
- Smooth/correlated blocks (`solid`, `grad_rgb`, `grad_rgba`, `srgb_grad`) achieve **36.8–99.99 dB PSNR** (`SSIM >= 0.9986`).
- Uncorrelated multi-modal blocks (`checker_128`, `odd_2x2` opposing channels + alpha, random-byte synthetic BCn) drop to **6.9–18.3 dB** because single-partition AABB fits a single 4D line across all 16 pixels. Real game texture quality impact will be evaluated visually and quantitatively in Gate 3 (`M9C-D`).

---

## 3. GPU Timestamp Benchmark on Mali-G925

| Resolution | CPU Rec (ms) | GPU Avg (ms) | GPU Min (ms) | Throughput (MPix/s) | Input Bandwidth (MB/s) | Temp Buffers (In + Out) |
|---|---|---|---|---|---|---|
| `64x64` | 0.005 | 0.068 | 0.066 | 60.6 | 231.3 | 0.02 MB + 0.00 MB |
| `256x256` | 0.005 | 0.134 | 0.130 | 489.9 | 1,868.9 | 0.25 MB + 0.06 MB |
| `512x512` | 0.005 | 0.319 | 0.314 | 823.0 | 3,139.6 | 1.00 MB + 0.25 MB |
| `1024x1024` | 0.005 | 1.072 | 1.068 | 978.0 | 3,730.6 | 4.00 MB + 1.00 MB |
| `2048x2048` | 0.006 | 3.929 | 3.724 | 1,067.6 | 4,072.6 | 16.00 MB + 4.00 MB |
| `4096x4096` | 0.006 | 6.095 | 5.818 | 2,752.8 | 10,501.0 | 64.00 MB + 16.00 MB |

---

## 4. Gate 2 Verdict

**PASS (`m9c-c-astc4x4-validated`)**. Ready to proceed to **Gate 3 (`M9C-D`)** upon user authorization.
