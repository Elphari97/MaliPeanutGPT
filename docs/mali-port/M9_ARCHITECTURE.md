# M9 — Operation Texture: Target Architecture

**Branch**: `m9-operation-texture`  
**Constraint**: Incremental, reversible extension (`DM_VK_MALI_BC_MODE`, `DM_VK_MALI_BC_OUT`). Preserves M8B Final (`58.72 FPS`, `5.95 W`, `87/87` profiles) and Adreno/Turnip paths (`V.mali_staging == 0`).

---

## 1. Conceptual Pipeline Adapted to `vk_android`

```
NVN Texture (d->format in 0x41..0x50)
   │
   ▼
[1] Capability & Resource-Usage Classifier (vka_tex.c)
   ├── Native BCn supported (feats & SAMPLED_IMAGE_BIT & TRANSFER_DST_BIT)
   │      └──► Native BCn Path (unchanged; Adreno/Turnip/custom drivers)
   │
   └── Native BCn unsupported (Stock Mali-G925)
          │
          ├── Mode == CPU (default fallback / small textures / unsupported target)
          │      └──► Legacy vka_bc_decode() -> RGBA8 / RGBA16F
          │
          ├── Mode == GPU (M9B: Compute Shader Decode)
          │      ├── Upload/copy raw BCn blocks to staging VkBuffer
          │      ├── Compute dispatch (s3tc / rgtc / bc6 / bc7)
          │      │      ├── Direct STORAGE_IMAGE write (if eligible) OR
          │      │      └── Staging buffer -> vkCmdCopyBufferToImage
          │      └──► Format-specific uncompressed VkImage
          │           (BC1/2/3/7 -> RGBA8_UNORM/SRGB, BC4 -> R8_UNORM/SNORM,
          │            BC5 -> R8G8_UNORM/SNORM, BC6H -> RGBA16_SFLOAT)
          │
          └── Output == ASTC (M9C: Eligible Sampled Textures Only)
                 ├── BC1 (fast lossless CPU/GPU) or BC1/2/3/7 UNORM/SRGB
                 ├── Excluded: BC6H HDR, BC4/5 SNORM (unless shader-safe),
                 │             RTs, storage images, incompatible aliases
                 └──► ASTC 4x4 (or 6x6/8x8 if validated) VkImage
```

---

## 2. Integration Interfaces & File Scope

- **`dm/gfx/vk_android/vka_bc_gpu.h` / `vka_bc_gpu.c` (new, isolated)**:
  - Owns compute `VkShaderModule`, `VkPipeline`, `VkPipelineLayout`, `VkDescriptorSetLayout` (2 bindings: readonly `STORAGE_BUFFER` input, writeonly `STORAGE_BUFFER` or `STORAGE_IMAGE` output, 40-byte push constants).
  - Compiled SPIR-V headers in `dm/gfx/vk_android/bcn_spv/` (`s3tc`, `rgtc`, `bc6`, `bc7` + optional `*_iv`), built offline with `glslc` (no runtime shader compiler dependency).
  - Public API:
    - `int vka_bc_gpu_init(void)` — checks `VK_FORMAT_FEATURE_STORAGE_IMAGE_BIT` / compute limits; returns 0 on failure (safe fallback to CPU).
    - `void vka_bc_gpu_destroy(void)`
    - `int vka_bc_gpu_decode_buf(VkCommandBuffer cb, int nvn_fmt, VkBuffer src, VkDeviceSize src_off, uint32_t row_blocks, VkBuffer dst, VkDeviceSize dst_off, uint32_t w, uint32_t h)`
    - `int vka_bc_gpu_decode_img(...)` (optional `*_iv` path)
- **`dm/gfx/vk_android/vka_tex.c` (narrowly scoped hooks)**:
  - `fmt_of_slow()` / `vka_fmt_of()`: capability-gated format selection (preserving `RGBA8` / `RGBA16F` default until M9B/M9C validated; M9B adds format-specific `R8_UNORM/SNORM`, `R8G8_UNORM/SNORM`, `R8G8B8A8_SNORM` behind `DM_VK_MALI_BC_FMT_EXACT`).
  - `upload_()` / `upload_sparse_parts()`: when GPU decode is active and thresholded (`w * h >= min_px`), copy deswizzled/linear BCn blocks to `vka_scratch`, dispatch `vka_bc_gpu_decode_buf()` into output `vka_scratch` (or directly into `im->img` via `STORAGE_IMAGE`), insert compute->transfer/shader barrier, and `vkCmdCopyBufferToImage`.
  - `mali_bc_alias_sync_locked()`: replace synchronous `vcap_cb_run()` + CPU decode with GPU-to-GPU compute decode directly from `src->img` (or staging copy of `src->img`) into `dst->img`! Eliminates the 4–10s stall on alias textures.
- **`dm/gfx/vk_android/vka_exec.c`**:
  - `copy_bt()` (`to_tex == 1`): route eligible `OP_COPY_B2T` BCn uploads through `vka_bc_gpu_decode_buf()` instead of CPU `vka_bc_decode()`.

---

## 3. Resource Ownership, Cache Keys & Synchronization

- **Ownership**: Decoded `VkImage` remains owned by `vka_img` in `g_live` (`vka_tex.c`); transient BCn input/output `vka_span` buffers come from `vka_scratch()` (already fence-retired per submission).
- **Cache Keys & Generation Tracking (M9D)**:
  - Key decoded texture cache by `(guest_addr, size, nvn_fmt, levels, layers, generation)` where `generation` increments on `nvn_dirty` page fault, `g_gw` write, `WriteTexels`, or `bc_alias_match` write.
  - Eliminate repeated full-surface decodes when `im->stamp` / `cgen` confirms no guest page in `[mem, mem + L.size)` changed.
  - For `ST_TRACK` BCn textures (`upload_bands_tracked` / `vka_tex_write_region`), enable **band-level** (`y0..y1`) GPU/CPU decode instead of forcing whole-image decode.
