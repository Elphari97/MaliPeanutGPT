# MaliPeanutGPT — Technical Development Chronicle

> *"At the end of the day, the goal is to enjoy playing games, not to compete over which emulator is better."*

---

## Prologue: A Neonatal Doctor Who Just Wanted to Play FC27

MaliPeanutGPT did not start as a grand systems-engineering roadmap. It began in Vietnam with a neonatal doctor — someone with no formal background in computer science or software engineering — who simply wanted to play **EA SPORTS FC 27** (`0100C49025D3E000`) on a **Xiaomi 15T Pro** powered by a MediaTek Dimensity 9400+ and an **ARM Immortalis-G925 MC12** GPU.

Upstream **Peanuts Native** (`igawa6/peanuts-native`) and **Banana Native** (`moceure/BananaNative`, built on `seedds/nxnative`) already delivered impressive native ARM64 execution on Android. However, their Vulkan backend (`dm/gfx/vk_android`) was designed primarily around Qualcomm Adreno / Turnip drivers, which expose extensions such as `VK_EXT_map_memory_placed` and opaque FD memory aliasing. On ARM Mali's stock Android Vulkan driver (`v1.r49p1-03bet0`), those extensions do not exist.

What followed was a multi-phase journey of hardware probing, failed hypotheses, disciplined root-cause debugging, and AI-assisted engineering (with ChatGPT and Google Antigravity) — documented through "Site of Grace" checkpoints and Elden Ring-inspired boss battles.

---

## 1. The Initial Struggle & FirstKickoff (`M1`–`M5E`)

### The Initial Symptoms (Verified Baseline `3d42b0e`)
When FC27 was first launched on the Xiaomi 15T Pro with `DM_VK_MALI_STAGING=1`, only the 2D radar minimap, player stamina bars, and HUD logos appeared. Menus were invisible, the 3D pitch and players were completely black, and matches suffered a fatal Mali GPU MMU fault (`GROUP_ERROR_FATAL`, `status(0x250002c2)`).

### Failed Hypothesis #1: Trying to Force Zero-Copy Memory
- **Hypothesis**: Perhaps Mali could alias guest RAM pools directly via `vkMapMemory2` / `VK_EXT_map_memory_placed`, opaque FD export, `VK_EXT_external_memory_host`, or `AHardwareBuffer`.
- **Verification (`M2` Probe)**: A hardware probe on Xiaomi 15T Pro proved `placed maps` unavailable, `export allocation` failed (`-8`), and `VK_EXT_external_memory_host` absent. `AHardwareBuffer` allocates its own gralloc buffer rather than importing existing guest `mmap` pools.
- **Lesson Learned**: True zero-copy aliasing of guest RAM pools is unsupported on the stock Mali-G925 driver. **Copy Mode (`DM_VK_MALI_STAGING=1`) is mandatory**, and effort shifted to making Copy Mode correct and fast.

### FirstKickoff & FlowState (`M3`–`M5E`)
- **Root Causes Fixed**:
  1. `vka_mali_sync_ro` and `vka_addr` did not resolve NVN virtual/sparse pools (`vpool`), causing VBOs/IBOs/SSBOs/UBOs to miss shadow buffers and bind `g_zero.buf` (curing the `0x250002c2` MMU fault).
  2. `vka_mali_sync_from_gpu()` had zero callers, so `vka_tex_prepare()` overwrote GPU-written buffer textures with stale guest RAM.
  3. `vka_tbuf.c` lifetime and `tbuf_img_ask` fixes cured a 4.1–4.6 s GPU stall and restored the 3D Kick Off pitch, players, and stadium.
  4. `vka_nan_pass()` was updated to filter attachments by active view format `R.cf[i]`, eliminating false-positive NaN reports on format-aliased render targets.
- **Milestone (`mali-m5e-verified`)**: 10/10 cold startups and a 19.3-minute 2-match FC27 session (`28,826+` frames) completed with 0 crashes and 0 `GROUP_ERROR_FATAL` faults.

---

## 2. Mali Stock-Driver Optimization (`M6`–`M8B`, `M9U`, `M10U`)

