# M10C — Implementation Plan: Adaptive Backend Refinement & Texture Control

**Date**: `2026-12-04`  
**Baseline**: `m10b-validated` (`610b2f40`, branch `m10-operation-legacy`, Peanut Native `v0.1.11-1`, APK `MaliPeanutGPT-0.8-m10b-adaptive-debug.apk` SHA-256 `1D683FC2...`)  
**Target Device**: Xiaomi 15T Pro (`2506BPN68G`, Dimensity 9400+, ARM Mali-G925 Immortalis MC12, `v1.r49p1-03bet0`)

---

## 1. M10C-0 Source Audit Findings

### 1.1 ASTC Environment Variables & Activation (`vka_tex.c`, `vka_astc_gpu.c`, `vka_dev.c`)
- **`DM_VK_MALI_TEX_OUTPUT`** (`0` = Uncompressed/Default, `1` = ASTC 4x4 LDR): **The single runtime activation switch** for ASTC texture output (`vka_tex.c:636, 6340`). There is **no** separate encoder activation switch.
- **`DM_VK_ASTC_TEST`** (`0`/`1`): Boot-time selftest only (`vka_dev.c:678`), NOT a runtime texture output switch.
- **Encoder Pipeline (`vka_astc_gpu.c:45-50, 67-144`)**:
  - `vka_astc_gpu_supported()` requires `V.push_desc && vk.vkCmdPushDescriptorSetKHR && V.astc_ldr && (V.astc_caps & VKA_ASTC_4X4)`.
  - `astc_4x4.comp` takes decoded `RGBA8` input (from **either** CPU `vka_bc_decode` OR GPU `vka_bc_gpu_dispatch`) and encodes to `ASTC_4x4_UNORM/SRGB_BLOCK`. Therefore **CPU, GPU, and Auto BCn decoders all work independently with ASTC 4x4** (no need to silently force GPU BCn decode).
  - **Eligibility (`vka_tex.c:6371-6403`)**: Excludes `BC6H` (`0x4F/0x50`), `BC4/5 SNORM` (`0x49..0x4C`), `SPARSE` / sparse-pool textures, `DISPLAY`/`IMAGE`/`LINEAR` RTs, and memory-aliased textures (`M9C_FB_*` fallback reasons).
  - **6x6 / 8x8**: Encoders do **not** exist; only `tex_out == 1` (ASTC 4x4) is implemented (`vka_tex.c:639`).

### 1.2 Environment Precedence Chain (`GameActivity.java`)
1. `settingsEnv(id, pack, env)`:
   - Global & per-game settings (`Prefs.maliBackendEnv`, `DM_VK_MALI_BC_DECODE`, `DM_VK_MALI_BC_ALIAS`, `DM_VK_MALI_TEX_OUTPUT` to be added).
   - **Gap**: `GameActivity.java` currently does not emit `DM_VK_MALI_TEX_OUTPUT`, nor does it pass requested UI values (`DM_VK_REQ_*` or diagnostic tags) so native `vka_dev.c` / `vka_tex.c` can report **Requested vs Effective** settings and manual override conflicts (`env.txt` / Extra environment / `env-<id>.txt` appended later in `readinessHold` / `start()`).

### 1.3 Conventional Framebuffer Fallback (`vka_draw.c`, `vka_tex.c`)
- `fb_obtain_conv()` (`vka_draw.c:434`) caches `VkFramebuffer` keyed by `(rp, views[0..na-1], na, w, h, layers)` when `!V.imageless || DM_VK_CONV_FB=1`.
- `vka_fb_forget_view(VkImageView v)` (`vka_draw.c:471`) is called in `vka_tex.c:315, 318` before `vkDestroyImageView`, destroying referencing framebuffers with tombstones (`used = 2`).
- **Audit Target (M10C-3)**: Verify tombstone reuse / open-addressed probing under `fb_obtain_conv`, `vkDestroyImageView` coverage (including lines `5057`, `5113` in `vka_tex.c` and `vka_draw.c` view drops if any), and validate `DM_VK_CONV_FB=1` on Xiaomi 15T Pro.

### 1.4 Resolution Scaling & Presentation Upscalers (`vka_resscale.inc`, `vka_present.c`)
- `DM_RES_SCALE` scales internal render targets (`vka_tex.c` / `vka_draw.c`).
- `DM_VK_NDSR` (`vka_ndsr_sgsr.h`, `ndsr_easu.comp`, `ndsr_rcas.comp`) replaces a game's neural upscaler dispatch; `DM_VK_PRESENT_SGSR` (`vka_present_sgsr.h`) and `DM_VK_FSR` (`vka_fsr3.c`) operate on presentation/upscaling. Full reconstruction audit deferred to **Operation Fidelity SR** (planning only in `ROADMAP.md` / `DECISIONS.md`).

---

## 2. Staged Implementation Plan

| Stage | Scope | Target Files | Checkpoint |
|---|---|---|---|
| **M10C-0** | Source audit & `M10C_IMPLEMENTATION_PLAN.md` (this doc) | `docs/mali-port/M10C_IMPLEMENTATION_PLAN.md` | `m10c-0` commit |
| **M10C-1** | **ASTC Texture Output UI**: Add `Prefs.texOutput(c, id)` (0=Uncompressed default, 1=ASTC 4x4 Experimental), UI row in `GameSettings.java` directly below `BCn Alias` with required description & restart note; emit `DM_VK_MALI_TEX_OUTPUT` in `GameActivity.java`. | `Prefs.java`, `GameSettings.java`, `GameActivity.java` | `m10c-1` commit |
| **M10C-2** | **Precedence & Effective Config Diagnostics**: Pass requested UI hints (`DM_VK_MALI_UI_REQ` or `nxlaunch` `[mali-config]` log) and extend `[mali-diag]` in `vka_dev.c` / `vka_tex.c` to report Requested vs Effective Mali Policy, BCn Decoder, BCn Alias, Texture Output, ASTC capability/activation, override source, and fallback reason. | `GameActivity.java`, `vka_dev.c`, `vka_tex.c`, `vka.h` | `m10c-2` commit |
| **M10C-3** | **Conventional Framebuffer Audit & Validation**: Audit `fb_obtain_conv` (fix tombstone insertion/probe if needed & check all `vkDestroyImageView` sites), validate `DM_VK_CONV_FB=1` on Xiaomi 15T Pro (FC27 + BOTW/Stray), restore default, write `M10C_FRAMEBUFFER_VALIDATION_REPORT.md`. | `vka_draw.c`, `vka_tex.c`, `M10C_FRAMEBUFFER_VALIDATION_REPORT.md` | `m10c-3` commit |
| **M10C-4** | **Adaptive Policy & PanVK Refinement**: Refine `vka_dev.c` / `vka_tex.c` capability-driven separation (ARM proprietary vs PanVK), update `ROADMAP.md` / `DECISIONS.md` with Operation Fidelity SR/FG & Operation 4W planning. | `vka_dev.c`, `ROADMAP.md`, `DECISIONS.md` | `m10c-4` commit |
| **M10C-5/6** | **Build APK, Regression Gates A–F & ASTC A/B Benchmark**: Build `MaliPeanutGPT-0.8-m10c-texture-control-debug.apk`, run `verify_apk.py`, execute Gates A–F on Xiaomi 15T Pro, produce `M10C_ASTC_BENCHMARK_REPORT.md` & `M10C_IMPLEMENTATION_REPORT.md`, tag `m10c-validated` only after all gates pass. | `docs/mali-port/M10C_*.md`, `STATE.md` | `m10c-validated` |
