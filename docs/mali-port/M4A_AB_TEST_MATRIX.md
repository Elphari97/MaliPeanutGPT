# Milestone 4A — Quick A/B Diagnostic Matrix

**Target APK**: `peanut-mali-gpt-0100C49025D3E000-milestone3-sync2-3d42b0e-dirty-debug.apk` (commit `264e483` / runtime `3d42b0e+dirty`)  
**Target Title**: EA SPORTS FC 27 (`0100C49025D3E000`)  
**Target Device**: Xiaomi 15T Pro (Dimensity 9400+, ARM Mali-G925, stock Vulkan driver `r49p1`)

---

## 1. Purpose

Before writing new memory or rendering architecture in Milestone 4B, isolate whether any portion of the current FC 27 rendering defects (black pitch/stadium in Kick Off, missing/corrupted HUD thumbnails, speckled player skin/kit corruption and floating legs in Team Selection) is caused by:
1. Stale SPIR-V shader library (`v-e084efc69b46` vs expected `v-c679ddfbc5db`).
2. Vulkan Dynamic Rendering (`VK_KHR_dynamic_rendering`) vs Classic Render Passes (`DM_VK_CLASSIC_RP=1`) on Mali `r49p1`.
3. Asynchronous PSO compilation skipping (`DM_VK_PSO_ASYNC=0`).
4. Asynchronous Vulkan worker thread (`DM_VK_WORKER=0`).
5. Parallel encoder thread (`DM_VK_ENC=0`).

**Strict Rule**: Change **only one variable per run** and capture the full runtime log + screenshots of the same 5 scenes.

---

## 2. Independent Test Configurations (`A0`–`A5`)

| ID | Shader Library on Pack | Extra Env Variable (`env.txt` / Launcher) | Hypothesis Tested |
|---|---|---|---|
| **A0** | `v-e084efc69b46` (original) | *(none — default Milestone 3 sync2)* | Control baseline (already captured in `0100C49025D3E000-20261126-144727.log`). |
| **A1** | **`v-c679ddfbc5db`** (updated) | *(none)* | Tests whether mismatched SPIR-V chain `e084efc69b46 -> c679ddfbc5db` causes shader/PSO or Kick Off black-screen issues. |
| **A2** | `v-c679ddfbc5db` (from A1) | `DM_VK_CLASSIC_RP=1` | Tests whether Mali `r49p1` `VK_KHR_dynamic_rendering` has render-target clear/load/store or attachment bugs bypassed by classic `VkRenderPass` + `imagelessFramebuffer`. |
| **A3** | `v-c679ddfbc5db` (from A1) | `DM_VK_PSO_ASYNC=0` | Tests whether background PSO compilation skips draws/pipelines on first encounter during Team Selection or Kick Off. |
| **A4** | `v-c679ddfbc5db` (from A1) | `DM_VK_WORKER=0` | Tests whether async worker thread submission causes cross-thread synchronization/timing races on Mali. |
| **A5** | `v-c679ddfbc5db` (from A1) | `DM_VK_ENC=0` | Tests whether parallel encoder recording (`vka_enc.c`) causes missing/corrupted command buffer state or secondary/encoder synchronization bugs. |

> **Note**: In `A2`–`A5`, keep **only that row's single environment variable** set (clear the previous test's variable before starting the next run). Every setting (`DM_VK_CLASSIC_RP`, `DM_VK_PSO_ASYNC`, `DM_VK_WORKER`, `DM_VK_ENC`) requires **force-stopping / restarting the game** to take effect cleanly.

---

## 3. Standard Scenes & Checklist per Run

Use identical game settings and navigate the exact same 5 scenes in every run:

1. **Main Menu** (Real Madrid / AS Roma background, player juggling ball, logo).
2. **Team Selection** (two teams standing side-by-side before Kick Off — check player skin/faces, kits, floating legs, and noisy grid rectangles behind UI).
3. **Player Skin & Body Parts** (zoomed/close inspection in Team Selection or Kick Off tunnel).
4. **Kick Off Match** (in-game pitch, stadium, players, ball — check whether pitch/stadium is still black or renders).
5. **HUD & Minimap** (bottom radar/minimap, top-left stamina/nameplate, bottom corner club badge).

