# Verified Project State & Audit

Last verified: `2026-12-05` (**Operation Fidelity: Graphics Unification GU-A..G** on `operation-fidelity-unification` [`f60eb250`]; APK `MaliPeanutGPT-0.11-fidelity-unified-debug.apk` SHA-256 `12619218...` `153/153` PASS; unified `Graphics` tab + Quick Settings, `Game Native (1.0x)` vs `Screen`, `1.0x->Screen` `SGSR 1` `0.50–0.59 ms`, Fusion `0.75x + FSR 1 + ZeroFG 30->60` `60.1–60.3 FPS` / `0/300/0/0` / `drop=0` / `4.55 W` mixed `chg=0` — see [FIDELITY_GRAPHICS_UNIFICATION_REPORT.md](FIDELITY_GRAPHICS_UNIFICATION_REPORT.md) & [FIDELITY_FUSION_BENCHMARK.md](FIDELITY_FUSION_BENCHMARK.md)). Previous `fidelity-tsr-checkpoint` (`1a41b1b1`), `fidelity-fluidmotion-checkpoint` (`1e2e216a`), `fidelity-fg-x2-validated` (`28ba2331`), and `m10c-validated` (`5e7e5dc6`) preserved.

## 1. Git & Workspace Verification

- **Repository**: `D:\malipeanutgpt`
- **Remote `origin`**: `https://github.com/Elphari97/peanuts-native-mali` (downstream of `https://github.com/igawa6/peanuts-native`, which overlays Banana Native / `nxnative`).
- **Branches**:
  - `exp-gpt` (current HEAD): `aad5e71` (`chore: configure independent malipeanutgpt identity (exp-gpt baseline)`).
  - `main` / `GPT-branch`: `52f0934` (`docs: update PROJECT_CONTEXT.md with staging sync on partial texture uploads`).
  - `origin/main`: `719d4f7` (`Peanuts Native 0.1.7`).
- **Commit delta (`origin/main..aad5e71`)**: 31 commits (`43ccd2c`..`aad5e71`), touching 19 files:
  - Docs/Rules: `MALI_PLAN.md`, `PROJECT_CONTEXT.md`, `docs/env_switches.tsv` (note `.agents/rules/mali.md` was added in `43ccd2c` and is already in `main`).
  - Build/App: `android/app/build.gradle`, `android/host/CMakeLists.txt`.
  - Vulkan replay (`dm/gfx/vk_android/`): `vka.h`, `vka_bc_dec.h`, `vka_bc_dec.cpp`, `vka_dev.c`, `vka_draw.c`, `vka_exec.c`, `vka_fmtlist.h`, `vka_gprof.c`, `vka_mem.c`, `vka_present.c`, `vka_pso.c`, `vka_t2tpath.h`, `vka_tex.c`.
  - Host video: `dm/host/hle_codec_video.c`.

### Verification of "Previously Modified Gemini APK" vs Current Source

- **Status**: **NOT VERIFIED IDENTICAL — DO NOT ASSUME MATCH.**
- **Observed facts**:
  1. No `.apk` file and no CMake `build_test/` directory exist inside `D:\malipeanutgpt`.
  2. [PROJECT_CONTEXT.md](../../PROJECT_CONTEXT.md) (lines 169, 187) references an external directory (`C:\Users\lydan\peanuts-native-mali\build_test`) and states the last tested APK was built at commit `1e401fa` (`vka: optimize shadow buffer sync, fix depth plane compatibility and eliminate video green flash`).
  3. Current `HEAD` (`aad5e71`) contains **three later commits** not in `1e401fa`: `d44b76a` (partial row/band texture upload staging sync in `vka_tex.c`), `52f0934` (doc update), and `aad5e71` (`applicationId` changed to `dev.nxnative.peanutmali.gpt`, `app_name` changed to `Peanut Mali GPT`).
  4. `PROJECT_CONTEXT.md` misidentifies `0100C49025D3E000` as "EA SPORTS FC 24 / FC 25". Actual profile files [game.tsv](../../dm/games/0100C49025D3E000/game.tsv) and [README.md](../../dm/games/0100C49025D3E000/README.md) confirm `0100C49025D3E000` is **EA SPORTS FC 27** (Frostbite 2025.1.2, SDK 22.2.0, renderer NRO `Engine.Render.Core2.PlatformNvn.nro`, builds `1.8d.6523` / `1.8d.f570`).
  5. `0100C49025D3E000` has no `readiness.tsv`, so it is NOT in `android/app/gradle.properties`'s `nxGames`; Gradle builds targeting it must pass `-PnxGames=0100C49025D3E000`.
