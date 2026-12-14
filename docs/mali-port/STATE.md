# Verified Project State & Audit

Last verified: `2026-12-14` (**`wt-u021` Mali Perf Stack `P1`–`P4` — `0.22.0-u021-p4a3-dirty` built, verified & installed** on `upstream-021-integration` over `598423e7`, `198/198` profiles, SHA-256 `C5A8E148...`; FC 27 A/B verified for `P1`–`P3-A.2`, **`P4-B DM_VK_MALI_AUTH_SKIP_DUP=1`** (`-98.9%` auth transitions), and **`P4-A DM_VK_MALI_DIRTY_OPT=0|1|2`** (`=1` recommended: `-8.3%` `scan_only` even at higher thermal load; `=2` cuts SIGSEGV `-64.1%` at replay-thread DRAM hash cost); **BOTW `01007EF00011E000` full-stack regression PASS** in `165430.log`). Previous **Operation Guardian (`0.22.0-guardian`)**, `ic-g19-validated` (`cdc9963f`), `h2b-eclipse-validated`, `h2a-writeback-validated` (`0343c916`), `fidelity-unified-checkpoint` (`b828064b`), `fidelity-tsr-checkpoint` (`1a41b1b1`), `fidelity-fluidmotion-checkpoint` (`1e2e216a`), `fidelity-fg-x2-validated` (`28ba2331`), and `m10c-validated` (`5e7e5dc6`) preserved.

## 1. Git & Workspace Verification

**Current Infinity Castle checkpoint (IC-G18B).** Faux123 B, stock ARM r49p1 C, and PanVK G925 E passed standalone varying/discard coverage, D24 depth, and reproducibility against the unchanged CPU reference. Faux123 A and PanVK G925 D failed native VS-only coverage with 4315 writes in the all-negative case. D/E completed through direct loading of the verified G925 ICD after the standalone hooked loader crashed during initialization. Runtime validation-layer status, guest enable mask, guest CLIP/CULL operation, production equivalence, and crash causality remain UNKNOWN. APK `0.20-icg14-diagnostic` remains the game baseline. [IC-G18B results](IC_G18B_EMULATION_EQUIVALENCE_REPORT.md) · [IC-G18 A evidence](IC_G18_CLIPPING_EQUIVALENCE_REPORT.md)

**IC-G18C device checkpoint.** N1/N1c and unclipped U1/Uc passed on Faux123 and PanVK G925. N2 passed on Faux123 and failed on PanVK G925, which wrote 4315 depth samples and returned a negative `ClipDistance` in the all-negative fixture. The 160 depth and 96 color readbacks reproduced across both launches per configuration. The native behavior is configuration-dependent. The guest evidence verifies a runtime value written to `ClipDistance[0]`. Effective guest mask, operation and guest instruction PC remain UNKNOWN. [IC-G18C report](IC_G18C_NATIVE_CONTROL_GUEST_SEMANTICS_REPORT.md)

**IC-G18D acquisition checkpoint.** The local NUP update `917504` and all three NSO Build IDs match the profile and HLE capture. Native reference acquisition is BLOCKED because the checked local tools and captures provide no trace-capable path for the exact build and draw. There is no new guest register evidence. [IC-G18D report](IC_G18D_GUEST_REFERENCE_ACQUISITION_REPORT.md)

**IC-G18E differential checkpoint.** Eden Nightly `4ddefde5e1` omits unsupported ClipDistance stores on stock Mali. On verified PanVK G925, the synthetic discard-first variant matches the late-depth CPU reference. Discard after the first atomic leaves side effects. Forced early tests produce excess depth/stencil for both tested native and emulated configurations. Existing Eden shader dumps do not identify the target draw or resolve its guest mask and operation. Eden unmapped reads remain a separate finding. [IC-G18E report](IC_G18E_EDEN_DIFFERENTIAL_REPORT.md)

