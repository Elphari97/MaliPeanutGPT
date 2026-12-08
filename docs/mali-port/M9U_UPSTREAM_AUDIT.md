# M9U Upstream Source Audit — Peanuts Native `v0.1.9-1` → `v0.1.10-1`

- **Audit Date**: `2026-12-02`
- **Integration Branch**: `m9u-upstream-0110` (created from `m9b-3` / `6856276c`)
- **Previously Integrated Upstream**: `v0.1.9-1` (`21d82420`)
- **Target Upstream**: `v0.1.10-1` (`ee7947e0`)
- **Upstream Manifest (`peanuts/release-titles.txt`)**: **153** supported titles (`0` missing in `v0.1.10-1:dm/games/`)

---

## 1. Diff Scope & File Classification

- **Total files changed (`v0.1.9-1` → `v0.1.10-1`)**: `1,699` files (`+1,076,820 / -91,242` lines)
- **Files modified in MaliPeanutGPT vs `v0.1.9-1`**: `382` files
- **Overlapping files (changed by both upstream and MaliPeanutGPT)**: **`31` files** (`1,668` upstream-only files)

### Category 1 — Independent & Safe (`1,668` upstream-only files)
- **Game Profiles & Seeds (`dm/games/`, `peanuts/release-titles.txt`)**: Expanded from `87` to **`153`** titles (including Hades II, Tiebreak, and 64 additional profiles/seeds).
- **Direct NSP/XCI & Companion/Mod Ecosystem**:
  - `NspDirect` stage 2 (`95eebf0d`): launch uncompressed NSP/XCI without `.nup` copy.
  - Mod kits, cheat hardening (`mistel`), companion runtime bounds checks, local play together, UI/theme/amiibo fixes.
- **Host / Kernel / HLE**:
  - `hle_thread.c` / `hle_svc.c`: `PN_LOCK_SPIN` (`d7ce8675`, **off by default**), native-wait thread pausing (`02f58c83`), `QueryMemory` one-span (`d72227a0`).
  - `hle_mk8_cups.c`, `hle_mk8_hud.c`, `plat_android.c`, `av_android.h`, `fps_pace.h`, `t_lockspin.c`, `t_ubdefer.c`.
- **New Vulkan Subsystems (`dm/gfx/vk_android/`)**:
  - `vka_present_sgsr.h` + `sgsr/sgsr_present.frag` (`DM_VK_PRESENT_SGSR`)
  - `vka_guest.c` + `vka_gl.c` (guest Vulkan/GL)
  - `vka_ub_defer.h` (deferred UBO staging)
  - `vka_place.h`, `vka_sparse_plain.h`, `vka_zonly.h`, `vka_mclear_spv.h`, `vka_csalias.h`, `vka_psoguard.h`, `vka_dloop.h`, `vka_bindprog.h`, `vka_raw32.h`, `vka_imgdecl.h`, `vka_smap.h`
- **Shader Chain (`dm/gfx/nvn/dmsh_chain_vk.h`)**: Updated (`DMSH_VK_CHAIN` / `dmsh_xlate` must be rebuilt in Phase 3; no stale `0.1.9` shader binaries may be reused).

### Category 2 — Overlapping Existing Mali Optimizations (Requires Semantic Merge)
- `dm/gfx/vk_android/vka_tex.c` (`+716/-132` upstream vs `+1118/-86` Mali):
  - Upstream adds `vka_imgdecl.h`, `vka_raw32.h`, `vka_sparse_plain.h`, `vka_csalias.h`, `vka_place.h`, GPU-write filtering, and subregion BC alias sync (`0091a1df`, `5df1d897`).
  - Must preserve: `V.mali_staging`, `MALI_HOST_CACHED`, `MALI_GW_ROW_OPT` / `OPT2`, `MALI_PREP_OPT`, `mali_bc_dec`, M9B-1/2/3 GPU BCn (`upload_()`, `upload_sparse_parts()`, `vka_bc_gpu_want`, `DM_VK_BC_PROF=1`), and `M8B-0B3` `vka_tex_rs_storage_keep()`.
