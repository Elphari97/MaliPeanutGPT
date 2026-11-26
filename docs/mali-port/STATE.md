# Verified Project State & Audit

Last verified: `2026-11-26` (Milestone 0 — Initialization).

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
- **Conclusion**: Reproducing an APK build directly from `HEAD` (`aad5e71`) and capturing fresh device logs/screenshots on Xiaomi 15T Pro is required in **Milestone 1** before making any renderer changes.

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

### 3.2 Memory Pools & Shadow Buffers (`vka_mem.c`, `vka_draw.c`)
- `place()` (`vka_mem.c:506-536`): When `V.mali_staging` is active, allocates a `VkBuffer` (`seg_buffer(n)`) and `VkDeviceMemory` using the **first** `HOST_VISIBLE | HOST_COHERENT` memory type (not preferring `HOST_CACHED` or `DEVICE_LOCAL`), maps it persistently into `s.mali_mapped`, runs initial `memcpy(p, (void *)lo, n)`, and inserts `seg_t` into `g_sg`. Guest pages `[lo, hi)` are not remapped.
- `unplace()` (`vka_mem.c:741-754`): Defers `vkUnmapMemory` / `vkDestroyBuffer` / `vkFreeMemory` asynchronously via `vka_after(vka_fence_last() + 1, mali_seg_destroy, copy)`.
- Sync helpers (`vka_mem.c:1103-1166`):
  - `vka_mali_sync_to_gpu(addr, size)`: uncached `memcpy` from guest RAM to `s.mali_mapped`, clamped to 16 MiB and segment bounds (`sg_find(addr)`).
  - `vka_mali_sync_ro(addr, size)`: 4-way probe over `g_mali_sync_cache[128]` keyed by epoch (`vka_mali_sync_reset()` at submission begin and `vka_rp_ub_defer()`), clamped to 16 MiB.
  - `vka_mali_sync_from_gpu(addr, size)`: copies `s.mali_mapped` back to guest RAM, **currently has 0 call sites**.

### 3.3 Software BCn Decoding (`vka_bc_dec.cpp`, `vka_tex.c`, `vka_exec.c`, `vka_draw.c`)
- Uses `dm/peanuts/third_party/bc_decoder` (`MPL-2.0`, Skyline Team / SwiftShader derivative) to decode `BC1..BC5`, `BC7` -> `RGBA8` (`UNORM`/`SRGB`, bpp=4) and `BC6H` (`0x4F`/`0x50`) -> `RGBA16_SFLOAT` (bpp=8).
- `img_create_()` sets `im->mali_bc_dec = 1`, omits `VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT`, and enables `VK_IMAGE_USAGE_STORAGE_BIT` + `VK_IMAGE_CREATE_EXTENDED_USAGE_BIT` for uncompressed RTs >= 960x540 with `VK_FORMAT_FEATURE_STORAGE_IMAGE_BIT` and expanded 4-byte format list (`VKFL_MAX = 8`, including `VK_FORMAT_A2B10G10R10_UNORM_PACK32`).
- `vka_tex.c` (`upload_()`, `upload_sparse_parts()`, `upload_rows_tracked()`, `upload_bands_tracked()`) and `vka_exec.c` (`copy_bt()`) decode BCn on CPU before `vkCmdCopyBufferToImage`.

### 3.4 Depth Copies & Video (`vka_t2tpath.h`, `vka_exec.c`, `hle_codec_video.c`)
- `t2t_path()` routes exact-size cross-kind depth copies (e.g. `0x36` D32S8 -> `0x34` D32F) to `T2T_DEPTH_PLANE` (`t2t_depth_plane_copy()`), falling back to `T2T_DEPTH_DRAW` when depth format classes differ. Also adds `T2T_COLOR_DRAW`.
- `hle_codec_video.c` initializes decoder pools and fallback frames to `0xff000000u` instead of `0`.

## 4. Observed Code Gaps & Root-Cause Hypotheses (To Verify on Device)