**IC-G18V independent verification checkpoint (Gemini handover).** Independently audited all 784 prior readbacks, 23 pinned Eden files, 31 SPIR-V modules, 7 stock crash logs, and staged PanVK binaries with an exact-rational 4D Sutherland-Hodgman + Vulkan top-left CPU oracle, plus 22 new device runs across ARM Stock `r49p1`, PanVK G925, and Faux123. Confirmed core Codex conclusions, extended `E`/`L`/`Ea`/`F` directly to ARM Stock `r49p1` (`S_E` 5/5 PASS), ran first GPU `CLIP` vs `CULL` discriminator (`P_CULL_late`/`F_CULL_late` PASS, `P_CULL_vsonly` FAIL), proved both PanVK G925 and Faux123 lower native `ClipDistance`/`CullDistance` to FS discard (`Da==Ea` byte-identical, `F_N_early` FAIL), and corrected 3 Eden log omissions (NSO Build IDs ARE printed at `eden_log.txt.old.txt:334-337`; 5 `Geometry streams is not implemented` exceptions at `:946` produced the 4 `.ash` dumps). IC-G19 remains LOCKED pending IC-G18F guest capture. [Handover](CODEX_TO_GEMINI_HANDOVER.md) · [IC-G18V report](IC_G18V_INDEPENDENT_VERIFICATION_REPORT.md) · [Evidence matrix](IC_G18V_EVIDENCE_MATRIX.md) · [IC-G18F proposal](IC_G18F_GUEST_CAPTURE_PROPOSAL.md)

**IC-G18F guest state acquisition (Android research pivot — Option A authorized, `2026-12-06`).** Isolated WSL2 Linux `eden-cli` (`4ddefde5e1`) compiled cleanly (`[456/456]`), verified 8/8 NCA SHA-256 hashes across Base XCI + Update v1.80 (`917504`) NSP, verified all 4 v1.80 NSO Build IDs, and validated instrumentation on Base v1.00 (`7,372` splash/UI draws archived in `.mali-dev/diagnostics/ic-g18f/linux-v100-archive/`: `0x544=0xFF` explicit `SINK_TRACK` write, `0x650=0x0` with 0 writes; supplementary only). Update v1.80 hit an unresolved platform-specific boot blocker (`2162-0001` at `APK2-Switch-Shipping.nss + 0xAABCB8`) on WSL2 x86_64 across all tested configs. Linux checkpoint preserved; pivoting to **Option A** (isolated ARM64 NCE Android research APK `Eden IC-G18F Research` from pinned `4ddefde5e1`). Production MaliPeanutGPT code untouched; IC-G19 remains LOCKED. [Linux checkpoint](IC_G18F_LINUX_CHECKPOINT.md) · [Resume checkpoint](IC_G18F_RESUME_CHECKPOINT.md)

**IC-G18F Android capture checkpoint (`2026-12-06`).** Verified and installed the isolated Gemini Eden ARM64 research APK from pinned `4ddefde5e1`. The Xiaomi 15T Pro run matched all four v1.80 (`917504`) NSO Build IDs. Read-only NUP correlation verified exact captured SPH and instruction bytes for primary shader `206f0c6f284f21e1` on draw 17541 and secondary pair `7ae2d605ff360404` / `d64c6e2e7d9f058c` on draw 17940. Both draws record guest-written `0x544=0xFF`, SPH mask `0x01`, and effective emulator `0x650=0x0` with empty write history. The bounded run yielded one exact record per target and did not establish authoritative guest CLIP/CULL operation under the original criteria. **IC-G19 remains LOCKED.** [Handover](IC_G18F_ANDROID_HANDOVER_REPORT.md) · [Capture](IC_G18F_ANDROID_CAPTURE_REPORT.md) · [Evidence matrix](IC_G18F_EVIDENCE_MATRIX.md)

**IC-G18F autonomous closure checkpoint (`2026-12-06`).** Incrementally instrumented the isolated Eden APK and captured four byte-verified primary draws plus two secondary draws on Xiaomi 15T Pro without manual gameplay. The six draws bind Maxwell class `0xB197`, subchannel 0 and channel generation 1. All show guest-written `0x544=0xFF` and Eden-initialized live and shadow `0x650=0x0` with empty write history. Both guest early-Z words are zero. The four primary coefficient vectors are `(+0,+0,+0,-0)`. The 8,835-byte trace and prior archive passed hash checks. Closure is **BLOCKED** on authoritative guest operation provenance. **IC-G19 remains LOCKED pending Technical Lead review.** [Closure](IC_G18F_CLOSURE_REPORT.md) · [Automation](IC_G18F_AUTOMATION_REPORT.md) · [Evidence matrix](IC_G18F_EVIDENCE_MATRIX.md)

