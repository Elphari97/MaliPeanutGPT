# M11R — BOTW Rendering Fix Candidates (Track A)

**Target Symptom in MaliPeanutGPT (`M11A`/`M11B`, `01007EF00011E000-20261203-203829.log`)**:
- Link and Shrine of Resurrection geometry render as **pitch-black silhouettes** (with small orange speckles on Link), while **depth, blue fog, blue particles, and HUD render normally**.
- `M11B` proved `bcrt_flush()` (`4` `32x32` BC4 hits) and `DM_VK_MALI_BC_DECODE=0` are **not** the cause of the black silhouettes, and `tid == 0` deferred texture binds were `0`.

---

## Candidate 1 (P0 — Primary Root-Cause Match): Duplicate Color Attachment Slot Deduplication (`pass_dup_null`)

- **External Source**: `BOTWRecompAndroid` (`f148bf57`), `runtime/nvn/vulkan/exec.c` (`begin_pass()`, L2674–2687; `draw_()`, L8575) and `docs/ANALISE-DRIVER-PADRAO-2026-10-21.md` (L186–197).
- **Original Problem**: On tile-based GPUs (originally diagnosed on Qualcomm stock driver, equally fatal on ARM Mali TBDR), BOTW's G-buffer pass rendered **Link in black silhouette and the scene with only fog**.
- **Verified Root Cause**:
  1. BOTW's G-buffer pass binds the **same texture image** into **two color attachment slots** simultaneously: albedo (`format 0x38`) in slots `1` and `2`, and normals (`format 0x25`) in slots `3` and `4`.
  2. The game draws with a channel write mask (`f0f0f0ff`) that writes only **one** slot of each pair.
  3. Under Vulkan, binding the same `VkImageView` / subresource to two color attachments in the same render pass with `STORE_OP_STORE` is undefined behavior. On a TBDR GPU, each color slot allocates its own tile buffer; at pass end, **both** slots store back to memory, and the masked/unwritten slot (containing stale/zero tile data) writes back **last**, erasing the written albedo and normals.
  4. Without albedo and normals, the subsequent deferred lighting/composite pass outputs black geometry (`Link` + Shrine walls), while forward-rendered blue fog, particles, depth, and HUD render normally.
- **Exact Mechanism in `BOTWRecompAndroid`**:
  - In `begin_pass()` (`exec.c:2678-2687`), loop `i = 1..ncolor-1`, `j = 0..i-1`: if `ca[j].imageView == ca[i].imageView`, check `(st.channel_mask >> (i*4)) & 0xF` vs `(st.channel_mask >> (j*4)) & 0xF`. Keep the written slot, set the dropped slot to `VK_NULL_HANDLE` / `VK_FORMAT_UNDEFINED`, and record `pass_dup_null |= 1u << drop`.
  - In `draw_()` (`exec.c:8575`), if a subsequent draw writes to any bit in `pass_dup_null`, mark `st.rt_dirty = true` to split the render pass.
- **MaliPeanutGPT Gap**: `dm/gfx/vk_android/vka_draw.c` (`rp_begin()`, L795–837) binds all `rt->color[0..n-1]` without checking for duplicate `imageView`s.
- **Applicability & Risk**: **Direct, minimal, zero regression risk to FC27** (only triggers when the exact same `VkImageView` appears in >=2 color slots of the same pass). **Single highest-priority M11C candidate.**

---

## Candidate 2 (P1 — Water/Heightfield Correctness): Software Linear Filtering Fallback (`slin`)

- **External Source**: `BOTWRecompAndroid` commit `a106b0c` (`runtime/nvn/vulkan/exec.c`, `textures.c`, `maxwell/translate.c`).
- **Original Problem**: `VK_FORMAT_R16G16B16A16_UNORM` (NVN `0x2a`) lacks `VK_FORMAT_FEATURE_SAMPLED_IMAGE_FILTER_LINEAR_BIT` on Mali-G925. Nearest-filter fallback smears shoreline texel heights across BOTW's 64x64 water clipmap passes, causing phantom water volumes near Dueling Peaks Stable.
- **Mechanism**: Emulate 1/256-quantized bilinear filtering via `texelFetch` in shader variants for 2D / 2D-array non-shadow, non-integer slots requesting linear filtering on HW-unsupported formats.
- **MaliPeanutGPT Gap**: `vka_tex.c:5307` falls back to `VK_FILTER_NEAREST`.
- **Recommendation**: Target **M11D/M11E** after M11C restores 3D G-buffer rendering.

---

## Candidate 3 (P1 — Write-Back RT Coherence): Upload Non-BCn CPU-Backed RTs Before `LOAD_OP_LOAD`

- **External Source**: `BOTWRecompAndroid` commit `7077d56` (`exec.c:2244-2395`, `textures.c`).
- **Mechanism**: If a render target is still CPU-owned (`!gpu_owned`) when attached to a pass with `LOAD_OP_LOAD` (or partial clear), upload its guest-memory contents before `vkCmdBeginRendering` / `vkCmdBeginRenderPass`.
- **MaliPeanutGPT Status**: `M11B` implemented this for `bcrt_attach()` (`mali_bc_dec`), but non-BCn targets in `rp_begin()` should be audited in **M11C/M11D**.

---

## Candidate 4 (P1 — Depth Sampling UB): Non-Comparison Sampler Variant (`vk_sampler_plain`)

- **External Source**: `BOTWRecompAndroid` (`docs/ANALISE-DRIVER-PADRAO-2026-10-21.md:194`, `textures.c`).
- **Mechanism**: Sampling a depth texture with a non-comparison `texture()` lookup using a `VkSampler` with `compareEnable = VK_TRUE` is undefined in Vulkan; force `compareEnable = VK_FALSE` when the shader binding is non-shadow.
- **Recommendation**: Audit `vka_tex.c` sampler selection in **M11D**.

---

## Ruled-Out / Lower-Priority Candidates

- **`rt_kind_key` Narrow Integer RT Saturation (`86ac04d`)**: Already implemented in MaliPeanutGPT (`M4B`, `DM_VK_RT_NARROW=1`).
- **`bcrt_flush()` BC4 Shadow Target (`test_bc_shadow.c`)**: Already implemented and verified in `M11B` (`addr_fail 4 -> 0`).
- **Arm Erratum 3787671 (`e5593e5`)**: Affects Mali `r42–r47`; target device is `r49p1` (deferred to Driver Compatibility).
