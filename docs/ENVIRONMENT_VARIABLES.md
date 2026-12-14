# MaliPeanutGPT — Environment Variable Reference

This document lists the verified environment variables (`DM_*`) used by MaliPeanutGPT, audited directly from `docs/env_switches.tsv`, `android/app/src/main/java/dev/nxnative/android/Prefs.java`, `GameActivity.java`, and `dm/gfx/vk_android/`.

> **Important**: Whenever an equivalent UI toggle exists in **Game Settings**, **prefer the UI setting** over manual `Extra environment` entries. Avoid entering duplicate or conflicting `DM_*` lines.

---

## Runtime Precedence Order (Operation Guardian)

`GameActivity.dedupEnv()` resolves environment lines in order (later entries win):
1. `GameActivity.settingsEnv()` — Per-game UI toggles and selectors
2. `AdvancedSettings.lines()` — Per-game **Advanced switches**
3. `env.txt` — Global user file (if present)
4. `LinkPlay` / `LocalStart` — Multiplayer overrides
5. `Prefs.gameEnv()` — Per-game **Extra environment**
6. `env-<titleId>.txt` — Per-game user file (if present)

When you toggle a Guardian-managed UI switch or apply **Recommended Settings**, `Prefs.clearEnvKey()` automatically removes conflicting legacy keys from `Prefs.gameEnv()` (`Extra environment`) so UI state and effective runtime state stay synchronized without silently forcing settings.

---

## 1. User-Facing Mali Compatibility & Graphics Controls

| Environment Variable | Supported Values | Default (Mali) | Runtime Behavior | UI Setting | Recommended Games | Category / Risk |
|---|---|---|---|---|---|---|
| `DM_VK_CLASSIC_RP` | `0`, `1` | `1` (on Mali) | `1`: Classic `VkRenderPass` with imageless framebuffers. `0`: Dynamic Rendering. | **Advanced › Classic render passes** | `1` for FC27, BOTW, Stray, Demon Slayer 2; `0` for Hogwarts Legacy | **Required workaround** (restart). `1` avoids BOTW flicker; `0` avoids Hogwarts Legacy historical `SIGSEGV`. |
| `DM_VK_MALI_PASS_DUP_NULL` | `0`, `1` | `0` (OFF) | `1`: Deduplicates identical color attachment slots in a render pass. `0`: Disabled. | **Mali Compatibility › G-buffer Recovery** | `1` for BOTW | **Required workaround** for BOTW (restart). |
| `DM_VK_TBUF_GW` | `0`, `1` | `0` (OFF on Mali) | `0`: Reads read-only buffer textures via CPU copy (disables GPU writeback). `1`: Enables GPU texel-buffer writeback tracking. | **Mali Compatibility › Texel Buffer GPU Writeback** | `0` for FC27, BOTW, Stray, Hogwarts Legacy; `1` for Demon Slayer 2 (Gate D3) | **Required workaround** (live/restart). `1` can cause lighting flicker in Stray/FC27; needed `1` in DS2 Gate D3. |
| `DM_VK_MALI_CLIP_EMU` | `0`, `1` | `0` (OFF) | `1`: Capability-gated (`!V.clip_dist`) SPIR-V `BuiltIn ClipDistance[0]` lowering to ordinary varying + fragment discard. | **Mali Compatibility › ClipDistance Emulation** | `1` for Demon Slayer 2 | **Experimental** (restart). Bounded to static `ClipDistance[0]`, `samples <= 1`, no GS/TES/CullDistance/EarlyFragmentTests; `NaN` not discarded on `r49p1`. |
| `DM_VK_MALI_BC_DECODE` | `0`, `1`, `2` | `0` (CPU) | `0`: CPU (`bc_decoder`), `1`: GPU compute, `2`: Auto thresholded. | **Mali Texture › BCn Decoder** | `1` (GPU) for FC27 | **Optional** (restart). |
| `DM_VK_MALI_BC_ALIAS` | `0`, `1` | `0` (OFF) | `1`: Ordered same-command-buffer BCn alias synchronization. `0`: Disabled. | **Mali Texture › BCn Alias** | `1` for FC27 | **Optional / Experimental** (restart). |
| `DM_VK_MALI_TEX_OUTPUT` | `0`, `1` | `0` (OFF) | `0`: Uncompressed RGBA8/RGBA16F output. `1`: GPU-transcoded ASTC 4×4 LDR output. | **Mali Texture › ASTC Compression** | `1` for FC27, Stray | **Optional** (restart). Reduces texture VRAM footprint. |
| `DM_VK_MALI_POLICY` | `compat`, `balanced`, `perf`, `auto` | `auto` | Capability-driven Mali backend policy selecting readback/upload/arch/host-cached flags. | **Mali Texture › Mali backend profile** | `auto` (default) | **Optional** (restart). |
| `DM_FG_ENGINE` | `0`, `1`, `2` | `0` (OFF) | `0`: OFF, `1`: LSFG (hidden from UI), `2`: ZeroFG. | **Graphics › Frame Generation** | `2` (ZeroFG x2) optional; used in DS2 Gate D3 | **Optional** (live). Generated frames are interpolated, not native. |
| `DM_FG_MODE` | `0`, `1`, `2` | `0` | `0`: Fixed Multiplier (`x2`), `1`: Auto Target, `2`: Custom Base / Target (`40→60`, `45→60`, `50→60`). | **Graphics › Frame Generation** | Optional | **Optional** (live). |
| `DM_ZEROFG_MODE` | `0`, `1`, `2` | `0` | `0`: ReallyZero (DenseFlow), `1`: Zero Light, `2`: Zero Full. | **Graphics › Frame Generation › Quality** | `0` (default) | **Optional** (live). |
| `DM_FG_HUD` | `0`, `1` | `0` (OFF) | `1`: Shows compact FG HUD (`REAL / GEN / OUT / FG GPU ms / PWR / TEMP`). | **Graphics › Frame Generation HUD** | Optional | **Optional** (live). |
| `DM_VK_FSR` | `0`, `1` | `0` (OFF) | `1`: AMD FidelityFX FSR 1 (EASU + RCAS) presentation Super Resolution. | **Graphics › Super Resolution** | Optional (used in FC27 Gate A) | **Optional** (live). Bypassed at `1.0x` native scale. |
| `DM_VK_PRESENT_SGSR` | `0`, `1` | `0` (OFF) | `1`: Qualcomm Snapdragon GSR 1 (1-pass) presentation Super Resolution. | **Graphics › Super Resolution** | Optional | **Optional** (live). Bypassed at `1.0x` native scale. |

