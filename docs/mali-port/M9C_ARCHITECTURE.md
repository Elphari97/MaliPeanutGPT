# M9C-B — Architecture: Vulkan ASTC Capability & Texture Eligibility

## 1. Capability Probe (`vka_dev.c`, `vka.h`)

M9C never assumes ASTC support from GPU model or driver name. At device initialization (`vka_init()`), `vka_dev` queries:

1. `f2.features.textureCompressionASTC_LDR` -> stored in `V.astc_ldr`.
2. For each block footprint (`4x4`, `6x6`, `8x8`), both `UNORM` and `SRGB` Vulkan formats are probed via:
   - `vkGetPhysicalDeviceFormatProperties(V.pd, fmt, &fp)`: requires `VK_FORMAT_FEATURE_SAMPLED_IMAGE_BIT | VK_FORMAT_FEATURE_TRANSFER_DST_BIT | VK_FORMAT_FEATURE_SAMPLED_IMAGE_FILTER_LINEAR_BIT` in `optimalTilingFeatures`.
   - `vkGetPhysicalDeviceImageFormatProperties(V.pd, fmt, VK_IMAGE_TYPE_2D, VK_IMAGE_TILING_OPTIMAL, VK_IMAGE_USAGE_SAMPLED_BIT | VK_IMAGE_USAGE_TRANSFER_DST_BIT, 0, &ifp)`: must return `VK_SUCCESS`.
3. Result bitmask stored in `V.astc_caps`:
   - `VKA_ASTC_4X4` (`1 << 0`): `ASTC_4x4_UNORM_BLOCK` & `ASTC_4x4_SRGB_BLOCK`
   - `VKA_ASTC_6X6` (`1 << 1`): `ASTC_6x6_UNORM_BLOCK` & `ASTC_6x6_SRGB_BLOCK`
   - `VKA_ASTC_8X8` (`1 << 2`): `ASTC_8x8_UNORM_BLOCK` & `ASTC_8x8_SRGB_BLOCK`

## 2. Independent Configuration Dimensions

- `DM_VK_MALI_BC_DECODE` (`0=CPU`, `1=GPU`, `2=Auto`): selects how BCn source blocks are decoded.
- `DM_VK_MALI_BC_ALIAS` (`0=OFF`, `1=ON`): selects M9B-4 ordered alias synchronization.
- `DM_VK_MALI_TEX_OUTPUT` (`0=Uncompressed/Legacy` [default], `1=ASTC 4x4`, `2=ASTC 6x6`, `3=ASTC 8x8`): selects optional ASTC output representation independently of `BCn Decoder` and `BCn Alias`.

When `DM_VK_MALI_TEX_OUTPUT == 0` or `!V.mali_staging`:
- Zero ASTC capability gates run during texture creation.
- Zero ASTC dispatches or extra staging buffers are allocated.
- Pre-M9C allocation, decoding, and synchronization remain byte-for-byte unchanged.

## 3. Conservative Texture Eligibility Rules (`vka_astc_eligible`)

| Texture Category | Eligible for ASTC? | Reason / Fallback Code |
|---|---|---|
| Static sampled LDR color/alpha (`BC1`, `BC2`, `BC3`, `BC7`, UNORM & sRGB) | **Yes** (if dense 2D / 2D Array / Cubemap / Cubemap Array & `V.astc_caps` supports mode) | Transcoded to `VK_FORMAT_ASTC_*_{UNORM,SRGB}_BLOCK` |
| `BC6H` HDR (`0x4F`, `0x50`) | **No** | `M9C_FB_HDR` — preserve `RGBA16_SFLOAT` HDR range |
| `BC4` / `BC5` / `SNORM` (`0x49..0x4C`) | **No** | `M9C_FB_DATA_SNORM` — preserve scalar/normal-map & signed semantics |
| Render targets (`DISPLAY`), `STORAGE_IMAGE` (`IMAGE`), `LINEAR`, `SPARSE` | **No** | `M9C_FB_USAGE` — sampled-only dense textures only |
| `3D`, `1D`, `BUFFER`, MSAA | **No** | `M9C_FB_TARGET` — unsupported ASTC target geometry |
| Actively aliased (`src->mem` raw view or `gpu_owned`) | **No** | `M9C_FB_ALIASED` — keeps M9B-4 uncompressed alias path (`M9C-G`) |
| Device lacks `textureCompressionASTC_LDR` or format features | **No** | `M9C_FB_NO_CAP` — safe fallback to uncompressed |
| Unsupported runtime write (`img_own`, `bcrt_attach`, `img_storage_upgrade`, `copy_t2t` dst) | **Recreate** | Recreates uncompressed `mali_bc_dec` image from authoritative guest BCn storage; never reconstructs BCn from lossy ASTC |

---

## 3. Standalone ASTC 4x4 GPU Encoder Architecture (`M9C-C` / `vka_astc_gpu`)

- **Files**:
  - `dm/gfx/vk_android/astc_spv/astc_4x4.comp` — GLSL 450 compute shader (`local_size_x = 8, local_size_y = 8`), `push_constant` (`width`, `height`, `src_stride_px`, `flags`), 2 SSBO bindings (`binding 0`: `uvec4 astc_blocks[]`, `binding 1`: `uint src_rgba8[]`).
  - `dm/gfx/vk_android/astc_spv/astc_4x4_spv.h` — compiled & `spirv-opt`/`spirv-val`-verified `uint32_t` SPIR-V header.
  - `dm/gfx/vk_android/vka_astc_gpu.h` & `dm/gfx/vk_android/vka_astc_gpu.c` — standalone Vulkan compute pipeline (`vkCmdPushDescriptorSetKHR`), `vka_astc_gpu_encode_4x4()`, and `vka_astc_gpu_selftest()` (`DM_VK_ASTC_TEST=1`).
- **Synchronization**: Mirrors `vka_bc_gpu.c` global `VkMemoryBarrier` (`COMPUTE_SHADER_BIT / SHADER_WRITE_BIT -> TRANSFER_BIT | HOST_BIT / TRANSFER_READ_BIT | HOST_READ_BIT`) to avoid Mali CSF sub-range cache hazards.
- **Isolation**: Completely standalone in Gate 2; does not alter `vka_tex.c` production texture paths when `DM_VK_MALI_TEX_OUTPUT=0`.
