# M11R — Operation 4W Efficiency Candidates (Track D)

**Long-Term Target (FC27)**: Native `1.0x` resolution, sustained `60 FPS`, `~4 W` power consumption, device temperature `< 40°C` under controlled test conditions.  
**Current Verified Baseline (`M9C-D++`, `dbca7b24`, `TEX_OUTPUT=1`)**: `58.48 FPS`, `5.65 W`, `35.3->39.6°C` (`670.4s` full match).  
*(Note: No power savings are claimed for external techniques until measured on Xiaomi 15T Pro.)*

---

## 1. Already Implemented in MaliPeanutGPT (Do Not Re-Implement)

- **Host-signalled timeline probe (`vka_dev.c:586-634`)**: Avoids zero-timeout `vkGetSemaphoreCounterValue` / `vkGetFenceStatus` stalls.
- **Classic `VkRenderPass` (`DM_VK_CLASSIC_RP`, `vka_draw.c:336`)**: Verify default-on for Mali `r49+` to prevent `libGLES_mali.so` Scudo `mmap/munmap` churn (`BOTWRecompAndroid` `c1a29d9`).
- **Discarded attachment `STORE_OP_DONT_CARE` (`vka_exec_discard_mask`, `vka_draw.c:895`)** & **depth feedback keep-pass (`vka_dloop.h`)**.
- **Narrow compute barriers (`vka_gbar.h`)**, **push descriptor dedup/delta (`DM_VK_PUSH_DEDUP`, `DM_VK_PUSH_DELTA`)**, **`HOST_CACHED` + `DM_DIRTY_CHUNK=1` (`M8B-1e`)**, **`M9B` GPU BCn**, **`M9C` GPU ASTC 4x4**, and **`ADPF` (`vka_perf.c`)**.

---

## 2. Promising External Candidates for Operation 4W

### D1. `nlclear` — Promote Opening Full-Area `vkCmdClearAttachments` to `LOAD_OP_CLEAR`
- **Source**: `BOTWRecompAndroid` (`f148bf5`), `runtime/nvn/vulkan/exec.c` (`begin_pass()`, L2716–2750, ported from `TOTKDroid`).
- **Mechanism**: Inspects consecutive `CMD_CLEAR_COLOR` / `CMD_CLEAR_DEPTH_STENCIL` records at pass start; if scissor covers the full attachment without copy aliases, promotes `loadOp` from `LOAD_OP_LOAD` to `LOAD_OP_CLEAR`.
- **Mali-G925 TBDR Benefit**: Eliminates unnecessary DRAM->tile-memory loads before clearing. Note: `MaliPeanutGPT` already has `vka_pclear` (`PC`), so verify whether mid-pass or non-deferred clears still trigger `LOAD_OP_LOAD` + `vkCmdClearAttachments`.

### D2. `depth_none_on` — Read-Only Depth `STORE_OP_NONE`
- **Source**: `TOTKDroid` (`926862c`, `a3a9130`), `runtime/nvn/vulkan/exec.c` (`begin_pass()`, `draw_()` L8791).
- **Mechanism**: Tracks whether any draw in a pass writes depth (`st.ds[0] && st.ds[1]`); if read-only, uses `VK_ATTACHMENT_STORE_OP_NONE` instead of `STORE_OP_STORE` (splitting the pass only if a later draw enables depth write).
- **Mali-G925 TBDR Benefit**: Eliminates full-screen `D32F`/`D24S8` tile writeback to DRAM on read-only depth passes.

### D3. `LARECOMP_DETACH` — Undrawn Color Attachment Omission
- **Source**: `TOTKDroid` (`a3a9130`, from `SavageWindRecomp`), `runtime/nvn/vulkan/exec.c`.
- **Mechanism**: Remembers per `(targets, first fragment shader)` which color slots were never written; omits them on subsequent passes (re-opening pass on a misprediction). Reported `~6,600 / 33,000` passes trimmed in TOTK simulation.
- **Mali-G925 TBDR Benefit**: Cuts tile-buffer allocation and DRAM load/store traffic.

### D4. `LARECOMP_BARRIER_FRAG` & `VS_HAZARD_GPU_OWNED`
- **Source**: `TOTKDroid` (`a3a9130`, `6f6c5f9`), `runtime/nvn/vulkan/exec.c`.
- **Mechanism**: Pass barriers stall `FRAGMENT_SHADER_BIT` only unless the vertex stage reads GPU-written textures/memory (`VS_HAZARD_GPU_OWNED` narrows vertex texture hazards to `gpu_owned` textures).
- **Mali-G925 Benefit**: Reduces vertex/tiling pipeline bubbles between compute and graphics passes.

### D5. `O(1) views_forget` + `TexContentCache`
- **Source**: `TOTKDroid` (`06be247`, `84feb47`, `6ac18c2`), `runtime/nvn/vulkan/textures.c`.
- **Mechanism**: Tracks each texture's first 4 `view_tab` slot indices for `O(1)` invalidation (instead of scanning 16,384 entries), plus content-hash reuse cache with pre-hash page-generation check.
- **Mali-G925 Benefit**: Reduces CPU overhead in `vka_tex_prepare()` (where `M5C`/`M8B` profiled significant CPU time).

### D6. Pre-Rotated Swapchain (`LARECOMP_PREROTATE`)
- **Source**: `TOTKDroid` (`7fa2ed6`), `runtime/nvn/vulkan/device.c`, `shaders.c`.
- **Mechanism**: Uses `surfaceCapabilities.currentTransform` in swapchain creation and rotates `present.vert` UVs to match, avoiding Android SurfaceFlinger GPU composition rotation blits.
- **Mali-G925 Benefit**: Potential system/display power reduction in landscape gameplay.

### D7. `gmem_zero` Once Per Submission
- **Source**: `TOTKDroid` (`fbf11ed`), `runtime/nvn/vulkan/exec.c:5658`.
- **Mechanism**: Reuses a single 4 KB zero buffer span per submission instead of copying per descriptor write. (Verify `MaliPeanutGPT`'s `g_zero` static buffer in `vka_draw.c:166` — already static!).