- **Conclusion**: Baseline APK was built at `mali-port-dev@3d42b0e+dirty` (`dev.nxnative.peanutmali.gpt`) and verified on Xiaomi 15T Pro in **Milestone 1** (log `0100C49025D3E000-20261126-142255.log`, `1151` lines + Kick Off screenshot).

## 1A. Milestone 1 — Real-Device Baseline & Mali-G925 Facts (Xiaomi 15T Pro)

- **Build & Env**: `Peanuts Native test · mali-port-dev@3d42b0e+dirty · signer af3f1f346201c66d`, `DM_LSFG=0`, `DM_VK_NDSR=4`, `DM_VK_PSO_ASYNC=2`, `DM_VK_MALI_STAGING=1`.
- **Driver & Vulkan Capabilities (verbatim from device log)**:
  - GPU / Driver: `Mali-G925-Immortalis MC12`, `Vulkan 1.3.278`, driver `v1.r49p1-03bet0.4505ac1771886c7c25f13653ad4cdff7` (`driver ID 9`, `version 0xc401000`, `the system's driver`), `RAM 11.0 GiB`, `Android SDK 37`.
  - Readiness: `FAIL; ... missing (required): Placed memory maps; the player chose Try anyway`.
  - Placed maps & FD alias: `vkMapMemory2 0, asked 0x780298f000, got 0x5ff9d3e000` (unavailable); `export allocation failed (-8)` (`VK_ERROR_FEATURE_NOT_PRESENT`).
  - Memory & Descriptors: `guest memory type 0 (0x7)` (`DEVICE_LOCAL | HOST_VISIBLE | HOST_COHERENT`, no `HOST_CACHED`), `max allocation 8192 MiB`, `at most 16384 allocations`; **`null descriptors no`** (all unbound/failed descriptors bind `g_zero.buf` / `g_sink.buf` / `placeholder()`), `push descriptors yes (32)`.
  - Subgroups & Extensions: `subgroups: size 16, stages 0x3f30 (geometry NO, fragment yes, vertex NO)` -> all 6 shader stages forced to `one-invocation subgroups`; `attachment feedback loops: not on this device`; `graphics pipeline libraries: not on this device`; `mesh shading: not on this device`; `no VK_EXT_memory_budget`.
- **Visual Output in Kick Off Match**:
  - **Visible**: 2D radar/minimap (triangles, yellow dots, pitch lines), bottom-left/right player stamina/star/boot HUD bars, top-right `EA SPORTS FC LIVE` logo + performance overlay (`FPS 30`, `GPU 13.9 ms`, `GAME 3.8G`, `RAM 9.5/11.0G`, `DRV System`), top-left partial scoreboard/green+white bar, tiny pink player indicator `▼`.
  - **Black / Invisible**: Menus (user navigated blind into Kick Off), banners, 3D pitch, 3D players, stadium.
