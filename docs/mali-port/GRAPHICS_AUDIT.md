# MaliPeanutGPT — Graphics, Shader & Presentation Audit

Updated: `2026-11-26` (Phase 03 read-only audit against `719d4f7` and `aad5e71` / `mali-port-dev`).

## 1. Key Question: Can the Current APK Enter Gameplay While Skipping Most Graphics Work?

**YES — structurally, yes.** Even if large portions of rendering fail, skip, or produce black/empty output, EA SPORTS FC 27 (`0100C49025D3E000`) continues advancing frame-by-frame into menus and active matches for three verified reasons:

1. **Synchronization Primitives Execute Regardless of Drawn Pixels (`vka_exec.c:1933-1993`, `vka_draw.c:59-64`)**:
   - In `exec()`, `OP_SIGNAL_EVENT` (`lines 1940-1941`), `OP_FENCE_SYNC` (`line 1964`), `OP_REPORT_COUNTER` (`lines 1949-1963`), `OP_WAIT_EVENT` / `OP_WAIT_SYNC` (`lines 1942-1948`), and `vka_present_*` all complete on schedule even when draws or dispatches are skipped.
   - As `vka_draw.c:62` explicitly logs when `!draws_on()`: *"events, counters and fences still signal"*. Game threads waiting on NVN syncs or events unblock normally and advance game state/simulation.
2. **Per-Draw Skip & Fallback Paths Keep Submitting (`vka_draw.c`)**:
   - `draw_body()` (`line 2678`), `vka_dispatch()` (`line 3599`), `rp_begin()` (`line 2860`), `vka_gfx_pipeline()` async cache misses (`line 2937`), `vka_cs_pipeline_frame()` / `img_retype()` async misses (`lines 3615, 3633`), and `bind_sets()` (`line 2987`) increment `g_skipped` and `return` without halting execution or faulting.
   - Missing vertex streams bind `g_zero.buf` (`line 2119`); missing texture views bind `placeholder()` or `g_null_view` (`line 1729`; `vka_tex.c:3563`); skipped `bcrt_flush()` textures retain stale/blank `im->img` while marking `gpu_owned = 1`.
3. **Host Code Decoupled from GPU Output**:
   - Frostbite's game logic runs natively on ARM64 CPU; the only GPU->CPU feedback checks (`OP_REPORT_COUNTER` occlusion/timestamps, `nvnSyncWait`) continue receiving plausible/completed timeline signals from `vka_exec.c`.

---

## 2. Subsystem-by-Subsystem Graphics Audit

### 2.1 Capability & Readiness Checks (`vka_readiness.c`, `vka_dev.c`)

- **No Mali Capability Probing (`vka_readiness.c`)**: Unchanged since `719d4f7`. Reports `memory.placedUsable=0`, `memory.fdAlias=0`, `feature.textureCompressionBC=0` (expected on Mali-G925), `limit.subgroupSize=16`. It does not surface whether `DM_VK_MALI_STAGING=1` requirements are met (e.g., `shaderStorageImage*`, `fragmentStoresAndAtomics`, `extendedDynamicState`, `pushDescriptors`, `vertexInputDynamicState`, `nullDescriptor`, `drawIndirectCount`).
- **Silent Log Downgrades**:
  - `vka_dev.c:426-429`: downgrades `[RED]` missing placed memory to `VLOG` under `DM_VK_MALI_STAGING=1`.
  - `vka_tex.c:150-151`: downgrades `[RED]` unsupported hardware BC format to `VLOG("...sampled as null/unbound")` if a BC `VkFormat` hits the `fmt_of_slow` error path on `V.mali_staging`.

---

### 2.2 Draw & Dispatch Gating (`vka_draw.c`, `vka_pso.c`)