**IC-G18G-R Final Blade research gate complete (`2026-12-07`, elapsed `35 min`, Recommendation A — READY FOR IC-G19 GENERAL IMPLEMENTATION; IC-G19 REMAINS LOCKED pending explicit approval).** Zero production code or APK changes (`153/153` profiles preserved). (A) Primary NVIDIA `clb197.h` + Tegra X1 `gm20b/gr/sw_method_init.bin` (`idx=1176`) verify `class=0xB197 reg=0x650 (0x1940) = 0x00000000` (`CLIP`) on every `GM20B` context creation (`VERIFIED`), corroborated by Nouveau `ctxgm20b.c`, retail Switch `deko3d`, and real `subsdk0` (`SUPPORTED INFERENCE` for uninspected Horizon OS `nvdrv`). (B) Scanned `128,449 / 128,449` (`100%`) Demon Slayer v1.80 shaders: `11,926 / 16,538` (`72.11%`) VS write `ClipDistance`, `100%` static plane 0 (`0x01`), `0` dynamic indexing, max generic loc `<= 7`, `0/4` GS touch `ClipDistance`, `0/101,593` PS read `ClipDistance`, `0` TCS/TES. (C) On Xiaomi 15T Pro ARM stock `r49p1` (`fork()`ed `ic_g18gr_probe`), `M1`/`M2`/`M3a`/`S1` all reproducibly `SIGSEGV (11)` (`2/2`), proving any static `OpStore` to `BuiltIn ClipDistance` crashes `libGLES_mali.so`; both production candidates (`M4` lowered primary + synth FS `8.14–8.39 ms`, `S3` lowered secondary + prologue FS `13.69–13.98 ms`, `15/15` `spirv-val` PASS) compiled `VK_SUCCESS` (`2/2`). (D) Coupled `GEQUAL` PrePass → `EQUAL` 7-RT BasePass + Stencil (`0x5A`) + SSBO Atomics on the same `D24S8` achieved `0` coverage/coupling/S8/RT0..RT6/atomic errors across all 5 finite cases (`pos_ctrl`, `all_neg`, `mixed_w3`, `neg_zero`, `near_clip`) for both `E_opaque` and `E_masked` (`0/300` repro mismatches); nonfinite `nan_vert` documented as a verified Mali limitation. (E) Designed minimal capability-gated `!V.clip_dist` lowering in `vka_spvpatch.c`/`vka_shader.c`/`vka_pso.c` with zero `vka_gkey` change and 8 fail-closed guards. [Final report](IC_G18GR_FINAL_RESEARCH_REPORT.md) · [0x650 provenance](IC_G18GR_0650_PROVENANCE_REPORT.md) · [Shader inventory](IC_G18GR_SHADER_INVENTORY.md) · [Compiler matrix](IC_G18GR_PIPELINE_TEST_MATRIX.md) · [Coupled equivalence](IC_G18GR_RENDERING_EQUIVALENCE_REPORT.md) · [IC-G19 proposal](IC_G19_IMPLEMENTATION_PROPOSAL.md)

- **Repository**: `<REPO_ROOT>`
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
  1. No `.apk` file and no CMake `build_test/` directory exist inside `<REPO_ROOT>`.
  2. [PROJECT_CONTEXT.md](../archive/PROJECT_CONTEXT.md) (lines 169, 187) references an external directory (`<USER_HOME>\peanuts-native-mali\build_test`) and states the last tested APK was built at commit `1e401fa` (`vka: optimize shadow buffer sync, fix depth plane compatibility and eliminate video green flash`).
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

## 1E. `wt-u021` Mali Performance Stack (`P1`–`P4`, `2026-12-14`)