- **Verified Runtime Failures in Device Log**:
  1. **`GROUP_ERROR_FATAL` Mali GPU MMU Fault (lines 1041–1044)**: `basep_event_dump_error <unknown>`, `Received a GROUP_ERROR_FATAL error on group(0)`, `sideband(0x5fef2ffa80), status(0x250002c2)` (MMU translation fault during 3D match).
  2. **Virtual Pool (`vpool`) Sync & Resolution Mismatch (lines 261, 657)**: `[RED] virtual pool 0x4025fd4a00: aliasing physical pool pages is not yet on Android` and `virtual pool buffer 0x73d20dc3a0 resolves to 0x40954863a0 (240 of 240 bytes placed)`. `vka_mali_sync_ro` and `vka_addr` do not resolve virtual pool addresses, so virtual-pool VBOs/IBOs/SSBOs/UBOs/MDI args miss `sg_find` and bind unsynced shadow memory or `g_zero.buf`.
  3. **Buffer Textures Re-Uploaded from Stale Guest RAM After GPU Writes (lines 965–1086, 1147)**: `textures re-uploaded after a GPU write into their storage: 1024 (uploads that applied pending GPU writes: 65; pages raw global memory stores wrote: 0)`. In Copy Mode, `vkCmdCopyBuffer` writes to the shadow `VkBuffer`, not guest RAM, and `vka_mali_sync_from_gpu` has 0 callers, so `vka_tex_prepare` overwrites 16384-wide buffer textures with stale pre-GPU guest RAM.
  4. **Execution Continues**: Reached `frame 1964 (481.00 s)` (`255 -> 366 draws`, `23 render passes`, `46 clears / copies` per frame; `depth plane copy via staging buffer` and BCn CPU decode `0x48`/`0x50` ran cleanly; `draws skipped waiting 25`/`72` for async PSOs).

## 1B. Milestone 2 — Stock Driver Capability Probe & Zero-Copy Decision Gate (`2026-11-26`)

- **APK / Log**: `peanut-mali-gpt-0100C49025D3E000-milestone2-probe-3d42b0e-dirty-debug.apk` (SHA-256 `6ECA3884E1305CB1A62E9A458ADCA7836C7D27D4DDF3E43DF789DE9039A41289`), verified in device log `0100C49025D3E000-20261126-143605.log` (lines 89–106).
- **Exact Probe Results on Xiaomi 15T Pro (`Mali-G925-Immortalis MC12`, `driver ID 9`, `0xc401000`)**:
  - `placed maps`: NO (`vkMapMemory2 0, asked 0x7802893000, got 0x5ff9c92000`).
  - `exported guest memory alias`: NO (`export allocation failed (-8)`).
  - `host pointer zero-copy (VK_EXT_external_memory_host)`: **not on this device**.
  - `AHB ext`: `1` (`VK_ANDROID_external_memory_android_hardware_buffer` present; allocates its own gralloc buffer rather than importing existing guest `mmap` pools).
  - `memory types (4)`:
    - `0:0x7(h0)` = `DEVICE_LOCAL | HOST_VISIBLE | HOST_COHERENT` (used by `V.guest_type` and `place()`).
    - `1:0xb(h0)` = `DEVICE_LOCAL | HOST_VISIBLE | HOST_CACHED` (non-coherent; requires explicit flush/invalidate if ever used in Milestone 6).
    - `2:0x11(h0)` = `DEVICE_LOCAL | LAZILY_ALLOCATED`.
    - `3:0x21(h1)` = `DEVICE_LOCAL | PROTECTED`.
- **Decision Gate Result**: True zero-copy aliasing of guest RAM pools is **unsupported** on the stock Mali-G925 driver. **Copy Mode (`DM_VK_MALI_STAGING=1`) is mandatory**; Milestone 3 will fix Copy Mode's verified memory, virtual pool, GPU->CPU coherency, and `GROUP_ERROR_FATAL (0x250002c2)` bugs.

## 1C. Milestone 3 — Copy Mode Memory & Sync Verification (`2026-11-26`)

- **Changes (`vka_mem.c`, `vka_draw.c`, `vka_exec.c`, `vka_tex.c`, `vka_tbuf.c`)**:
  - Unified `mali_sync_dir()` resolving NVN virtual pools (`nvn_sparse_run()` + `mtl_pool_need()`), removed the 16 MiB sync clamp, and fixed 4-way `vka_mali_sync_ro()` cache eviction + mutex protection.
  - Switched `ubo_desc`, `mdi_ranges`, indirect draw/dispatch, `buf_copy`/`buf_fill`/`buf_update`, `vka_tbuf_view`, and `vka_tbuf_refresh` to `vka_gpu_addr*` + Copy Mode sync (`vka_mali_sync_ro` / `vka_mali_sync_to_gpu`).
  - Added `!vka_tex_gw_since(..., 0)` guards so CPU->shadow syncs do not overwrite GPU-written shadow buffers.
  - Added `vka_mali_sync_from_gpu()` in `vka_tex_prepare()` when `g_gw` writes retire, before buffer-texture re-uploads.
  - Disabled `join()`, `contiguous_segs_due()`, and `compact()` on `mali_mapped` / `V.mali_staging` segments.