| Mechanism | Location | Audited Behavior | Classification / Impact |
|---|---|---|---|
| **Global draw/dispatch gate** | `vka_draw.c:59-64` (`draws_on`) | Enabled only if `g_force_draws`, `DM_VK_DRAW=1`, `V.placed`, `V.fd_alias`, or `V.mali_staging`. | If launched without `DM_VK_MALI_STAGING=1` in `env.txt`, **100% of draws and dispatches are skipped** while the game runs to gameplay! |
| **Async PSO warm-up skips** | `vka_draw.c:2925-2937, 3613-3615, 3632-3633`, `vka_pso.c` | When `DM_VK_PSO_ASYNC` / `DM_VK_CS_ASYNC` is active (default), missing pipelines for fullscreen/post/3D draws (`>64x64`, not write-tracked by `vkps_why`) and compute/retyped compute pipelines return `VK_NULL_HANDLE` and **skip draws/dispatches** until background worker threads finish compiling. | Cold boots or shader-heavy menu/match transitions drop initial UI, intro, or terrain draws unless `DM_VK_PSO_ASYNC=0` or a warmed pipeline cache is already saved. (Note: compute indirect-dispatch/one-time setup dispatches skipped here leave buffers stale per `vka_pso.c:2055-2056`!) |
| **MDI Indirect-Count Multi-Draw** | `vka_draw.c:2630-2648, 3178, 3218` | `vka_mdi_gpu()` dispatches `vkCmdDrawIndirectCount` / `vkCmdDrawIndexedIndirectCount` via `mdi_ranges()` -> `vka_addr(...)`, **without calling `vka_mali_sync_to_gpu` on `ind` or `cnt` (`mdi`)** and without supporting virtual pools. | If Frostbite batches instanced field/crowd/stadium geometry using NVN multi-draw indirect count and `V.draw_count == 1`, Mali GPU reads **unsynchronized shadow memory (zeros)** for count and draw args -> **0 vertices drawn invisibly**! |
| **Unsupported primitives / tessellation / 1D views** | `vka_draw.c:2767-2768`, `vka_tex.c:3435` | Unknown prim types and `PATCH_LIST` (tessellation if `V.tess == 0` / unimplemented) skip draws (`SKIP`); 1D texture views return `VK_NULL_HANDLE`. | Check Xiaomi 15T Pro readiness report to confirm `tessellationShader`, `geometryShader`, `logicOp`, `dualSrcBlend`, `idx8`, `depthClamp`, `fillModeNonSolid`. |
| **Empty / Null Descriptors & Zero Vertex Buffers** | `vka_draw.c:1695, 1729, 2119` | Binds `g_zero.buf` for unplaced vertex streams (`UNP_VERTEX`) and missing UBOs when `!V.null_desc`, `VK_NULL_HANDLE` when `V.null_desc`, and `placeholder()` when texture view fails without `null_desc`. | Silent visual corruption (missing geometry collapsed to origin `(0,0,0)` or black sampled textures) while draw counters appear normal. |

---

### 2.3 Texture Format Fallback & Software BCn Decoding (`vka_tex.c`, `vka_bc_dec.cpp`)

- **Format mapping (`vka_tex.c:133-147`)**:
  - `BC6H` (`0x4F`/`0x50`) -> `VK_FORMAT_R16G16B16A16_SFLOAT` (`8 bpb`, `1x1`).
  - `BC1..5, BC7` (`0x41..0x4E`) -> `VK_FORMAT_R8G8B8A8_UNORM` / `VK_FORMAT_R8G8B8A8_SRGB` (`4 bpb`, `1x1`).
  - `D24_UNORM_S8_UINT` -> `D32_SFLOAT_S8_UINT` and `X8_D24` -> `D32_SFLOAT` if D24 unsupported (`lines 130-131`, upstream).
- **BC4/BC5 Channel Expansion (`vka_bc_dec.cpp:109-143`)**:
  - BC4 expands `(v, 0, 0, 255)`, BC5 expands `(u, v, 0, 255)`, matching Vulkan `BC4`/`BC5` sampling semantics.
- **Uncompressed RT & Format List Expansions (`vka_tex.c:581-626`, `vka_fmtlist.h`)**:
  - Adds `VK_IMAGE_USAGE_STORAGE_BIT` proactively for uncompressed `kind <= 2` textures `>= 960x540` (`rt_storage`) if hardware supports `STORAGE_IMAGE_BIT`.
  - Raises `VKFL_MAX` to `8` and appends `R8G8B8A8_UNORM`, `B10G11R11_UFLOAT_PACK32`, `A2B10G10R10_UNORM_PACK32`, `R32_SFLOAT`, `B8G8R8A8_UNORM` to 4-byte RTs/storage images so `same_shape()` shares images across formats instead of splitting into separate empty images.
  - Adds `VK_IMAGE_CREATE_EXTENDED_USAGE_BIT` whenever `STORAGE_BIT` and `MUTABLE_FORMAT_BIT` coexist.
  - **Risk**: Notice `rt_storage`, `cand_4b`, and `EXTENDED_USAGE` are **not gated behind `V.mali_staging`**, modifying Adreno/Turnip behavior too (`mali.md` Rule 2 violation / regression risk on Adreno UBWC).
