# H2A Final Report — BOTW Terrain/Feet-Sinking Fix & ZeroFG Finalization

- **Milestone**: Operation Hyrule II — H2A (Geometry & Terrain Correctness + ZeroFG Selection)
- **Branch / Tag**: `operation-hyrule-ii` / `h2a-writeback-validated`
- **Target Device**: Xiaomi 15T Pro (Dimensity 9400+, ARM Mali-G925-Immortalis MC12, stock Vulkan `1.3.278` `v1.r49p1-03bet0`)
- **Primary Title**: The Legend of Zelda: Breath of the Wild (`01007EF00011E000`, Update `1.6.0` / `v786432`)

---

## 1. Original BOTW Symptoms

- On grassy terrain (`uking_terrain`), Link's boots and lower legs appeared submerged below the grass surface, while rocky/stone patches rendered his boots intact.
- When jumping and landing on grass, the landing dust effect spawned at the correct ground surface, and immediately afterward Link's feet became buried again.
- Diagnostic isolation (`DM_VK_SKIP_FS=0be4e3785a75d043,119f184b373462f4,2ddf627033c66410` at frame `1280` of `102353.log`) hid the terrain and revealed Link's feet and boots completely intact, ruling out character geometry/skinning/physics corruption and isolating the cause to terrain occlusion / GPU-to-CPU terrain height readback mismatch.
- `DM_VK_MALI_PASS_DUP_NULL=1`, `DM_VK_MALI_SW_CACHE=0`, `DM_VK_PUSH_DELTA=0`, `DM_VK_UB_DEFER=0`, and ASTC (`transcodes=0`) were all ruled out as causes.

---

## 2. External Research & Architectural Comparison