- **Verified Results on Xiaomi 15T Pro (`milestone3-sync` / `milestone3-sync2`, log `0100C49025D3E000-20261126-144727.log`)**:
  - `GROUP_ERROR_FATAL (0x250002c2)` Mali MMU fault **eliminated** across 1,608+ frames.
  - **Restored 3D & UI**: Locker room 3D scene (Real Madrid / AS Roma crests, players, ball, lighting, floor shadows) and Team/Kit Select 3D room (players, stadium backdrop) now render.
  - **Remaining Visual Bugs (Milestone 4)**:
    1. Menu text missing / two dashed/striped rectangular grids on Team Select; small striped square in match HUD.
    2. Player skin noise / striped arms & missing knees on Team Select models.
    3. Kick Off 3D pitch & 3D players remain black (stadium roof silhouette, HUD, radar, and player marker render).

## 1D. Milestone 4 & 5A–5C — Graphics Recovery & Verification (`2026-11-26`)

- **Fixes Landed on `mali-port-dev`**:
  - **Software BCn & Texture Shadow Sync (`vka_tex.c`)**: Defaulted `DM_VK_MALI_TEX_SHADOW_SYNC=1` so `mali_bc_dec` and texture uploads stay coherent with shadow buffers.
  - **Texel Buffer (`tbuf`) Image & View Recovery (`vka_draw.c`, `vka_tbuf.c`)**: Fixed `tbuf_img_ask` + `tbuf_view` handling, curing the 4.1–4.6 s GPU stall (`CS a8c2ca8a1bb62d7a`) and restoring the 3D Kick Off pitch, players, stadium, and lighting.
  - **NaN-Scan Format-Alias Filter (`vka_draw.c`)**: Filtered `vka_nan_pass()` attachments by active view format `R.cf[i]` (floating-point formats only), eliminating false-positive `NaN scan` reports when `0x3f` (`B10G11R11`) render target `serial 524` is attached with an `RGBA8_UNORM` (`37`) view (`cview`).
- **Verified Results on Xiaomi 15T Pro (`DM_VK_MALI_STAGING=1`, `DM_VK_PSO_ASYNC=0`, log `0100C49025D3E000-20261126-215559.log` & screen recording)**:
  - **Daytime / Sunny Kick Off**: Renders cleanly (menus, 3D players, grass, stadium, crowd, HUD, 30 fps pacing, audio, zero flashes).
  - **Nighttime Kick Off**: Renders cleanly overall (`GPU p50 17.78 ms`, `30.0 fps` in `215559.log`), with an intermittent brief bright flash ("nháy sáng") observed in some longer nighttime runs (user noted it is rarer/softer in 720p handheld).
  - **Eliminated Causes for Nighttime Flash**: Not `NaN`/`Inf` in graphics RTs or compute images (`DM_VK_NANSCAN=1`/`2` with float filter = 0 hits), not `DM_VK_CLASSIC_RP=1`, not `DM_VK_BAR_NARROW=0`, not `DM_VK_UBWC=0`, not `DM_VK_PASS_KEEP=0`, not `DM_VK_UB_DEFER=0`, not `DM_VK_TBUF=2`, not `DM_VK_MALI_INTERVAL_CACHE=0`, and not `DM_VK_MALI_BATCH_READBACK=0`.