- **Linear Stride Alignment (`vka_tex.c:1187-1189, 2523-2525, 2550-2552`)**:
  - Also ungated by `V.mali_staging`! Defaults stride to 128-byte alignment for `LINEAR_RENDER_TARGET` or 32-byte alignment otherwise when `im->d.stride == 0 && d->stride == 0`.

---

### 2.4 Render Targets & the Broken `mali_bc_dec` Render-Target Loop (`vka_draw.c`, `vka_tex.c`)

This is a **confirmed, severe rendering defect** in `aad5e71`:

1. **`bcrt_attach()` + `bcrt_flush()` Incomplete Loop (`vka_draw.c:495-552`)**:
   - Frostbite (and Switch engines) render mipmaps / compressed BC blocks on the GPU via an uncompressed uint view (`has_cview[i] && set_format`, e.g., `RGBA32UI`/`RG32UI`) targeting memory backed by a BC texture (`im->mali_bc_dec == 1`).
   - `bcrt_attach()` skips initial `im->img -> sh->img` copy when `im->mali_bc_dec` (`line 515`), leaving `sh->img` uninitialized/zero on partial passes (`LOAD_OP_LOAD`).
   - At pass end, `bcrt_flush()` (`lines 532-550`) copies compressed blocks from `sh->img` into shadow `VkBuffer b` (`vkCmdCopyImageToBuffer`), and immediately calls `vka_img_written(R.bc[k].im)`.
   - `vka_img_written()` sets `im->gpu_owned = 1` (`vka_tex.c`), **permanently preventing `vka_tex_prepare()` from re-uploading `im`**! Meanwhile:
     - `sh->img` is transient and is **never decoded into `im->img`**.
     - `vka_mali_sync_from_gpu` is **never called**, so guest RAM doesn't even get the compressed blocks from `b`.
     - **Result**: Every texture generated/encoded on the GPU via `bcrt` (e.g., Frostbite runtime-encoded lightmaps, decals, UI/menu atlases, terrain/banner mips) stays **all black / stale zeros or garbage** in `im->img`!