- **Synchronization**:
  - CPU writes BCn blocks to `vka_scratch` (host-visible coherent/flushed) -> `VK_PIPELINE_STAGE_HOST_BIT` (implicit on `vkQueueSubmit`) -> `vkCmdDispatch` (`COMPUTE_SHADER_BIT`).
  - `VK_PIPELINE_STAGE_COMPUTE_SHADER_BIT` (`SHADER_WRITE_BIT`) -> `VK_PIPELINE_STAGE_TRANSFER_BIT` (`TRANSFER_READ_BIT`) buffer barrier before `vkCmdCopyBufferToImage` (or `SHADER_WRITE_BIT -> ALL_COMMANDS` image barrier if `*_iv` direct image write is used).
  - Never issue `vkQueueWaitIdle` or synchronous `vcap_cb_run()` on the replay thread.

---

## 4. Format Semantics & Compressed Output Restrictions (M9C)

In addition to **ASTC 4x4** (`leegao/bcn_layer` & `BOTWRecompAndroid/bc1_astc.c`), expanded research (`WinlatorMali` `leegao_bcn.tzst` / `BCNConfigDialog.java:18`) confirms that **equal-block-size native Mali compressed formats** (`ETC2_R8G8B8` 8 B/block for BC1, `EAC_R11` 8 B/block for BC4, `EAC_R11G11` 16 B/block for BC5, `ASTC_4x4` / `ETC2_RGBA8` 16 B/block for BC2/3/7) achieve true 1:1 native-BCn memory footprint without `RGBA8` 4x–8x expansion. These remain **sampled-only** candidates for M9C/M9E once validated.

| NVN Format | Uncompressed Target (M9B Exact) | ASTC 4x4 Eligible (M9C)? | Equal-Size Native Mali Target (Future M9C Eval) | Notes |
|---|---|---|---|---|
| `BC1` (`0x41,0x42,0x45,0x46`) | `R8G8B8A8_UNORM` / `SRGB` | **Yes** (if sampled-only) | `ETC2_R8G8B8` / `A1` (8 B/blk) or `ASTC_4x4` | `bc1_astc.c` lossless path or GPU |
| `BC2` (`0x43,0x47`) | `R8G8B8A8_UNORM` / `SRGB` | **Yes** (if sampled-only) | `ASTC_4x4` / `ETC2_R8G8B8A8` (16 B/blk) | Explicit 4-bit alpha |
| `BC3` (`0x44,0x48`) | `R8G8B8A8_UNORM` / `SRGB` | **Yes** (if sampled-only) | `ASTC_4x4` / `ETC2_R8G8B8A8` (16 B/blk) | Interpolated alpha |
| `BC4_UNORM` (`0x49`) | `R8_UNORM` | Optional (quality check) | `EAC_R11_UNORM` (8 B/blk) | Single channel |
| `BC4_SNORM` (`0x4A`) | `R8_SNORM` | **No** (UNORM ASTC breaks sign) | `EAC_R11_SNORM` (8 B/blk) | Keep `R8_SNORM` until EAC evaluated |
| `BC5_UNORM` (`0x4B`) | `R8G8_UNORM` | Optional (normal-map check) | `EAC_R11G11_UNORM` (16 B/blk) | Two-channel RG; watch Z reconstruction |
| `BC5_SNORM` (`0x4C`) | `R8G8_SNORM` | **No** (UNORM ASTC breaks sign) | `EAC_R11G11_SNORM` (16 B/blk) | Keep `R8G8_SNORM` until EAC evaluated |
| `BC6H` (`0x4F,0x50`) | `R16G16B16A16_SFLOAT` | **No** (LDR ASTC clips HDR) | `ASTC_4x4_SFLOAT_BLOCK` (if `ASTC_HDR` supported) | Keep `RGBA16_SFLOAT` by default |
| `BC7` (`0x4D,0x4E`) | `R8G8B8A8_UNORM` / `SRGB` | **Yes** (if sampled-only) | `ASTC_4x4` (16 B/blk) | High-quality color/alpha |

**ASTC hard exclusions**: Render targets (`bcrt_attach`), `NVN_TEXTURE_FLAGS_IMAGE` (`STORAGE_BIT`), `bc_alias_match` targets, 3D textures (unless `ASTC` 3D verified), and any format requiring `SNORM` or `SFLOAT` range.

---

## 5. Feature Flags & Fallback Conditions

- `DM_VK_MALI_BC_DECODE`: `0` = legacy CPU (`default` in M9B until validated), `1` = GPU compute, `2` = Auto (size/format thresholded).
- `DM_VK_MALI_BC_OUT`: `0` = uncompressed (`default`), `1` = ASTC 4x4 (M9C, eligible sampled textures only).
- `DM_VK_MALI_BC_FMT_EXACT`: `0` = legacy `RGBA8` (`default`), `1` = exact `R8`/`R8G8`/`SNORM` formats.
- `DM_VK_BC_PROF`: `0` = off (`default`), `1` = aggregated BCn workload counters.
- **Automatic fallback to CPU**: Unsupported Vulkan format/usage, `w * h < threshold` (e.g. `< 64x64` where dispatch overhead exceeds CPU decode), pipeline creation failure, or non-eligible target flags.