- **Remaining Known Issues (Not Claimed Resolved)**:
  1. **Intermittent nighttime brightness flickering** ("nháy sáng" during nighttime Kick Off matches).
  2. **Startup black flickering and previous Mali `GROUP_ERROR_FATAL` (`status(0xb0002c2)`)** observed during menu boot in earlier runs (e.g., `212222.log:387-390`, `215115.log:402-405`), not independently proven resolved.
  3. **Texture prepare / GPU->CPU sync overhead**: `M5C texprof` (`215559.log:1102`) measured `gw_sync 5248.9 ms` + `dirty_scan 1319.9 ms` per 1,800 prepares (`texture prepare ~8 ms/frame`, reading `HOST_COHERENT` uncached shadow memory via CPU `memcpy`).
  4. **Memory & visual correctness**: Not all visual or memory correctness issues are claimed resolved (long-session stability, resource lifetime validation, and `HOST_CACHED` vs `HOST_COHERENT` remain open for the next phase).

## 2. Verified Toolchain & Test Environment (Windows)

- **Python**: `Python 3.14.6`
- **JDK**: `openjdk 17.0.21.0.2` (`C:\Users\lydan\.jdks\ms-17.0.21.0.2`); `jbr-21.0.11` also present.
- **Android SDK**: `C:\Users\lydan\AppData\Local\Android\Sdk`
  - NDK: `28.2.13676358`
  - CMake / Ninja: `cmake 3.22.1`
  - Build-tools: `34.0.0`, `35.0.0`, `36.0.0`
  - `adb.exe`: `platform-tools\adb.exe`
- **Sandbox constraint**: Default sandbox blocks writes to `C:\Users\lydan\.gradle` and `C:\Users\lydan\.android`, so `gradlew.bat` and `adb.exe` require workspace-local env dirs (e.g. `GRADLE_USER_HOME` / `ANDROID_USER_HOME` if offline) or user-approved unsandboxed execution when building/deploying.
- **Baseline Python tests run on `2026-11-26`**:
  - `test_android_games.py`: 3/3 passed.
  - `test_vk_android_abi.py`: 6 passed, 6 skipped (`no C compiler`, `SPIRV-Tools not installed`).
  - `test_docs.py`: 10/11 passed; `test_relative_links_and_anchors_resolve` failed on 40 pre-existing broken links in upstream/Peanuts docs (`.github/README.md`, `docs/banana-native-README.md`, etc.). All `docs/mali-port/` links and `AGENTS.md` word-count (`<= 1500`) / no-game-count checks must remain passing.

## 3. Verified Implementation Inventory (Current `dm/gfx/vk_android` & Host)

### 3.1 Device Gating & Driver Detection (`vka_dev.c`, `vka_readiness.c`)
- `V.mali_staging` is enabled **only** when `DM_VK_MALI_STAGING` env var is `"1"`/`"true"` (`vka_dev.c:316-318`). Without it, `draws_on()` (`vka_draw.c:61`) disables draws/dispatches when `!V.placed && !V.fd_alias`.
- `V.guest_type` prefers `DEVICE_LOCAL | HOST_VISIBLE | HOST_COHERENT | HOST_CACHED` (`vka_dev.c:395-397`).
- `vka_readiness.c` probes `memory.placedUsable` and `memory.fdAlias`, which both fail when Mali stock driver lacks placed maps and opaque FD export; there is currently no zero-copy (`VK_EXT_external_memory_host`, etc.) probe or Mali staging status in `vka_readiness.c`.

### 3.2 Memory Pools & Shadow Buffers (`vka_mem.c`, `vka_draw.c`, `vka_exec.c`, `vka_tex.c`)
- `place()` (`vka_mem.c`): When `V.mali_staging` is active, allocates a `VkBuffer` (`seg_buffer(n)`) and `VkDeviceMemory` using `HOST_VISIBLE | HOST_COHERENT` memory, maps it persistently into `s.mali_mapped`, runs initial `memcpy(p, (void *)lo, n)`, and inserts `seg_t` into `g_sg`. Guest pages `[lo, hi)` are not remapped; `join()`, `contiguous_segs_due()`, and `compact()` skip `mali_mapped` / `V.mali_staging` segments.
- Current sync helpers (`vka_mem.c`):
  - `vka_mali_sync_to_gpu(addr, size)` & `vka_mali_sync_ro(addr, size)`: Resolve NVN virtual/sparse pool addresses via `mali_sync_dir()` (`nvn_sparse_run()` + `mtl_pool_need()`), with the historical 16 MiB clamp removed. `vka_mali_sync_ro()` coalesces RO shadow syncs into sorted disjoint intervals (replacing the obsolete 128-entry direct-mapped cache; `DM_VK_MALI_INTERVAL_CACHE=0` falls back to uncached sync).
  - `vka_mali_sync_from_gpu(addr, size)`: Copies `s.mali_mapped` back to guest RAM; actively called in `vka_tex_prepare()` (coalesced retired `g_gw` ranges before re-upload) and `copy_bt()` (`vka_exec.c`) for GPU->CPU coherency.
  - `vka_draw.c` (`tbuf_img_ask`, `tbuf_view`, `ubo_desc`, `ssbo_desc`, `vin_bind`, `inst_ib`, indirect draw/dispatch) guards CPU->shadow syncs with `!vka_tex_gw_since(..., 0)` so CPU syncs do not overwrite GPU-written shadow buffers.