- **Branch & Build**: `upstream-021-integration` (`P1`–`P3-A.2` committed at `598423e7`; `P4` checkpoint verified on `MaliPeanutGPT-BridgeTest-0.22.0-u021-p4a3-dirty.apk`, `P4A3-DIRTY`, `137,129,817` bytes, SHA-256 `C5A8E14833B8EE321E7CA61E6299D973AA2A041B6344C477E791AA47DCEFF261`, `verify_apk.py PASS 198/198`, installed on Xiaomi 15T Pro).
- **Verified Isolated Toggles & Guardrails (all live-toggleable via `vka_ctl.c` and documented in `docs/env_switches.tsv`)**:
  1. **P1 (`DM_VK_MALI_CBT_DIRECT=0/1`, default `0`, or `1` under `BCn=3`)** (`vka_exec.c`): Zero-copy SSBO or GPU `vkCmdCopyBuffer` bounce BCn decode in `copy_bt()`, enforcing `>= 256`-byte alignment (`vka_mali_bc_scratch_align()`), stride/slice, `sb_range`, and compute workgroup limits. Verified on FC 27 (`154258.log`, `165002.log`): `readback_wait` `814..957` -> **`0 (0.0 ms)`**, `copy_bt` `0 (0.00 MB)`.
  2. **256B Scratch Alignment (`DM_VK_MALI_SCRATCH_ALIGN_256=1` default on Mali)** & **`BCn=3 (GPU Advanced)`** (`vka.h`, `vka_tex.c`, `vka_exec.c`, `vka_draw.c`, `Prefs.java`, `GameSettings.java`): Eliminates the Dec 2 `V.sb_align=64` Mali CSF small/tail-mip blocky-grass artifact while keeping `w >= 16 && h >= 16 && w*h >= DM_VK_MALI_BC_MIN_PX` on CPU uploads and decoupling GPU-written `copy_bt()` regions so `BCn=3` achieves both clean grass and `readback_wait = 0`. `Advanced › BCn Decoder` UI reordered to `Auto (2) -> GPU Advanced (3) -> GPU (1) -> CPU (0)` without changing persisted enum values (`0..3`).
  3. **P2-A (`DM_VK_MALI_TRACKED_SCAN=0/1`, default `0`)** (`vka.h`, `vka_tex.c`): Compact `g_tracked[]` list for `dirty_scan` in `vka_tex_prepare()`. Verified on FC 27: `-37%` to `-49%` pre-kickoff `dirty_scan` overhead.
  4. **P2-B (`DM_VK_MALI_AUTH_BLOOM=0/1`, default `0`)** (`vka_mem.c`, `vka_selftest.c`): Seqlock-guarded 4096-bit (`64 KiB`-chunk) bloom filter + 16-entry wide-range table (`> 4 MiB`) + `ovf` flag for `g_gpu_auth[]` lock-free miss fast path on confirmed physical ranges. On-device selftest `m6d auth-bloom: PASS`; FC 27 A/B (`144930` vs `145107`): `auth_cpu_ns` `-91.8%` pre-match, `-79.7%` transition, `-36%` to `-47%` in-match, `evict=0`, `coll=0`.
  5. **P3-B (`DM_VK_MALI_DRV_STAMP_GUARD=0/1`, default `0`)** (`vka_draw.c`): Value-change guard on `OP_BIND_SSBO/TEX/SAMP/IMG` and graphics `OP_PUSH_CONST` (separating compute `b->compute == 1`). FC 27 A/B (`153114` vs `153230`): `DM_VK_DRV_STAMP` hit rate **`0%` -> `100%`** across `69%–88%` redundant binds; `driver segments` write time `~0.70` -> **`~0.40 us/draw` (`-43%`)**.
  6. **P3-A.2 (`DM_VK_MALI_TBUF_GPU_SYNC=0/1`, default `0`)** (`vka_tex.c`): Direct GPU-to-GPU `vkCmdCopyBufferToImage` (up to 3 exact texel-bounded regions) for `NVN_TEXTURE_TARGET_BUFFER` (`tgt 10`) via `vka_addr_run()` (preserving `g_tmu -> g_rw` lock order and `tbuf_gw_on()=0` per ADR-007), skipping `sync_from_gpu` when `CPU_NO_ACCESS=1` + `vka_mali_auth_mark_gpu()`, and permitting already-submitted `V.q` writes (`x->fence > 0`) while blocking `x->fence == 0`, `x->seq <= w->seq`, and dirty CPU pages. FC 27 A/B (`164805` vs `165002`, 5,700 prepares): `M8B` fallbacks `12,150 hits + 388 misses` -> **`0` (`100.0%` GPU→GPU, `13,174` copies / `2,197.41 MB`)**, `gw_sync + gw_up` `3,339.5 ms` -> **`261.7 ms` (`-92.2%` total, `-94.9%` in-match)**, `bytes_from_gpu` `1,830.87 MB` -> **`9.77 MB` (`-99.47%`)**, `texture prepare` `~2.0` -> **`~1.3 ms/f`**, steady `59.7–60.2 fps` in-match, `0` new `[RED]`.
  7. **P4-B (`DM_VK_MALI_AUTH_SKIP_DUP=0/1`, default `1` on Mali)** (`vka_mem.c`, `vka_ctl.c`): Fast-skips redundant `mali_auth_insert_one()` bloom/seqlock updates and transition counts under `g_gpu_auth_mu` when `[lo, hi)` is already completely covered by an existing `g_gpu_auth[]` interval (covered by Step 8 unit test in `vka_mali_auth_bloom_selftest_unit()`). Verified on FC 27 (`171715.log`, `171928.log`, `174956.log`–`175626.log`): `M6D auth transitions` reduced **`169,582` -> `1,856–2,002` (`-98.9%`)**.
  8. **P4-A (`DM_VK_MALI_DIRTY_OPT=0|1|2`, default `0`, recommended `=1`)** (`vka.h`, `vka_tex.c`, `vka_ctl.c`):
     - `=1` (**P4-A.1, recommended**): Checks interior dirty pages (`in_dirty`) before `dm_guest_unmapped()` + `nvn_dirty_protect(RO)` in `img_edges_clean()` and skips redundant double `img_edges_take()` border re-hashing on clean edges. FC 27 3-way A/B (`174956` `=0` vs `175130` `=1` vs `175626` `=2`): avoids `+4,112` wasted `mprotect(RO)` calls and `+922` duplicate edge re-hashes per 300 prepares, reducing in-match `scan_only` (`dirty_scan - dirty_up`) from **`256.4 ms` -> `235.0 ms` (`-8.3%`)** even at higher thermal load (`40.7°C` vs `37.5°C`) with zero DRAM overhead.
     - `=2` (**P4-A.1 + P4-A.2 `hot_mode` experimental**): Adds 4-way unrolled `ft_hash()` + leaky-bucket (`+4/-1`, enter `>=24`, exit `60` clean) streaming for `<=256 KiB` `tgt 10` buffers. Cuts game-thread SIGSEGV faults **`-64.1%`** (`+126,002` -> `+45,215` / 300f) and `d_dirty_up` (`-66%`), but promotes `17–21` buffers with `88%` unchanged hash checks (`5,125/5,841` skips / 300p), raising replay-thread `scan_only` (`358.8 ms`) due to DRAM read bandwidth; kept opt-in (`=2`) for research while `=1` is the recommended net win.
