# M11B — BCn Render Target Correctness Report

**Branch**: `m11-operation-hyrule`
**Checkpoint**: `m11b-bcrt-validated` (built on `m9c-dpp-validated` / `dbca7b24`)
**Device**: Xiaomi 15T Pro (`2506BPN68G`), ARM Mali-G925-Immortalis MC12, Stock Vulkan 1.3.278 (`DM_VK_MALI_STAGING=1`)
**Test App**: `dev.nxnative.peanutmali.m9b4.test` (`0.8-m11b-bcrt`, `F978A918...`)

---

## 1. Key Findings

- **`bcrt` `addr_fail` reduced from `4` to `0`**: `M11A bcrt_diag` moved from `att=4 fl_mali=4 fl_nomali=0 addr_ok=0 addr_fail=4 skip=0` to `att=4 fl_mali=4 fl_nomali=0 addr_ok=4 addr_fail=0 skip=0` with `0` new `[RED]` errors.
- **BOTW visual corruption remains unchanged**: Link and the Shrine of Resurrection still appear as pitch-black silhouettes (with small speckles on Link) while blue fog, particles, and HUD render, confirming `bcrt` (`4` `32x32` `0x49` BC4 render-target hits) is not the sole cause of BOTW's dark 3D scene.
- **CPU/GPU BCn decoding produces identical visual results**: Step 0 (`0.8-m11b-step0`, `DM_VK_MALI_BC_DECODE=0`, log `01007EF00011E000-20261203-205921.log`) produced the exact same visual output as `DM_VK_MALI_BC_DECODE=1`.
- **No `tid == 0` placeholders were observed**: `M11B_STEP0 tex_diag` recorded `defer(calls=0 cpugpu=0 plat=0 fail=0 h0=0 hnz=0) desc(tot=0 tid0=0 noview=0 ph=0)` in BOTW because every `VK_DESCRIPTOR_TYPE_COMBINED_IMAGE_SAMPLER` binding took the `r[i].tid > 0` fast path in `vka_draw.c`.
- **Non-zero texture IDs may still reference incorrect or stale resources**: `r[i].tid > 0` only proves a non-zero handle was resolved, not that the underlying texture image/view/contents are valid for the pass.
- **FC27 passed the short regression test, but full-match validation remains pending**: `0100C49025D3E000-20261203-210927.log` ran cleanly at `58.4–60.1 fps` in menu/loading with `0` `bcrt` hits, `0` crashes, and `0` new `[RED]` errors; full-match validation is still pending.

---

## 2. Implemented Backend Fix (`dm/gfx/vk_android/vka_draw.c`)

- **Root cause of `addr_fail=4`**: Under `DM_VK_MALI_STAGING=1` with `DM_VK_PLACE_LAZY`, `im->mem` for BCn-decoded textures was not placed in `g_sg`; `im->mem` also stores Switch block-linear swizzled blocks rather than linear blocks, and `bcrt_flush()` never updated the sampled image `im->img`.
- **Preserved Mali-gated fix (`im->mali_bc_dec == 1` only; non-Mali path untouched)**:
  - **`bcrt_attach()`**: Seeds `sh->img` from CPU-uploaded block-linear guest memory (`nvn_deswizzle`) when `im->mem && !im->vpool && !im->gpu_owned` (and non-linear) so `LOAD_OP_LOAD` and partial updates preserve existing blocks.
  - **`bcrt_flush()`**: Copies `sh->img` into a scratch `VkBuffer`, decodes via `vka_bc_gpu_dispatch()`, respects `im->mali_astc_out && !is3d` (`vka_astc_encode_and_copy()` with `vka_tex_demote_astc()` fallback), copies decoded texels into `im->img` at `(lv, l0..l0+nl-1)` (2D/Array/Cube and 3D `zoffset`), emits `vka_barrier(g_cb)`, and marks `vka_img_written(im)`.

---

## 3. Remaining Investigation Candidates & Next Milestone

1. **Deferred texture binding and handle resolution**: Inspect how `nvnCommandBufferBindTexturesDeferred` is recorded/replayed (`hle_nvn.c` / `dm/gfx/nvn/` / `vka_draw.c`), why `b->defer` was `0` in `OP_BIND_TEX`, and whether non-zero `tid`s point to stale/dummy/zeroed textures.
2. **G-buffer, `format 0x25`, render-target coherence, and deferred-lighting composite passes**: Inspect BOTW's G-buffer attachments, `format 0x25` linear GPU writes, and composite shader inputs/outputs.

- **Next Milestone**: **M11R — External Mali Architecture Research**, investigating `BOTWRecompAndroid` and `TOTKDroid` before proceeding with **M11C**.
- **Separate Unresolved**: Stray (`010075101EF84000`) light/brightness flickering ("nháy sáng") and repeated BCn decoding (`M9B bcprof` `rep` counts).