---

## 4. Result Recording Table (To Be Filled After Testing)

| Run | Log File | Main Menu | Team Selection (Skin/Body/UI) | Kick Off Pitch & Players | HUD & Minimap | Key Log Findings (`VLOG` / `[RED]`) |
|---|---|---|---|---|---|---|
| **A0** | `0100C49025D3E000-20261126-144727.log` | Renders well (AS Roma / Real Madrid, minor UI box) | Speckled skin/arms, missing thighs/knees on yellow kit, grid noise in UI | Black pitch & players; only white/yellow sky/stadium silhouette briefly visible | Minimap works; bottom badges corrupted/garbled | `expected c679ddfbc5db, got e084efc69b46`; 15 `[RED]` lines |
| **A1** | *Deferred* | *Blocked on device (`v-c679ddfbc5db` not built on phone; `A2`–`A5` run on `v-e084efc69b46` with matching `ABI 3d4e8bb1e1e8`)* | | | | |
| **A2** (`DM_VK_CLASSIC_RP=1`, `v-e084`) | `0100C49025D3E000-20261126-151115.log` | Same as A0 | Same as A0 | Same as A0 (still black) | Same as A0 | `classic render passes (DM_VK_CLASSIC_RP)` active; 15 `[RED]` lines (same as A0) |
| **A3** (`DM_VK_PSO_ASYNC=0`, `v-e084`) | `0100C49025D3E000-20261126-151404.log` | Same as A0 | Same as A0 | Same as A0 (still black) | Same as A0 | `DM_VK_PSO_ASYNC=0` active; 15 `[RED]` lines (same as A0) |
| **A4** (`DM_VK_WORKER=0`, `v-e084`) | `0100C49025D3E000-20261126-151617.log` | Same as A0 | Same as A0 | Same as A0 (still black; pause card appeared cleanly for Griezmann portrait, text showed vertical striped blocks) | Same as A0 | `DM_VK_WORKER=0` active; extra `[RED] vk: submission commit on another thread than the first` |
| **A5** (`DM_VK_ENC=0`, `v-e084`) | `0100C49025D3E000-20261126-152108.log` | Same as A0 | Same as A0 | Same as A0 (still black) | Same as A0 | `DM_VK_ENC=0` (`encoder off`) active; 16 `[RED]` lines (+1 `fence 1103 not reached after 2.0 s`) |

---

## 5. Diagnostic Conclusions from M4A (`A0`, `A2`–`A5`)

1. **Dynamic Rendering is NOT the cause**: `A2` (`DM_VK_CLASSIC_RP=1`) produced identical black pitch/skin/UI corruption.
2. **Async PSO Skipping is NOT the cause**: `A3` (`DM_VK_PSO_ASYNC=0`) produced identical results (`0` draws skipped waiting).
3. **Parallel Encoder Thread is NOT the cause**: `A5` (`DM_VK_ENC=0`) produced identical results.
4. **Async Worker Thread is NOT the cause of the black pitch/corrupted UI**: `A4` (`DM_VK_WORKER=0`) still had a black Kick Off pitch and vertical-striped UI text (though the pause/lineup card rendered a clean 2D player portrait, confirming 2D RGB/RGBA UI blits work while text/atlas/tiled or virtual-aliased resources corrupt).
5. **Remaining Primary Root Causes to Target in Milestone 4B**:
   - **Virtual Pool / Aliased Physical Memory (`[RED] virtual pool 0x4025fd4a00: aliasing physical pool pages is not yet on Android`)** — notice this `[RED]` line appears in **every** run (`A0`–`A5`)! Combined with `DM_VK_MALI_STAGING=1` (no `fd_alias` / zero-copy `AHardwareBuffer` aliasing on Mali stock driver) and `raw global memory` (`gmem_map` / GPU-written textures / `texel buffers`), textures/vertex/constant data backed by virtual/aliased pools or GPU-written/copied staging paths are prime suspects for the black Kick Off pitch, striped font/UI atlases, and speckled Team Selection player textures.
   - **A1 (`v-c679ddfbc5db`)** remains optional/deferred via PC build (`.NET 10.0 Runtime` + `pack_android.py`) if needed before/during M4B.