- **External Credit**: `BOTWRecompAndroid` ([commit `cdf114215eded19b89f847b923737656f0500b93`](https://github.com/mamcjr/BOTWRecompAndroid/commit/cdf114215eded19b89f847b923737656f0500b93), [Issue #43](https://github.com/mamcjr/BOTWRecompAndroid/issues/43), release `v0.2.2-beta`) fixed the exact same feet-sinking symptom in BOTW.
- **Root Cause in `BOTWRecompAndroid`**: Incorrect GPU write-back ordering after readback ring-buffer wraparound in `runtime/nvn/vulkan/exec.c` (`wb_queue()` / `wb_apply()`), allowing older GPU results to overwrite newer results at the same guest address (including `1x1` render targets used for terrain height under Link's feet).
- **Architectural Differences in `MaliPeanutGPT`**:
  - `MaliPeanutGPT` (`dm/gfx/vk_android/`) does **not** use a separate `wb_queue()`/`wb_apply()` staging ring buffer (`vka_readback.inc` is only for the Android companion UI texture inspector).
  - Instead, `MaliPeanutGPT` uses two separate GPU-to-guest writeback paths:
    1. **`g_gw` + `vka_tex_gw_sync_done()` + `vka_mali_sync_from_gpu()`** (`vka_tex.c`, `vka_mem.c`) for buffer copies/fills/updates, SSBO/tbuf stores, and `CopyTextureToBuffer`.
    2. **`vka_tex_writeback()` (`g_wb`)** (`vka_tex.c:3827-3855`, called at `vka_exec.c:891`) for linear render targets (`img_wb_kind(im)`) and block-linear mips (`tiled_wb_record`).
  - `g_gw` is a dynamically grown array (`realloc`) sharing a single Mali shadow buffer per guest address (no ring-buffer wraparound).

---

## 3. Root Cause Analysis

In `dm/gfx/vk_android/vka_tex.c` (`vka_tex_writeback()`):
1. When BOTW renders to a linear render target (`NVN_TEXTURE_FLAGS_LINEAR | NVN_TEXTURE_FLAGS_LINEAR_RENDER_TARGET`), `img_written_core()` queues it in `g_wb`.
2. At submission end (`vka_exec.c:891`), `vka_tex_writeback()` resolves `vka_addr((uint64_t)(uintptr_t)im->mem, wb_bytes, &b, &o, NULL)` and records `vkCmdCopyImageToBuffer(cb, im->img, VK_IMAGE_LAYOUT_GENERAL, b, 1, &c)`.
3. On Adreno/Turnip (`V.mali_staging == 0`), `b` directly aliases guest RAM `im->mem`.
4. **On Mali (`V.mali_staging == 1`)**, `vka_addr()` returns the **Mali GPU shadow buffer**, **not** guest RAM `im->mem`. Because `vka_tex_writeback()` never registered `[im->mem, im->mem + wb_bytes)` in `g_gw`, `vka_tex_gw_sync_done(vka_done())` (on `mtl_wait` / `mtl_finish` / `vka_tex_prepare`) never called `vka_mali_sync_from_gpu()` to invalidate non-coherent Mali memory and copy the `1x1` / linear RT results from the shadow buffer back to guest RAM.
5. Guest CPU reads of linear RTs (including `1x1` targets `serial 225`, `226` `0x2e`, `serial 232`, `237` `0x29`, plus `256x256` `0xd` `serial 11014` and `512x512` `0x25` `serial 11015`) therefore observed stale/uninitialized guest RAM.

---

## 4. Implementation Details & Modified Files

- **[`dm/gfx/vk_android/vka_tex.c`](../../dm/gfx/vk_android/vka_tex.c)**:
  - In `vka_tex_writeback()`, when `V.mali_staging && VKA_ENV("DM_VK_WB_MALI_SYNC", 1)`:
    - Computes exact `wb_bytes = (uint64_t)row * (h - 1) + (uint64_t)im->w * bpb`.
    - Registers `[im->mem, im->mem + wb_bytes)` under `g_tmu` via `gw_add_locked(GW_OPAQUE, dst, wb_bytes, 0, 0, NULL)`, `vka_tbuf_wrote(dst, wb_bytes)`, and `g_gw_other++`.
    - `vka_tex_gw_commit(fence)` (`vka_exec.c:904`) associates the submission fence; `vka_tex_gw_sync_done()` / `vka_tex_prepare()` handles `mali_inval_range()` + shadow-to-guest `memcpy()` + CPU-to-GPU overwrite protection after GPU completion, without global GPU waits or full-pool syncs.
    - Retains `DM_VK_WB_MALI_SYNC=0` override for regression testing and lightweight `wb_mali_sync:` diagnostics (`DM_VK_WB_LOG=1` for periodic 300-frame logs).
- **ZeroFG Selection Finalization** ([`Prefs.java`](../../android/app/src/main/java/dev/nxnative/android/Prefs.java), [`GameSettings.java`](../../android/app/src/main/java/dev/nxnative/android/GameSettings.java), [`SidePanel.java`](../../android/app/src/main/java/dev/nxnative/android/SidePanel.java), [`GameActivity.java`](../../android/app/src/main/java/dev/nxnative/android/GameActivity.java), [`vka_framegen.c`](../../dm/gfx/vk_android/vka_framegen.c)):
  - Removed LSFG from Quick Settings (`SidePanel`) and per-game Graphics settings (`GameSettings`).
  - Migrated legacy `FG_LSFG` / `Lsfg.on()` preferences to `FG_OFF`; removed automatic LSFG selection (`DM_LSFG` fallback and `nxhost_framegen_set` selecting `1`).
  - FG `OFF -> ON` always activates ZeroFG (`FG_ZEROFG = 2`); `ON -> OFF` returns to native rendering (`FG_OFF = 0`); ZeroFG initialization failure cleanly falls back to native rendering.
  - Retained dormant LSFG backend source (`dm/gfx/vk_android/lsfg/`) for upstream compatibility, and preserved all Super Resolution and combined FG+SR functionality.
- **Preserved H2A Diagnostics** (env-gated, default OFF): `vka_draw.c` (`DM_VK_RT_LOG`), `vka_shader.c` (`DM_VK_SPV_DUMP`), `vka_exec.c` (`DM_VK_R16_LOG`).

---

## 5. A/B Device Validation Results (Xiaomi 15T Pro, FG=OFF, SR=OFF)

- **Test A (`DM_VK_WB_MALI_SYNC=0`)**: Link's feet sink into grassy terrain; boots intact on rocky terrain; landing dust spawns at ground surface and feet sink again afterward.
- **Test B (`DM_VK_WB_MALI_SYNC=1`, live from frame `1852` in `01007EF00011E000-20261205-105325.log`)**:
  - `wb_mali_sync:` logged active syncs (`cna=0`) for `1x1` `serial 225/226` (`fmt 0x2e`, 16 B), `serial 232/237` (`fmt 0x29`, 8 B), `256x256` `serial 11014` (`fmt 0xd`, 128 KiB), and `512x512` `serial 11015` (`fmt 0x25`, 1 MiB).
  - **Result**: Link's feet **stopped sinking** on grassy terrain, rocky terrain, grass-rock transitions, and after jumping/landing.
- **Mid-session toggle back to `=0` (frame `3972`)**: Guest RAM retained the valid synced terrain/height buffers from Test B until restart.
- **Test A Repeat (force-close + relaunch with `DM_VK_WB_MALI_SYNC=0`)**: Link's feet **sank again** as before, completing A–B–A confirmation.
- **Cross-Game Smoke Tests (`DM_VK_WB_MALI_SYNC=0 -> 1`)**:
  - **Stray (`010075101EF84000`)**: `0` `wb_mali_sync:` hits (`tbuf`-dominated UE4 workload); brightness flicker unchanged.
  - **EA SPORTS FC 27 (`0100C49025D3E000`)**: `0` `wb_mali_sync:` hits (`tbuf`/`copy`-dominated Frostbite workload).
  - **Conclusion**: FC27 flickering and Stray overexposure are **not** caused by `vka_tex_writeback()` and remain open for **H2B — Operation Eclipse**.

---

## 6. Synchronization, Performance & Remaining Risks

- **Synchronization Safety**: Protected under `g_tmu` (`gw_add_locked`), fence-associated before `vka_tex_gw_commit(fence)`, host-barriered (`VK_ACCESS_MEMORY_WRITE_BIT -> VK_ACCESS_HOST_READ_BIT | VK_ACCESS_HOST_WRITE_BIT`), non-coherent invalidated (`mali_inval_range`), and protected against CPU->GPU overwrites via `g_gw`.
- **Performance Impact**: BOTW `M6C rb_attrib` `mtl_wait` grew by ~300 MB / 300 frames (~1 MB/frame, dominated by `serial 11015` `512x512` linear RT). No global GPU waits added.
- **Untested / Deferred Cases**:
  - `tiled_wb_record()` (block-linear mip writeback) was intentionally left isolated for separate investigation if needed.
  - `DM_VK_MALI_READBACK_OPT=0` / `DM_VK_MALI_BATCH_READBACK=0` M6 isolation, FC27 flickering, and Stray overexposure are deferred to **H2B — Operation Eclipse**.
  - ZeroFG runtime toggle & preference persistence on the unified APK should be spot-checked on device if not yet exercised after this build.

---

## 7. Unified APK Build & Verification

- **Bundled Game Profiles**: `153/153` profiles from `peanuts/release-titles.txt` (`218` total `dm/games/*/game.tsv` entries in repo, exceeding the `138` minimum requirement).
- **APK Path**: `android/app/build/outputs/apk/debug/nxnative-debug.apk` (archived at `.mali-dev/artifacts/MaliPeanutGPT-0.12-h2a-validated-debug.apk`)
- **Package ID**: `dev.nxnative.peanutmali.m9b4.test` (`-PnxGenericHost=true`, `-PnxPackEngine=fake`, `-PnxVersion=0.12-h2a-validated`)
- **Size**: `22,341,539` bytes
- **SHA-256**: `1EBE6BD03DC7D5070BA0DB3B8E63ECE7702959DC16548764285D57E77BAC82DF`
- **Verification**:
  - `python dm/tools/verify_apk.py android/app/build/outputs/apk/debug/nxnative-debug.apk --pack-engine fake`: **PASS** (`Generic host: True | Profiles: 153/153 | Seeds: 153`)
  - `python -m unittest dm/tools/tests/test_android_games.py dm/tools/tests/test_vk_android_abi.py`: **OK** (`Ran 18 tests`, `9` skipped for missing local C compiler / `SPIRV-Tools`)
  - `adb install -r`: **Success** on Xiaomi 15T Pro (preserving user profiles, saves, and preferences).
