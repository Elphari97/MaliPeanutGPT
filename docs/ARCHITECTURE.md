# MaliPeanutGPT — Mali Stock-Driver Architecture

MaliPeanutGPT extends Peanuts Native / Banana Native (`nxnative`) to run on **ARM Mali GPUs using the stock Android Vulkan system driver** (`v1.r49p1-03bet0` on Mali-G925), where `VK_EXT_map_memory_placed`, opaque FD aliasing, `VK_EXT_external_memory_host`, `nullDescriptor`, and `shaderClipDistance` are unavailable.

## 1. Memory & Copy-Mode Staging (`vka_mem.c`, `vka_draw.c`, `vka_exec.c`, `nvn_dirty.c`)
- **Capability Gate (`DM_VK_MALI_STAGING`)**: Enabled automatically when placed maps and FD aliasing are unavailable on ARM Mali.
- **Shadow Buffers (`place()`)**: Allocates persistently mapped `VkBuffer` + `VkDeviceMemory` (`HOST_CACHED` when enabled by `Mali backend profile`, with explicit flush/invalidate).
- **Virtual/Sparse Pool Resolution (`mali_sync_dir()`)**: Resolves NVN virtual pools (`nvn_sparse_run()`, `mtl_pool_need()`) before shadow synchronization, eliminating `0x250002c2` MMU faults.
- **Interval Coalescing & GPU Writeback (`g_gw`, `g_mali_ivs`)**:
  - `vka_mali_sync_ro()` coalesces read-only syncs into sorted disjoint intervals.
  - `DM_DIRTY_CHUNK=1` (`nvn_dirty.c`) adds 64-page chunk generation summaries for O(1) clean-chunk skips.
  - `DM_VK_MALI_GW_ROW_OPT` / `OPT2` perform row-scoped GPU writeback uploads.
  - `DM_VK_WB_MALI_SYNC=1` (`H2A`) registers `vka_tex_writeback()` linear RT copy-backs in `g_gw`.
  - `DM_VK_MALI_SW_CACHE=1` caches UBO/SSBO descriptors per submission.

## 2. Texture Pipeline (`vka_tex.c`, `vka_bc_dec.cpp`, `vka_astc_gpu.c`)
- **BCn Decoding (`DM_VK_MALI_BC_DECODE`)**: `0` CPU (`bc_decoder`, `MPL-2.0`), `1` GPU compute, `2` Auto thresholded.
- **BCn Alias (`DM_VK_MALI_BC_ALIAS`)**: Ordered same-command-buffer dirty-rect synchronization (`mali_bc_alias_ordered_locked()`) with `nvn_bc_unorm_key()` cross-format guard.
- **ASTC 4×4 Transcoding (`DM_VK_MALI_TEX_OUTPUT`)**: Opt-in GPU compute encoder (`vka_astc_gpu_encode_4x4()`) converting eligible dense BCn textures to `ASTC_4x4_UNORM_BLOCK` / `SRGB_BLOCK`, reducing BCn image VRAM footprint.

## 3. Mali Render-Pass & TBDR Compatibility (`vka_draw.c`, `vka_dev.c`, `vka_ctl.c`)
- **Adaptive Policy (`vka_drv_info`)**: Fingerprints `vendorID`, `deviceID`, `driverID`, and `rXXpY` to select `Compatibility` / `Balanced` / `Performance` / `Auto` policies without marketing-name heuristics (`ADR-004`).
- **Classic Render Passes (`DM_VK_CLASSIC_RP=1` default on Mali)**: Uses `VkRenderPass` with imageless framebuffers (or `DM_VK_CONV_FB=1` conventional `VkFramebuffer` fallback) to avoid `r49p1` Dynamic Rendering NaN/exposure flicker.
- **G-buffer Recovery (`DM_VK_MALI_PASS_DUP_NULL=1`)**: Deduplicates identical color attachment slots in a render pass (required by BOTW).
- **Texel Buffer GPU Writeback (`DM_VK_TBUF_GW=0` default on Mali)**: Prevents read-in-place lighting flicker in Stray/FC27; can be enabled per-game (`=1`) for Demon Slayer 2 (`Gate D3`).

## 4. Bounded `ClipDistance` Emulation (`vka_spvpatch.c`, `vka_shader.c`, `vka_pso.c`)
- Capability-gated by `!V.clip_dist && DM_VK_MALI_CLIP_EMU=1` (default `0`).
- Rewrites `BuiltIn ClipDistance[0]` `OpStore` in vertex shaders into an ordinary collision-free varying + fragment prologue `OpKill` discard, enforcing late-Z (`csm_pfb`) and 8 fail-closed admission guards (rejecting `CullDistance`, dynamic indexing, MSAA `>1`, GS/TES, `EarlyFragmentTests`, and FS `ClipDistance` reads).

## 5. Frame Generation & Super Resolution Fusion (`vka_framegen.c`, `vka_zerofg.cpp`, `vka_present.c`)
- **Pipeline**: `Render → ZeroFG → Super Resolution (FSR 1 / SGSR 1) → Present`.
- **ZeroFG**: Sole user-facing FG engine (`Fixed x2` with `DM_VK_FG_GRID=1` 120 Hz pacing, `Auto Target`, and `FluidMotion` `40→60`, `45→60`, `50→60` fractional temporal resampling, direct `A2B10G10R10` output).
- **True Super Resolution**: Presentation-stage `FSR 1` (`EASU+RCAS`) or `SGSR 1` (`1-pass`), automatically bypassed at `1.0x` native scale.

## 6. Launcher Settings & Guardian Precedence (`Prefs.java`, `GameActivity.java`, `RecommendedProfiles.java`)
- `GameActivity.dedupEnv()` resolves: UI `settingsEnv()` < `AdvancedSettings` < `env.txt` < `LinkPlay` < `Extra environment` < `env-<id>.txt`.
- `Prefs.clearEnvKey()` strips conflicting legacy `Extra environment` keys whenever a user toggles a Guardian-managed UI control or applies `RecommendedProfiles`.