- **BOTW Full-Stack Regression (`01007EF00011E000`, `165430.log`)**: **PASS** on `0.22.0-u021-p3a2-tbuf` with full stack enabled (`BCn=3`, `CBT_DIRECT=1`, `TRACKED_SCAN=1`, `AUTH_BLOOM=1`, `DRV_STAMP_GUARD=1`, `TBUF_GPU_SYNC=1`, `PASS_DUP_NULL=1`, `CLASSIC_RP=1`, `TBUF_GW=0`): `1,054` frames (up to `4,251` draws/frame), **`0` non-mtl `[RED]`**, `readback_wait=0`, `M11C dup_diag 8328/8328 dropped`, `DM_VK_DRV_STAMP=100%` (`driver segments 0.00 us`), `texture prepare 0.4–0.8 ms/f`, `0` crashes/hangs.

## 2. Verified Toolchain & Test Environment (Windows)

- **Python**: `Python 3.14.6`
- **JDK**: `openjdk 17.0.21.0.2` (`<USER_HOME>\.jdks\ms-17.0.21.0.2`); `jbr-21.0.11` also present.
- **Android SDK**: `<USER_HOME>\AppData\Local\Android\Sdk`
  - NDK: `28.2.13676358`
  - CMake / Ninja: `cmake 3.22.1`
  - Build-tools: `34.0.0`, `35.0.0`, `36.0.0`
  - `adb.exe`: `platform-tools\adb.exe`
- **Sandbox constraint**: Default sandbox blocks writes to `<USER_HOME>\.gradle` and `<USER_HOME>\.android`, so `gradlew.bat` and `adb.exe` require workspace-local env dirs (e.g. `GRADLE_USER_HOME` / `ANDROID_USER_HOME` if offline) or user-approved unsandboxed execution when building/deploying.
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
