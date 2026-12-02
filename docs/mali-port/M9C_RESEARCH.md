# M9C-A — Research & Feasibility Study: Optional BCn-to-ASTC Transcoding for ARM Mali

## 1. Executive Summary

FC27 on Mali-G925 currently decompresses `BC1..BC7` textures into uncompressed `RGBA8` (`32 bpp`) / `RGBA16F` (`64 bpp`), reaching **1,429.5 MB** peak BCn VRAM in a single match (`M9B-0`). Because Mali-G925 natively supports **ASTC LDR** (`textureCompressionASTC_LDR`) in hardware, transcoding eligible sampled-only LDR BCn textures into ASTC (`16 bytes/block`: **4x4 = 8 bpp [4x smaller]**, **6x6 = 3.56 bpp [9x smaller]**, **8x8 = 2 bpp [16x smaller]**) can substantially cut texture memory footprint and sampling bandwidth.

Based on source audits (`leegao/bcn_layer`, `BOTWRecompAndroid/bc1_astc.c`, `ARM-software/astc-encoder`, `niepp/astc_encoder`) and Mali-G925 Vulkan capabilities:
- **Selected Runtime Strategy**: **Strategy B (BCn decode via selected M9B CPU/GPU/Auto decoder -> GPU compute ASTC LDR encode -> `vkCmdCopyBufferToImage` into ASTC `VkImage`)**, keeping `BCn Decoder` and `Texture Output Format` strictly independent.
- **Why not Strategy C (`BCn -> ASTC` direct bit-rearrangement) globally**: Only `BC1 -> ASTC 4x4` admits zero-search analytic transcoding (`BOTWRecompAndroid/bc1_astc.c`); `BC2/BC3/BC4/BC5/BC7` and all `6x6`/`8x8` block footprints require pixel-domain re-encoding (decimated weight grids, endpoint quantization, and partitioning).
- **Why not Strategy A (CPU ASTC encoding) for runtime**: Even `astcenc` NEON fast presets take orders of magnitude longer than Mali-G925 compute shaders on `2048x2048` atlases and would cause severe frame hitches (`>16 ms`); CPU reference encoding is reserved for offline/selftest golden validation.

---

## 2. Technical Investigation (10 Required Areas)

### 2.1 Arm ASTC Format Specification (LDR)
- **Block Size**: Fixed **128 bits (16 bytes)** per compressed block regardless of footprint (`4x4`, `6x6`, `8x8`, etc.).
- **Block Layout (`128` bits, LSB-first)**:
  - Bits `0..10`: **Block Mode** (specifies weight grid dimensions `W x H`, weight range `R` via BISE trits/quints/bits, dual-plane `D` flag, and `H` bit).
  - Bits `11..12`: **Partition Count - 1** (`0` = 1 partition, `1` = 2 partitions, etc.; `1` partition omits seed).
  - Remaining bits up to `128`: **Color Endpoint Mode (CEM)** (`4` bits for 1 partition: e.g., `CEM 8` = LDR RGB Direct, `CEM 12` = LDR RGBA Direct), **Color Endpoints** (BISE-encoded), and **Texel Weights** (stored top-down / MSB-down from bit `127`!).
  - **Void-Extent Block**: Special 128-bit constant-color encoding (all-zero `0x00..00` is a **reserved error block** decoding to magenta/NaN on Mali/Adreno; zeroed sparse blocks must use `k_astc_zero = {0xFC,0xFD,0xFF,...}`).
- **Weight Grid Interpolation (`6x6` and `8x8`)**: When `W < bw` or `H < bh` (mandatory for `6x6` = 36 texels and `8x8` = 64 texels to stay within the 128-bit block budget / max 64 weights), ASTC performs bilinear weight infill from the encoded `W x H` grid (e.g., `4x4` or `5x5` weight grid) to `(bw x bh)` texels.