- `dm/gfx/vk_android/vka_draw.c` (`+556/-186` upstream vs `+244/-38` Mali):
  - Upstream adds `vka_ub_defer.h`, `vka_dloop.h`, `vka_bindprog.h`, `DM_VK_BLEND_COPY`, `DM_VK_LRZ_TOUCH` stage-scoped barriers (`f1470a4f`), and `#982`/`#1094` `stage_writes` updates.
  - Must preserve: `MALI_SW_CACHE`, `MALI_PUSH_DELTA`, `MALI_BAR_OPT`, `MALI_TBDR_OPT`, `MALI_RS_RECOVER`, `MALI_RS_COMPUTE`, `bcrt_attach` / `bcrt_flush` Mali guard.
- `dm/gfx/vk_android/vka_exec.c` (`+136/-11` upstream vs `+626/-28` Mali):
  - Upstream adds Transform Feedback barrier scoping (`cabb15cd`, `7438cb1e`), `vka_ub_defer.h` flush, `vka_dloop.h`.
  - Must preserve: `MALI_BAR_OPT`, `MALI_TBDR_OPT`, `M5B` readback fence, `copy_bt` Mali GPU BCn (`M9B-3`), `vka_mali_sync_from_gpu`.
- `dm/gfx/vk_android/vka_mem.c` (`+211/-16` upstream vs `+1032/-7` Mali):
  - Upstream lowers `DM_MEM_FILEBACK_RAM_GB` default `11 -> 9`, updates `vka_place.h` / `unplace` (`47afb7c2`).
  - Must preserve: `V.mali_staging`, `g_mali_ivs` RO interval cache, `MALI_HOST_CACHED` flush/inval.
- `dm/gfx/vk_android/vka.h`, `vka_ctl.c`, `vka_dev.c`, `vka_present.c`, `vka_pso.c`, `vka_shader.c`, `vka_spvpatch.c/.h`, `vka_tbuf.c`, `dm/gfx/nvn/hle_nvn.c`, `nvn_mtl.h`.

### Category 3 — Potentially Conflicting / Build & UI Safeguards
- `android/app/build.gradle`: Upstream `+221/-22`; must preserve `nxDevSingleGame` / dynamic `peanuts/release-titles.txt` (`153` titles) check and Mali package/build flags.
- `android/host/CMakeLists.txt`: Upstream adds `vka_gl.c`, `vka_guest.c`; must keep `vka_bc_dec.cpp`, `bc_decoder.cpp`, `vka_bc_gpu.c`.
- `android/app/src/main/java/dev/nxnative/android/GameActivity.java`, `GameSettings.java`, `Prefs.java`, `Native.java`, `android/app/src/main/cpp/nxlaunch.c`:
  - Must preserve `Experimental Mali Support` dialog, `BCn Decoder` (`CPU=0`/`GPU=1`/`Auto=2`), `Mali Backend` (`M6G`/`FlowState`/`Basic`), `PowerMonitor`, `CpuAffinity`, and resolution scale settings alongside upstream's new `NspDirect`, SGSR, and UI fixes.

### Category 4 — Requiring Mali-Specific Verification / Adaptation
- **`vka_place.h` / `47afb7c2` (unplace sparse copy-back)**: Verify placed-memory calls are capability-gated when `V.mali_staging == 1` (no `VK_EXT_map_memory_placed` assumption).
- **`vka_bc_gpu.c` M9B-3 Global `VkMemoryBarrier`**: Must remain `VK_PIPELINE_STAGE_COMPUTE_SHADER_BIT -> TRANSFER_BIT | HOST_BIT` (never replace with sub-range `VkBufferMemoryBarrier` on `vka_scratch`).
- **`PN_LOCK_SPIN`**: Upstream keeps it **off by default** (`0`); do not enable by default on Mali without A/B power/thermals evidence.
- **`verify_apk.py`**: Update dynamic manifest validation from hardcoded `87` to reading `peanuts/release-titles.txt` (`153` titles).
