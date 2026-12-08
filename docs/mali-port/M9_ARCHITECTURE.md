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

## 4. Format Semantics & Adaptive Texture Transcoding (M9C)

In M9C (**Adaptive Texture Transcoding**), instead of forcing every BCn texture into uncompressed `RGBA8` (4x–8x memory expansion) or a single ASTC 4x4 target, eligible **sampled-only** textures will be evaluated for **equal-block-size native Mali compressed targets** where correctness, quality, encoder availability, and performance justify them:

| NVN Format | Uncompressed Target (M9B Exact) | M9C Adaptive Transcode Candidate | Block Size Match | Notes |
|---|---|---|---|---|
| `BC1 RGB` (`0x41,0x45`) | `R8G8B8A8_UNORM` / `SRGB` (A=255) | `ETC2_R8G8B8_UNORM` / `SRGB` | 8 B/blk (1:1) | Opaque; zero alpha expansion |
| `BC1 RGBA` (`0x42,0x46`) | `R8G8B8A8_UNORM` / `SRGB` | `ETC2_R8G8B8A1_UNORM` / `SRGB` | 8 B/blk (1:1) | Punch-through 1-bit alpha |
| `BC2` / `BC3` (`0x43,0x44,0x47,0x48`) | `R8G8B8A8_UNORM` / `SRGB` | `ASTC_4x4` or `ETC2_R8G8B8A8` | 16 B/blk (1:1) | Full 8-bit / 4-bit alpha |
| `BC4` (`0x49,0x4A`) | `R8G8B8A8_UNORM` / `SNORM` | `EAC_R11_UNORM` / `EAC_R11_SNORM` | 8 B/blk (1:1) | Preserves UNORM/SNORM sign |
| `BC5` (`0x4B,0x4C`) | `R8G8B8A8_UNORM` / `SNORM` | `EAC_R11G11_UNORM` / `EAC_R11G11_SNORM` | 16 B/blk (1:1) | Preserves UNORM/SNORM normal maps |
| `BC6H` (`0x4F,0x50`) | `R16G16B16A16_SFLOAT` | `ASTC_4x4_SFLOAT_BLOCK` (HDR only if verified) | 16 B/blk (1:1) | Keep `RGBA16_SFLOAT` unless HDR encoder & driver `ASTC_HDR` verified |
| `BC7` (`0x4D,0x4E`) | `R8G8B8A8_UNORM` / `SRGB` | `ASTC_4x4_UNORM` / `SRGB` | 16 B/blk (1:1) | High-quality color/alpha |

**ASTC hard exclusions**: Render targets (`bcrt_attach`), `NVN_TEXTURE_FLAGS_IMAGE` (`STORAGE_BIT`), `bc_alias_match` targets, 3D textures (unless `ASTC` 3D verified), and any format requiring `SNORM` or `SFLOAT` range.

---

## 5. Feature Flags & Fallback Conditions

- `DM_VK_MALI_BC_DECODE`: `0` = legacy CPU (`default` in M9B until validated), `1` = GPU compute, `2` = Auto (size/format thresholded).
- `DM_VK_MALI_BC_OUT`: `0` = uncompressed (`default`), `1` = ASTC 4x4 (M9C, eligible sampled textures only).
- `DM_VK_MALI_BC_FMT_EXACT`: `0` = legacy `RGBA8` (`default`), `1` = exact `R8`/`R8G8`/`SNORM` formats.
- `DM_VK_BC_PROF`: `0` = off (`default`), `1` = aggregated BCn workload counters.
- **Automatic fallback to CPU**: Unsupported Vulkan format/usage, `w * h < threshold` (e.g. `Auto` `DM_VK_MALI_BC_MIN_PX=65536`), pipeline creation failure, scratch allocation failure, or dispatch failure.
- **Mali CSF Synchronization Note (M9B-3)**: Between `vkCmdDispatch` and `vkCmdCopyBufferToImage` in `vka_bc_gpu_dispatch()`, a global `VkMemoryBarrier` (`COMPUTE_SHADER_BIT -> TRANSFER_BIT | HOST_BIT`) is required on Mali `v1.r49p1` CSF; sub-range `VkBufferMemoryBarrier` on small sub-allocated `vka_scratch` buffers caused stale cache-line reads on `< 65,536 px` / tail-mip uploads.
- **Active Call Sites (M9U / `v0.1.10-1`)**: `upload_()`, `upload_sparse_parts()`, and `copy_bt()` (`to_tex` only) are integrated; `mali_bc_alias_sync_locked()` (called from `bc_sync_flush_locked()` on `dst->mali_bc_dec`) remains on CPU pending M9B-4 GPU alias integration.