### 2.2 Vulkan ASTC Image Format Requirements
Per Khronos Vulkan Compressed Texture Appendix (`VK_FORMAT_ASTC_*`):
- Device must advertise `VkPhysicalDeviceFeatures.textureCompressionASTC_LDR == VK_TRUE`.
- Each target format (`VK_FORMAT_ASTC_4x4_UNORM_BLOCK`, `ASTC_4x4_SRGB_BLOCK`, `ASTC_6x6_UNORM_BLOCK`, `ASTC_6x6_SRGB_BLOCK`, `ASTC_8x8_UNORM_BLOCK`, `ASTC_8x8_SRGB_BLOCK`) must report `VK_FORMAT_FEATURE_SAMPLED_IMAGE_BIT | VK_FORMAT_FEATURE_TRANSFER_DST_BIT | VK_FORMAT_FEATURE_SAMPLED_IMAGE_FILTER_LINEAR_BIT` in `optimalTilingFeatures`.
- **Storage Images Forbidden**: Vulkan does **not** support `VK_FORMAT_FEATURE_STORAGE_IMAGE_BIT` on ASTC compressed formats — compute shaders must write 128-bit blocks into an SSBO (`VkBuffer`), followed by `vkCmdCopyBufferToImage` into the ASTC `VkImage`.
- **Copy Alignment**: `vkCmdCopyBufferToImage` requires `bufferOffset` aligned to a multiple of `16` bytes (`texelBlockSize`), `imageOffset` aligned to `(bw, bh)`, and `imageExtent` matching block multiples or clamped to the mip's `(w, h)`.

### 2.3 ASTC LDR Hardware Sampling on Mali-G925
- Mali-G925 (`v1.r49p1-03bet0`, Vulkan `1.3.278`) natively supports `textureCompressionASTC_LDR` in hardware (verified in `vka_readiness.c` and `vka_nanscan.c`).
- Texture sampling uses Mali's hardware ASTC unit directly in L1/L2 texture cache, avoiding 4x–16x uncompressed RGBA8 DRAM fetches per texel.

