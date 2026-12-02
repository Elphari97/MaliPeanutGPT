# M9B-4 — Architecture: GPU BCn Alias Synchronization (Gemini Native Implementation)

## 1. Problem & Root Cause

On stock Mali-G925 (Android 17, driver `v1.r49p1-03bet0`), block-compressed formats (`BC1..BC7`) are decoded into `VK_FORMAT_R8G8B8A8_UNORM` / `_SRGB` / `_SNORM` / `R16G16B16A16_SFLOAT` images (`dst->mali_bc_dec = 1`). When guest code writes raw BCn blocks into an uncompressed alias image (`src`, e.g., `NVN_FORMAT_RG32UI` or `NVN_FORMAT_RGBA32UI`) sharing the same guest storage (`src->mem == dst->mem`) via GPU draws or copies, `bc_sync_flush_locked()` must synchronize `src -> dst`.

Upstream `v0.1.10-1` (`ee7947e0`) introduced dirty-rectangle tracking (`bc_rect`, `bc_ent.r[8]`, `vka_img_written_rect`) and selective read-triggered flushing (`bc_sync_reads()` in `vka_draw.c`). However, the M9U legacy Mali handler (`mali_bc_alias_sync_locked()`):
1. Submitted an out-of-order helper command buffer (`vcap_cb_begin()` / `vcap_cb_run()`), reading **stale** `src->img` contents whenever `src` was written in the same unsubmitted replay command buffer `cb`.
2. Performed synchronous CPU readback + decode over **every** mip and layer of `dst` instead of only the dirty rectangles (`ent.r[]`), stalling on large atlases (e.g., `4488x4488` synthetic BC1).
3. Did not use `vka_bc_gpu_dispatch()` (compute decode) for GPU-to-GPU alias synchronization.
4. Allowed `same_shape()` (`vka_tex.c`) to falsely match distinct BCn formats (`BC3` `0x44` vs `BC7` `0x4D`) sharing guest memory because both map to `VK_FORMAT_R8G8B8A8_UNORM`.

## 2. Design Principles & Safety Gates

- **Default-OFF Staging Switch**: Gated behind `V.mali_staging && VKA_ENV("DM_VK_MALI_BC_ALIAS", 0)` (`mali_bc_alias_on()`). When `0`, legacy `mali_bc_alias_sync_locked()` and upstream behavior remain untouched.
- **Adreno / Turnip Preservation**: `dst->mali_bc_dec` is `0` when `!V.mali_staging`; Adreno/Turnip continues to use `vkCmdCopyImage` unchanged.
- **No `abort()` on Unsupported Cases**: Unsupported shapes (`3D`, `MSAA`, compressed `src`, format mismatch, `VkDeviceMemory` physical overlap, scratch exhaustion) log once via `VRED_ONCE`, increment `g_bc_alias.failures` / `g_bc_alias.fallback[]`, and leave `dst->gpu_owned` unset rather than aborting.
- **Bindless & Same-CB Read Flushing**: `bc_sync_reads()` (`vka_draw.c`) sets `pool = 1` when `mali_bc_alias_on()` is active, matching any live `dst->mali_bc_dec` alias over `src->mem` in `bc_sync_src_matches_reads_locked()` even for bindless texture-pool reads.

## 3. Same-CB Copy-Decode-Copy & Fallback Pipeline

Inside `mali_bc_alias_ordered_locked(VkCommandBuffer cb, const bc_ent *ent, vka_img *dst)` (`dm/gfx/vk_android/vka_tex.c`):

```
[vka_barrier(cb) from bc_sync_flush_locked]
   |
   +-- Zero-shared dst guard: if (dst->m.z) img_own(dst, cb)
   +-- Clip ent->r[] (or full mips) via vka_bc_alias_clip() -> bc_alias_reg_t[]
   +-- Per-region mode selection: vka_bc_gpu_want() + compute limits + vka_scratch()
   |
   +-- [CPU-fallback regions (mode=0 or Auto/limits/pipeline/scratch fallback)]
   |     1. Batch vkCmdCopyImageToBuffer(cb, src->img -> vcap_hbuf)
   |     2. vka_rp_bc_alias_readback(cb): explicit TRANSFER_WRITE -> HOST_READ barrier
   |        (independent of DM_VK_BAR_SCOPED), vka_up_flush(), bounded vka_hang_ns() fence wait,
   |        reset + re-begin cb, vka_draw_cb_switch(cb), vka_gbar_cb(cb)
   |     3. Decode each region with vka_bc_decode_alias(..., dst_snorm)
   |     4. WAW overlap barrier if earlier region wrote overlapping (lv, ly, px)
   |     5. vkCmdCopyBufferToImage(cb, scratch -> dst->img, {px.x, px.y}, {px.w, px.h})
   |
   +-- [GPU regions (mode=1 or Auto >= DM_VK_MALI_BC_MIN_PX)]
         1. Batch vkCmdCopyImageToBuffer(cb, src->img, {blk.x, blk.y}, {blk.w, blk.h} -> s_in)
         2. Global VkMemoryBarrier(TRANSFER_WRITE -> COMPUTE SHADER_READ)
            (avoids Mali r49p1 CSF sub-range cache-line hazards)
         3. vka_bc_gpu_dispatch(cb, dst->d.format, s_in -> s_out, px.w, px.ph, 1, blk.w, blk.h)
            (includes global COMPUTE SHADER_WRITE -> TRANSFER_READ | HOST_READ barrier)
         4. WAW overlap barrier if earlier region wrote overlapping (lv, ly, px)
         5. vkCmdCopyBufferToImage(cb, s_out -> dst->img, {px.x, px.y}, {px.w, px.h})
   |
   +-- Set dst->gpu_owned = 1 only if all regions succeeded
```

## 4. Geometry & Format Correctness

- **Pure-C Geometry (`dm/gfx/vk_android/vka_bc_alias.h`)**: `vka_bc_alias_clip()` maps block rects `(bx, by, bw, bh)` to clipped texel rects `(px, py, pw, ph)` for edge blocks (`13x7` -> right block `(3,0)` clips to `pw=1, ph=4`) and mip tails (`3x1`). Because `ceil(pw / bw_fmt) == bw` and `ceil(ph / bh_fmt) == bh` always hold, both `vka_bc_gpu_dispatch` and `vka_bc_decode_alias` process tightly packed blocks while `vkCmdCopyBufferToImage` preserves all texels outside `[px, px+pw) x [py, py+ph)`.
- **`vka_bc_decode_alias()` (`vka_bc_dec.cpp`)**: Forces `A=255` on opaque `BC1_RGB` (`0x41`, `0x45`) and `A=127` on `SNORM` (`0x4A`, `0x4C`) so CPU fallback matches GPU compute output.
- **`same_shape()` Guard (`vka_tex.c`)**: `nvn_bc_unorm_key()` prevents cross-format texture cache aliasing (`BC3` vs `BC7` vs `RGBA8`) over shared guest memory while still allowing UNORM/sRGB pair sharing.