### 3.3 Software BCn Decoding (`vka_bc_dec.cpp`, `vka_tex.c`, `vka_exec.c`, `vka_draw.c`)
- Uses `dm/peanuts/third_party/bc_decoder` (`MPL-2.0`, Skyline Team / SwiftShader derivative) to decode `BC1..BC5`, `BC7` -> `RGBA8` (`UNORM`/`SRGB`, bpp=4) and `BC6H` (`0x4F`/`0x50`) -> `RGBA16_SFLOAT` (bpp=8).
- `img_create_()` sets `im->mali_bc_dec = 1`, omits `VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT`, and enables `VK_IMAGE_USAGE_STORAGE_BIT` + `VK_IMAGE_CREATE_EXTENDED_USAGE_BIT` for uncompressed RTs >= 960x540 with `VK_FORMAT_FEATURE_STORAGE_IMAGE_BIT` and expanded 4-byte format list (`VKFL_MAX = 8`, including `VK_FORMAT_A2B10G10R10_UNORM_PACK32`).
- `vka_tex.c` (`upload_()`, `upload_sparse_parts()`, `upload_rows_tracked()`, `upload_bands_tracked()`) and `vka_exec.c` (`copy_bt()`) decode BCn on CPU before `vkCmdCopyBufferToImage`.

### 3.4 Depth Copies & Video (`vka_t2tpath.h`, `vka_exec.c`, `hle_codec_video.c`)
- `t2t_path()` routes exact-size cross-kind depth copies (e.g. `0x36` D32S8 -> `0x34` D32F) to `T2T_DEPTH_PLANE` (`t2t_depth_plane_copy()`), falling back to `T2T_DEPTH_DRAW` when depth format classes differ. Also adds `T2T_COLOR_DRAW`.
- `hle_codec_video.c` initializes decoder pools and fallback frames to `0xff000000u` instead of `0`.

## 4. Observed Code Gaps & Root-Cause Hypotheses (To Verify on Device)

> [!NOTE]
> **Historical Baseline Archive (`aad5e71`, Superseded by M3–M5C)**: Gaps A–D below (virtual-pool `sg_find` misses, the obsolete 128-entry direct-mapped sync cache, the 16 MiB sync clamp, 0-caller `vka_mali_sync_from_gpu()`, and `bcrt` / `mali_bc_dec` / `tbuf` desync) have been resolved in current `mali-port-dev` (Sections 1C–1D, 3.2).

- **Historical `aad5e71` symptoms**: Menus missing, football pitch invisible, players invisible, black/striped banners, outlines only.

- **Superseded `aad5e71` gaps**: (A) virtual-pool `sg_find` misses; (B) 128-entry sync cache & 16 MiB sync clamp; (C) 0-caller `vka_mali_sync_from_gpu()`; (D) `bcrt` / `mali_bc_dec` desync.

- **Still Open from Historical Audit**: `place()` still uses `HOST_COHERENT` rather than `HOST_CACHED`; Mali-G925 subgroup size 16 still runs `one-invocation subgroups`; startup black flickering, intermittent nighttime brightness flickering, and earlier Mali `GROUP_ERROR_FATAL (0xb0002c2)` remain open for verification.