2. **Skipped `g_bc_sync` Alias Decode (`vka_tex.c:4037`)**:
   - Even when the game encodes BC blocks via a separate uncompressed render-target texture aliasing the same guest address (`bc_alias_match`, queued via `g_bc_sync`), `vka_tex_prepare()` (`line 4037`) explicitly skips `dst` if `dst->mali_bc_dec`: `if (... || dst->mali_bc_dec || ...) continue;`.
   - Again, neither `vka_mali_sync_from_gpu` nor CPU/GPU BC decode into `dst->img` happens!
   - *(Note: commit `6a4aafa` attempted to call `vka_tex_redo_img(im)` to re-decode from guest RAM, which caused a re-upload storm because guest RAM didn't have the GPU-written shadow buffer bytes — `b4322e6` reverted `vka_tex_redo_img` instead of fixing the shadow->guest/GPU-decode pipeline!)*

---

### 2.5 Texture Copies & Depth/Color Fallbacks (`vka_exec.c`, `vka_t2tpath.h`)

- **`CopyTextureToBuffer` Dropped on `mali_bc_dec` (`vka_exec.c:1062-1064`)**:
  - Silently skipped (`VRED_ONCE`). Any CPU readback of a BC texture (`mali_bc_dec`) fails cleanly without updating guest RAM or shadow buffer.
- **`t2t_color_draw()` Missing Y-Flip (`vka_exec.c:1397`)**:
  - `t2t_depth_draw()` (`lines 1234-1236`) flips viewport Y when `vka_origin_ll()` is true:
    `if (vka_origin_ll()) { vy += vh; vh = -vh; }`
  - `t2t_color_draw()` (`line 1397`) sets `VkViewport v = {(float)dr.offset.x, (float)dr.offset.y, (float)dr.extent.width, (float)dr.extent.height, 0, 1};` **without checking `vka_origin_ll()`**! When `t2t_color_draw` runs (whenever `!VK_FORMAT_FEATURE_BLIT_DST_BIT` on color target `<3` in `t2t_path`), the copied image is inverted vertically in lower-left origin mode, and `vka_view` reads `s->f` instead of texture view format `tsf`.
- **`t2t_depth_plane_copy()` Stencil Plane Behavior (`vka_exec.c:1259-1345`)**:
  - Handles 1:1 `D32_SFLOAT` <-> `D32_SFLOAT_S8_UINT` (and `D24` pair) depth aspect copy cleanly via `vka_scratch` (`4 * width * height * nz` bytes) and `vka_img_written(d)`.
  - However, when `d` is `D32_SFLOAT_S8_UINT`, stencil plane is left uncopied, and `copy_t2t` (`line 1488`) assumes no format/scaling conversion.
- **Unresolved `T2T_NONE` Cases (`vka_t2tpath.h:21-27`)**:
  - Scaled/mirrored/format-converting copies on compressed (`mali_bc_dec` actually has `bw=1`, wait: `tsf` is `RGBA8`, EXCEPT `tsf` vs `im->f` when uncompressed), integer (`kind 1, 2`), multisampled, or stencil (`kind >= 4`) textures return `T2T_NONE` and log `VRED_ONCE`.

---

### 2.6 Shader Translation, Subgroup Size = 16 & Descriptor Handling (`vka_shader.c`, `vka_bind.c`)

- **Subgroup=16 Single-Lane Rewrite (`vka_shader.c:39-63`)**:
  - Mali-G925 reports `subgroupSize = 16`. `sg_plan()` enforces `#define SG_OK(n) (sg == 64 ? ((n) == 32 || (n) == 64) : (n) == sg)`.
  - For shader libraries built for `64` lanes, `SG_OK(16)` is false across **all** stages (`vertex`, `fragment`, `compute`, `geometry`, `tess`), forcing every `DMSH_VK_F_SUBGROUP` shader through `single_lane()` (except `quad_shfl` for helper lanes).
  - *Risk*: While mathematically designed to preserve single-lane semantics (`SubgroupSize = 1`), any shader depending on cross-lane `ballot`/reduction semantics across a full warp (like culling/tile classification compute passes in Frostbite) runs vastly slower or can expose bugs in `vka_spv_single_lane` or `tabpool` / `tex_masks` / `img_retype` (`vka_shader.c:410-411`). Also, `g_one_lane_base` (`lines 85-96`) falls back from `SHUFFLE_LDS` to `MOD_BASE`, which assumes `MOD_BASE` is valid under `single_lane`.
- **Compute Storage Image / Texture Retyping (`vka_draw.c:1773-1797, 3262-3279`)**:
  - Relies on `vka_tex_id_class_rec()` matching the view format. If a `mali_bc_dec` texture's format changed to `R8G8B8A8` (`kind 0`), its class matches float/unorm; if a shader binds an integer view over a target, `cand_4b` (`vka_tex.c:601`) only lists `UNORM`/`FLOAT` formats (not `R32_UINT`), relying on `img_view_learn` + `img_storage_upgrade` (which fails if `im->holds - rb_holds > 1`, e.g., when held by present/framegen!).

---

## 3. Root-Cause Mapping to Reported FC 27 Symptoms

*Disclaimer: Actual on-device logs from `aad5e71` on Xiaomi 15T Pro have not yet been captured in this workspace (`BUILD_GUIDE.md` / `CURRENT_STATUS.md`). The mappings below link **verified code defects in `aad5e71`** to plausible causes of the reported visual symptoms, to be confirmed in Milestone 1 logs.*

| Reported Symptom (Prior Gemini APK) | Verified Code Defect Candidates in `aad5e71` | Confirmation Method (Milestone 1 Device Logs) |
|---|---|---|
| **Game continues executing without crashing** | `OP_SIGNAL_EVENT`, `OP_FENCE_SYNC`, `OP_REPORT_COUNTER` advance timeline & guest syncs independently of skipped draws/dispatches (`vka_exec.c:1940-1964`, `vka_draw.c:62`). | Check `draws` vs `skipped` counters and `[RED]` log lines in game log. |
| **Football pitch & players invisible; outlines only** | (1) **Virtual-pool VBO/IBO/SSBO desync**: `vka_gpu_addr_run` returns shadow buffer while `vka_mali_sync_ro(virtual_addr, ...)` silently misses (`sg_find`), leaving GPU reading **zeros** or stale data (`vka_draw.c:1309, 2126, 2323, 3214`); (2) **MDI un-synced args/count**: `mdi_ranges()` has zero `vka_mali_sync_to_gpu` (`vka_draw.c:2637`); (3) **Async PSO skips** (`vka_draw.c:2937, 3615`) or **>16 MiB SSBO/VBO clamp** (`vka_mem.c:1109, 1124`). Notice outline/wireframe/stencil/screen-space passes using direct physical buffers still render! | Enable `DM_VK_UNPLACED` counters, check `[vk] virtual pool buffer ... resolves to ...`, check `DM_VK_PSO_ASYNC=0` and `DM_VK_MDI_GPU=0` A/B toggles. |
| **Menus missing** | (1) `bcrt_flush()` (`vka_draw.c:532-550`) writes compressed blocks only to shadow buffer and sets `gpu_owned=1` while leaving `im->img` blank/stale; (2) `g_bc_sync` skips `dst->mali_bc_dec` (`vka_tex.c:4037`); (3) Compute/UI passes reading `mali_staging` GPU-written buffers back on CPU or via indirect args miss GPU->CPU sync; (4) `DM_VK_PSO_ASYNC` skipping menu pipelines. | Inspect `[vk] block-compressed render target` & `[vk] bc alias sync` logs, test `DM_VK_PSO_ASYNC=0` and `DM_VK_RT_LOG`. |
| **Banners and intro graphics black or striped** | (1) Missing/corrupted `bcrt_flush` or `g_bc_sync` BCn target updates; (2) `bcrt_attach` skipping initial `im->img -> sh->img` copy (`vka_draw.c:515`); (3) Linear stride misalignment if game passes unexpected padding (`vka_tex.c:2523-2525`); (4) `t2t_color_draw()` upside-down viewport if `vka_origin_ll()` (`vka_exec.c:1397`); (5) `CopyTextureToBuffer` skipped on `mali_bc_dec` (`vka_exec.c:1062`). | Capture `DM_NVN_CAPTURE` / `RT_LOG` of intro & banner passes and verify texture serials/strides. |

---

## 4. Recommended Phase 04+ Execution Order

1. **Milestone 1 (Device Baseline Capture)**: Run the Phase 02 `dev.nxnative.peanutmali.gpt` baseline APK (`8847425A...`) on Xiaomi 15T Pro with `DM_VK_MALI_STAGING=1`, capture `nxhost_vk_readiness` + full FC 27 log into menus and match, and record exact observed `[RED]`, `skipped`, `virtual pool buffer`, `bcrt`, and visual symptoms in `STATE.md`.
2. **Milestone 2 (Capabilities & Zero-Copy Gate)**: Inspect full Mali-G925 Vulkan extensions/properties/memory heaps (`VK_EXT_external_memory_host`, `AHardwareBuffer`, `HOST_CACHED`), update `vka_readiness.c` honestly without faking capabilities, and decide zero-copy vs Copy Mode.
3. **Milestone 3 (Memory & Sync Root Causes)**: Fix `vka_mali_sync_*` virtual-pool resolution (`nvn_sparse_run`), cache/16 MiB clamp, `join()`/`compact()`/`unplace()` hazards on `mali_mapped`, and add GPU->CPU coherency where needed.
4. **Milestone 4 (Graphics Root Causes)**: Fix `bcrt_attach`/`bcrt_flush` & `g_bc_sync` for `mali_bc_dec` (GPU or CPU re-decode into `im->img` without storming static textures), `mdi_ranges` sync, `t2t_color_draw` Y-flip, and any shader/PSO/subgroup issues confirmed by Milestone 1 logs. Also ensure experimental RT/stride changes in `vka_tex.c` respect `V.mali_staging` gating to protect Adreno/Turnip.