Once rendering was correct, Copy Mode's uncached `HOST_COHERENT` shadow reads (`~8 ms/frame` in `texture prepare`) became the main bottleneck.
- **Optimizations Landed**:
  - `DM_VK_MALI_HOST_CACHED=1` + `DM_DIRTY_CHUNK=1` (`nvn_dirty.c`): reduced `gw_sync` by `90.4%` and `gw_up` by `89.7%`.
  - Row-scoped GPU writeback (`gw_row_opt` / `gw_row_opt2`): avoided gigabytes of redundant texture uploads.
  - Submission-scoped UBO/SSBO descriptor cache (`DM_VK_MALI_SW_CACHE=1`) and `DM_VK_PUSH_DELTA=1`.
  - `M6G` native 60 FPS unlock: brought FC27 full-match performance on Xiaomi 15T Pro to ~**58–59 FPS** at **~5.9–6.0 W**.
- **Catalog Restoration (`M9U`, `M10U`)**: Integrated upstream Peanuts Native `v0.1.10-1` and `v0.1.11-1` (`663e598b`), restoring the full **153-game** catalog, Generic Host (`libnxhost.so`), and on-device native packer while keeping all Mali fixes intact.

---

## 3. BCn Decoding, Alias & ASTC Compression (`M9B`, `M9C`)

ARM Mali GPUs do not support desktop BC1–BC7 texture compression in hardware.
- **BCn Decoding (`M9B-1..3`)**: Integrated `bc_decoder` (`MPL-2.0`) for CPU decoding alongside a GPU compute BCn decoder (`GPU` / `Auto` modes).
- **Operation Alias (`M9B-4`)**: Implemented ordered same-command-buffer BCn alias synchronization (`DM_VK_MALI_BC_ALIAS`), later fixing an uninitialized `inline_reg[64]` stack bug (`m9c-dpp-validated`, `7/7 PASS` across all 4 alias modes).
- **ASTC 4x4 Transcoding (`M9C-A..D++`)**: Built a standalone GLSL compute ASTC 4x4 encoder (`vka_astc_gpu.c`) verified against an independent software decoder (`21/21 PASS`). In FC27 full-match validation (`670.4s`), ASTC 4x4 reduced BCn image VRAM by **~248–267 MB** at neutral FPS (`58.48 FPS`, `5.65 W`, `0` crashes).

---

## 4. Operation Hyrule (`M11`, `H2A`) & Operation Eclipse (`H2B`)

Expanding beyond FC27 to **The Legend of Zelda: Breath of the Wild** (`01007EF00011E000`) and **Stray** (`010075101EF84000`) exposed deeper Mali TBDR and driver quirks:
- **M11C (G-buffer Recovery)**: BOTW's G-buffer bound duplicate color attachment slots `(1,2)` and `(3,4)`, causing black silhouettes on Mali. Adding `DM_VK_MALI_PASS_DUP_NULL=1` deduplicated identical slots and restored Shrine and Great Plateau 3D rendering.
- **M11D (Classic Render Passes)**: Opening BOTW's `+` menu caused non-deterministic NaN/cyan/black flickering under Mali `r49p1` Dynamic Rendering. Defaulting `vka_classic_rp()` to `1` on Mali eliminated the flicker (`3/3` clean) while leaving `DM_VK_CLASSIC_RP=0` available for titles like Hogwarts Legacy.
- **H2A (Terrain Writeback)**: Link's feet sank into grassy terrain in BOTW because `vka_tex_writeback()` linear RT copy-backs were not registered in `g_gw` on Mali (`DM_VK_WB_MALI_SYNC=1` fixed it, verified A-B-A).
- **H2B — Operation Eclipse**: Defaulting `DM_VK_TBUF_GW=0` on Mali eliminated lighting flicker in Stray and FC27.

---

## 5. Operation Fidelity (ZeroFG & True Super Resolution)

- **ZeroFG (`28ba2331`, `c7f68e26`)**: Integrated `hy300leosquizz-ctrl/ZeroFG` (`vka_zerofg.cpp`) with 120 Hz pacing (`DM_VK_FG_GRID=1`) and FluidMotion (`40→60`, `45→60`, `50→60`). In H2A, ZeroFG became the sole user-facing FG engine (removing LSFG from the UI while retaining `vka_lsfg.c` dormant in source).
- **True Super Resolution & Fusion (`ef3e6af3`, `f60eb250`)**: Added spatial GPU SR (`FSR 1 EASU+RCAS`, `SGSR 1 1-Pass`, `1.0x` bypass) and verified the unified `Render → ZeroFG → SR → Present` pipeline.