### 2.4 Compatibility on Older Mali & Custom Drivers
- **Older Mali (Valhall Gen1/Gen2, Bifrost)**: Support `ASTC_LDR` in hardware, **but** older Vulkan 1.1 drivers may lack `shaderInt8` / `storageBuffer8BitAccess` (`unsupported_mali_devices.csv` in `bcn_layer`). Using pure `uint32_t` arithmetic in GLSL compute shaders (matching Granite's `vka_bc_gpu` design) avoids `shaderInt8` / `shaderFloat16` dependencies.
- **Custom Drivers (Turnip/Adreno, PanVK)**: Adreno/Turnip supports native `textureCompressionBC`, so `V.mali_staging == 0` and M9C remains inactive. Any driver lacking `ASTC_LDR` or target format features must fall back cleanly to uncompressed representation.

### 2.5 Reference & Open-Source Codecs (License Audit)

| Project | Scope | Block Sizes | License | Usability in MaliPeanutGPT |
|---|---|---|---|---|
| **`ARM-software/astc-encoder` (`astcenc`)** | CPU SIMD (NEON/AVX) encoder & decoder | `4x4..12x12` LDR/HDR | **Apache 2.0** | Reference golden validator / quality benchmark only (too slow on CPU for gameplay path). |
| **`leegao/bcn_layer` (`astc_encoder.slang` v3)** | GPU Slang compute shader (`uint8_t`, `~554 MB/s` ASTC encode on Mali-G615, `~38.01 dB` PSNR) | **ASTC 4x4 only** | **MIT** | Algorithmic reference for 4x4 AABB/2-partition BISE packing; do not embed Slang `uint8_t` or Vulkan implicit layer. |
| **`BOTWRecompAndroid` (`bc1_astc.c`)** | CPU zero-search analytic `BC1 -> ASTC 4x4` | **ASTC 4x4 only** | **MIT** | Proves analytic `BC1 -> ASTC 4x4` is valid; not applicable to `BC2/3/7` or `6x6/8x8`. |
| **`niepp/astc_encoder`** | GPU DirectCompute HLSL ASTC encoder | `4x4`, `6x6` | **MIT** | Algorithmic reference for 6x6 weight-grid projection. |
| **Custom Pure-GLSL Compute Encoder (`vka_astc_gpu`)** | Native `dm/gfx/vk_android/` GLSL compute (`uint32` BISE packing, no `shaderInt8` needed) | `4x4`, `6x6`, `8x8` | **MIT (in-tree)** | **Recommended**: unified, lightweight, `vka_scratch`-compatible, zero external runtime dependencies. |

### 2.6 Candidate Strategy Comparison

| Criterion | Strategy A: Decode -> CPU ASTC Encode | Strategy B: Decode -> GPU Compute ASTC Encode | Strategy C: Fused / Direct BCn-to-ASTC |
|---|---|---|---|
| **Correctness & Format Coverage** | High (`astcenc`), all BCn & block sizes | High: leverages verified M9B CPU/GPU/Auto BCn decode -> uniform RGBA8 -> ASTC `{4x4,6x6,8x8}` | Fragmented: analytic bit-mapping only exists for `BC1 -> ASTC 4x4`; `BC2/3/7` & `6x6/8x8` still require pixel re-encode |
| **Encoding Quality** | Highest (`astcenc` full search) | Good (`~36–38 dB` on 4x4 with endpoint/2-partition search; `6x6/8x8` weight-grid infill) | Bit-exact for `BC1->4x4`; N/A for `BC7`/`6x6`/`8x8` |
| **CPU Cost** | **Severe bottleneck** (multi-second stalls on 2K atlases) | Near-zero (`<0.1 ms` command recording when `DECODE=GPU`) | Zero for `BC1->4x4`; high if CPU fallback |
| **GPU Cost** | Zero GPU encode | Moderate compute dispatch (`~2–5 ms` per 100 MB, batched in `cb`) | Lowest if fused, but complex shader variants per BCn x ASTC matrix (`7 x 3 = 21` shaders) |
| **Temporary Memory** | CPU malloc + staging upload | Reuses `vka_scratch` (`s_dec` + `s_astc`, `2x`–`4x` smaller `s_astc` vs `RGBA8` image) | Minimal intermediate buffer if fused |
| **Driver Compatibility** | Universal | High with pure `uint32` GLSL 450 (`vulkan1.1+`) | Same as Strategy B |
| **Cache Requirements** | High (CPU encode too slow without disk cache) | Optional (`M9C-F` measures cold vs warm before deciding) | Low for analytic `BC1->4x4`, high otherwise |

### 2.7 Payload & Bitrate Reference

`ASTC payload bytes = ceil(width / bw) * ceil(height / bh) * 16` (per mip, multiplied by layers).
- **RGBA8**: `32 bpp` (baseline uncompressed)
- **ASTC 4x4**: `8.00 bpp` (**4.0x** payload reduction vs RGBA8)
- **ASTC 6x6**: `~3.56 bpp` (**9.0x** payload reduction vs RGBA8)
- **ASTC 8x8**: `2.00 bpp` (**16.0x** payload reduction vs RGBA8)
*(Actual Vulkan image allocation also includes driver alignment/padding.)*

---

## 3. Selected Architecture & Gate Roadmap

1. **Gate 1 (`M9C-B`)**: Implement capability & texture eligibility (`V.astc_ldr`, format feature flags, conservative sampled-only LDR UNORM/sRGB whitelist; hard-exclude `BC6H` HDR, `SNORM` `BC4/BC5`, render targets, `STORAGE_IMAGE`, aliased textures, 3D/MSAA) in `docs/mali-port/M9C_ARCHITECTURE.md`.
2. **Gate 2 (`M9C-C`)**: Build standalone ASTC `4x4` GPU compute prototype (`vka_astc_gpu`), validate syntax + Mali hardware sampling + PSNR/SSIM/max-error against decoded BCn reference.
3. **Gate 3 (`M9C-D`)**: Integrate into `vka_tex.c` texture upload path behind `DM_VK_MALI_TEX_OUTPUT` (default `0` = Uncompressed/Legacy), preserving M9B CPU/GPU/Auto decoder independence and M9B-4 alias compatibility.
4. **Gate 4 (`M9C-E..I`)**: Extend to `6x6` and `8x8` weight-grid encoders, add M9C profiling counters, evaluate cache necessity (`M9C-F`), and expose per-game `Texture Output Format (Experimental)` setting in Android UI.
5. **Gate 5–6 (`M9C-J..K`)**: Validate on Xiaomi 15T Pro and run controlled FC27 A/B/C/D benchmarks (`Uncompressed` vs `ASTC 4x4` vs `ASTC 6x6` vs `ASTC 8x8`).