---

## 2. Memory Mapping, Staging & Backend Flags

| Environment Variable | Supported Values | Default | Runtime Behavior | Precedence / Notes |
|---|---|---|---|---|
| `DM_VK_MALI_STAGING` | `0`, `1` | `1` on ARM Mali without placed/fd alias; `0` elsewhere | Enables copy-mode shadow/staging buffer architecture and CPU BCn fallback. | Startup; controlled automatically by capability check unless overridden. |
| `DM_VK_MALI_HOST_CACHED` | `0`, `1` | `0` (`HOST_COHERENT`) on Mali staging | `0`: uses `HOST_COHERENT` shadow buffers (avoids per-sync `vkFlush`/`vkInvalidate`); `1`: opts in to non-coherent `HOST_CACHED` memory. | Startup; Extra environment `=1` overrides. |
| `DM_VK_MALI_READBACK_OPT` | `0`, `1` | `1` when Mali staging active | Skips redundant GPU-to-CPU shadow readbacks for `CPU_NO_ACCESS` pools unless needed. | Controlled by **Mali backend profile**. |
| `DM_VK_MALI_UPLOAD_OPT` | `0`, `1` | Policy-driven | Dirty-tracked read-only shadow upload optimization. | Controlled by **Mali backend profile**. |
| `DM_VK_MALI_ARCH_OPT` | `0`, `1` | Policy-driven | Mali TBDR render-pass optimization (avoids mid-pass splits). | Controlled by **Mali backend profile**. |
| `DM_VK_WB_MALI_SYNC` | `0`, `1` | `1` on Mali staging | Registers linear RT copy-backs (`vka_tex_writeback()`) in `g_gw` (fixes BOTW terrain writeback). | Diagnostic override `0` available. |
| `DM_MEM_FILEBACK` | `0`, `1` | `1` (`shader` only if `<9 GiB` RAM); `0` otherwise | Maps eligible pools to unlinked sparse files in `TMPDIR`. **Advanced › RAM saver** sets `DM_MEM_FILEBACK_KINDS=shader,texture`. | Read once at pool init. |
| `DM_DIRTY_CHUNK` | `0`, `1` | `1` | 64-page chunk generation summary in `nvn_dirty` for O(1) clean-chunk skip. | Startup. |

---

## 3. Developer-Only Diagnostic & Dormant Flags

> Do **not** set these for normal gameplay unless requested for debugging.

- **Diagnostics**: `DM_VK_MALI_OPT_SCOPE` (`0|1|2`), `DM_VK_TBUF_LOG` (`=<lines>`), `DM_VK_CONV_FB` (`0|1`, conventional `VkFramebuffer` fallback), `DM_ZEROFG_BACKEND` (`0|1`), `DM_ZEROFG_RGBA8_OUT` (`0|1`), `DM_LSFG_DUMP` (`=<n>`).
- **Dormant / Upstream-Retained**: `DM_LSFG`, `DM_LSFG_DLL`, `DM_LSFG_MULT`, `DM_LSFG_TARGET`, `DM_LSFG_FLOW`, `DM_LSFG_MIN_FPS`, `DM_LSFG_GEN_PREWAIT`, `DM_VK_NDSR`, `DM_VK_NDSR_INPUT`, `DM_VK_NDSR_SHARP`.

---

## 4. Copyable Extra Environment Blocks (Only If Not Using UI Toggles)

If you use **Recommended Settings** or the **Game Settings** UI toggles, you do **not** need any manual lines in `Extra environment`. For reference, the equivalent `Extra environment` keys for validated configurations are:

- **The Legend of Zelda: Breath of the Wild (`01007EF00011E000`)**:
  ```ini
  DM_VK_MALI_PASS_DUP_NULL=1
  DM_VK_CLASSIC_RP=1
  DM_VK_TBUF_GW=0
  ```
- **Demon Slayer: The Hinokami Chronicles 2 (`0100AD80208A8000`, Gate D3)**:
  ```ini
  DM_VK_MALI_CLIP_EMU=1
  DM_VK_TBUF_GW=1
  DM_VK_CLASSIC_RP=1
  ```
- **Hogwarts Legacy (`0100F7E00C70E000`)**:
  ```ini
  DM_VK_CLASSIC_RP=0
  DM_VK_TBUF_GW=0
  ```