---

## 6. Operation Infinity Castle: The `ClipDistance` Boss Battle (`IC-A`–`IC-G19`)

**Demon Slayer: The Hinokami Chronicles 2** (`0100AD80208A8000`) crashed inside `libGLES_mali.so` (`SIGSEGV`) during shader compilation because ARM's stock `r49p1` driver reports `shaderClipDistance = 0` (`maxClipDistances = 0`), yet crashes when compiling SPIR-V shaders with `OpStore` to `BuiltIn ClipDistance`.

### Failed Hypotheses & What Was Learned
1. **Unconditional Stripping (`NOCLIP`)**: Removing `ClipDistance` stores without emulation risked incorrect geometry clipping.
2. **External Driver Assumptions (`IC-G14`, `IC-G18V`)**: Testing third-party `Faux123` and `PanVK G925` revealed that even those drivers lowered native `ClipDistance`/`CullDistance` to fragment-shader discard (`Da == Ea` byte-identical, failing `EarlyFragmentTests`), rather than hardware pre-rasterization clipping.
3. **Assembly Version Mismatch (`IC-G15`/`IC-G16`)**: The first prototype VS failed SPIR-V entry-point validation because reassembly altered the SPIR-V 1.3 header.

### The Breakthrough: Final Blade (`IC-G18G-R`) & `IC-G19`
- **Provenance & Inventory**: Verified `GM20B` `sw_method_init.bin` sets `0x650 = 0` (`CLIP`), and scanned `128,449 / 128,449` Demon Slayer v1.80 shaders (`11,926` VS write `ClipDistance`, `100%` static plane 0, `0/4` GS, `0/101,593` PS).
- **General Bounded Lowering (`vka_spvpatch.c`)**: Implemented a pure-C11 SPIR-V rewriter (`19/19` `spirv-val` PASS) gated by `!V.clip_dist && DM_VK_MALI_CLIP_EMU=1`, lowering `BuiltIn ClipDistance[0]` to an ordinary varying + fragment prologue `OpKill`, with 8 fail-closed admission guards.
- **Closure (`ic-g19-validated`, `cdc9963f`)**: Passed Gate A (FC27 `57.74 FPS`, `5.07 W`), Gate B (BOTW `128,280` M11C drops), Gate C (Stray `29.65 FPS`), and Gate D3 (Demon Slayer 2 `256/256` PSOs, `0` crashes, `0` flicker with `TBUF_GW=1` + `ZeroFG x2`).

---

## 7. Operation Guardian & Community Preview 1 (`0.22.0`)

Before opening the project to the public, **Operation Guardian** (`0.22.0-guardian`) focused on user safety and clarity:
- Exposed `Texel Buffer GPU Writeback`, `G-buffer Recovery`, and `ClipDistance Emulation` in **Mali Compatibility**, simplified `BCn Alias` and `ASTC Compression` to ON/OFF toggles, and added data-driven **Recommended Game Profiles** with explicit user consent.
- During **Hogwarts Legacy reverse validation**, Guardian caught a subtle settings precedence bug where legacy `DM_VK_CLASSIC_RP=0` lines in `Extra environment` silently overrode the UI toggle; `Prefs.clearEnvKey()` was added to keep UI toggles and runtime ENV in sync.
- Finally, **Operation Community Preview — The First Light** (`0.22.0-community-preview.1`) unified branding, documentation, clean-install guidance, and community issue templates for public release.

---

## Credits

MaliPeanutGPT stands on the shoulders of:
- **igawa6** ([Peanuts Native](https://github.com/igawa6/peanuts-native)), **moceure** ([Banana Native](https://git.eden-emu.dev/moceure/BananaNative)), and **seedds** ([nxnative](https://github.com/seedds/nxnative)).
- **hy300leosquizz-ctrl** ([ZeroFG](https://github.com/hy300leosquizz-ctrl/ZeroFG)) and the **Skyline / SwiftShader** authors (`bc_decoder`).
- Upstream contributors, community testers, and AI-assisted engineering via **ChatGPT** and **Google Antigravity**.