Reported symptoms from the previous APK:
1. Menus are missing.
2. Football pitch is invisible.
3. Players are invisible.
4. Banners and intro graphics are black or striped.
5. Some objects only display outlines.
6. The game continues executing.

**Verified code-level gaps / defects observed during initialization audit** (causal link to each symptom must be verified in Milestones 1–4 via device logs, `DM_VK_*` switches, and `DM_NVN_CAPTURE`):

- **Gap A — Sparse Virtual Pool Buffer Sync Mismatch (`vka_mem.c` + `vka_draw.c`)**:
  - `vka_gpu_addr_run()` (`vka_mem.c:998-1010`) resolves virtual pool addresses via `nvn_sparse_run(addr, len, &physical)` and returns the physical segment's `VkBuffer` + offset.
  - However, `ssbo_desc()`, `vin_bind()`, `inst_ib()`, and `draw_body()` (`vka_draw.c`) pass the **virtual** address (`addr` / `di->ibuf`) to `vka_mali_sync_ro()`, whose `sg_find((uintptr_t)addr)` only searches physical segments! Any buffer living in an NVN sparse virtual pool (which [0100C49025D3E000/README.md](../../dm/games/0100C49025D3E000/README.md#android-bring-up) explicitly notes is used by EA SPORTS FC 27's pitch, players, ball, and stands) is **never synced** to the shadow buffer (`memcpy` skipped) and reads stale/zero shadow memory.
- **Gap B — `vka_mali_sync_ro()` Cache & Clamping (`vka_mem.c:1122-1150`)**:
  - Lookup checks 4 slots `(h + k) & 127`, but insertion always overwrites slot `h`, creating eviction churn on collisions.
  - Hard 16 MiB clamp (`size > 16 * 1024 * 1024`) silently truncates syncs on pools/buffers larger than 16 MiB.
  - Global `g_mali_sync_cache` has no thread synchronization if accessed outside the single recording thread.
- **Gap C — Missing GPU->CPU Shadow Sync (`vka_mem.c`, `vka_draw.c`, `vka_exec.c`)**:
  - `vka_mali_sync_from_gpu()` has 0 callers; compute/GPU writes to shadow buffers (SSBOs, indirect args written by GPU, buffer copies, readbacks) are not synchronized back when guest CPU or `vka_cpu_read` reads them.
- **Gap D — BCn Render-Target (`bcrt`) Flush vs `mali_bc_dec` (`vka_draw.c:525-549`)**:
  - When a pass renders into an uncompressed view of a `mali_bc_dec` texture (`bcrt_attach` -> `bcrt_flush`), `bcrt_flush()` copies the uncompressed shadow attachment into `vka_addr(im->mem + off)` (the shadow buffer, NOT guest RAM) and calls `vka_img_written(im)` (which sets `im->gpu_owned = 1`), leaving `im->img` (the RGBA8 `VkImage` sampled by later passes/UI) un-updated and frozen.
  - `copy_bt()` with `to_tex == 0` (`CopyTextureToBuffer`) on `mali_bc_dec` is skipped (`VRED_ONCE`).
- **Gap E — Untested Mali-G925 Driver Behavior (Zero-Copy, Memory Types, Subgroups, Format Features)**:
  - `place()` does not prefer `HOST_CACHED` or `DEVICE_LOCAL` memory types on Mali UMA.
  - Zero-copy options (`VK_EXT_external_memory_host`, `AHardwareBuffer`, `fd_alias`, etc.) have not been probed on Xiaomi 15T Pro's stock driver.
  - Mali-G925 subgroup size 16 triggers `g_sg_one` (1-lane fallback) in `vka_shader.c`, and `DM_VK_SUBGROUP_*` / shader behavior on Frostbite shaders has not been audited against device logs yet.
  - `d44b76a` (partial upload staging sync) has not yet been tested on-device at `HEAD` (`aad5e71`).
