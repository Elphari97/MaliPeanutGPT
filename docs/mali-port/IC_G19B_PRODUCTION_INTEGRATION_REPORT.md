# IC-G19B — Production Renderer Integration Report

- **Date**: `2026-12-07`
- **Branch**: `operation-hyrule-ii`
- **G19A Base Checkpoint**: `4a470462` (tag `ic-g19a-spv-lowering`)
- **G19B Checkpoint**: `8ee1d468` (tag `ic-g19b-renderer-integrated`)
- **Status**: **`PASS` (`VERIFIED` build & host tests; device validation proceeds in G19C–G19E)**

---

## 1. Integrated Files & Mechanisms

| File | Production Integration |
|---|---|
| [vka.h](../../dm/gfx/vk_android/vka.h) | Added `V.clip_dist` (physical+logical native capability) and `V.clip_emu` (immutable per-device policy). Added per-shader cached inspection (`clip_insp`, `clip_status`, `clip_info`) and derived module list (`clip`) on `vka_shader`. Declared variant-complete `vka_clipmod_key`, `vka_shader_clip_inspect()`, `vka_shader_clip_module()`, `vka_shader_clip_synth_fs()`, `vka_shader_clip_pso_record()`, `vka_shader_clip_refusal()`, and `vka_shader_clip_stats()`. |
| [vka_dev.c](../../dm/gfx/vk_android/vka_dev.c) | Verified BOTH physical-device advertised `shaderClipDistance` + `maxClipDistances > 0` AND actual logical-device `f2.features.shaderClipDistance` enablement to compute `V.clip_dist`. Read `DM_VK_MALI_CLIP_EMU` **once** at device creation with **default `0`** (opt-in during IC-G19). Computed immutable `V.clip_emu = (!V.clip_dist && want) ? 1 : 0` so native-capable devices unconditionally retain their native path. Logged `[clip-emu] native_clip=... env=... effective=...`. |
| [vka_ctl.c](../../dm/gfx/vk_android/vka_ctl.c) | Registered `DM_VK_MALI_CLIP_EMU` in `g_restart[]` (strictly restart-only; no mid-session policy mutation). Added `[clip-emu]` summary line in `stats_line()` when active or non-zero. |
| [vka_shader.c](../../dm/gfx/vk_android/vka_shader.c) | Implemented lock-free fast-path cached `vka_shader_clip_inspect()` (zero heap allocation for `CLIP_NONE` VS after first check), thread-safe variant-complete `vka_shader_clip_module()` composing over `lib_words` + `terrain_normal_centroid` + `prep_words` + `vin_retype` + `fout_retype` + `fout_narrow` + `img_retype` before lowering, thread-safe global `vka_shader_clip_synth_fs()` cache, `csm_pfb` late-Z twin selection (`vka_shader_pfb_pick(mod, 1, 0)`), `vka_shader_drop_modules()` guard (`|| s->clip`), failure caching, and rate-limited diagnostics. |
| [vka_pso.c](../../dm/gfx/vk_android/vka_pso.c) | Integrated at `pstate_fill()` (common choke point for sync draws, async PSO workers, prewarm, background optimizer, GPL, Classic RP, and Dynamic Rendering) with all mandatory fail-closed admission guards and `full_pipeline()` compile timing telemetry. |
| [vka_draw.c](../../dm/gfx/vk_android/vka_draw.c), [vka_memu.c](../../dm/gfx/vk_android/vka_memu.c), [vka_tf.c](../../dm/gfx/vk_android/vka_tf.c) | Cleared `clip`, `clip_insp`, `clip_info` on all derived `vka_shader` copies (`inst_variant_make`, `vka_shader_remap`, `vka_memu.c:derive`, `vka_tf.c:make_variant`) to prevent pointer aliasing or stale inspection state. |
| [env_switches.tsv](../../docs/env_switches.tsv) | Documented `DM_VK_MALI_CLIP_EMU` (restart-only, default `0`). |

---

## 2. Cache Identity, Composition, and `vka_gkey` Preservation

- **Zero `vka_gkey` / `vka_pwlist` Layout Changes**: Verified via `dm/host/tests/t_android_pwlist.c` (`PASS`, all 26 shipped `vk_prewarm.bin` seed files including FC27 `0100C49025D3E000` 531 keys decoded identically).
- **Variant-Complete Cache Key (`vka_clipmod_key`)**: Keys derived VS/FS modules on `(variant, vin_u, vin_s, fout_u, fout_s, narrow, tex_u, tex_s, loc, plane_mask, is_fs)` with zero-initialized padding before `memcmp`. Composes clip lowering strictly on top of the exact prepared variant SPIR-V.
- **Cross-Policy Safety**: `V.clip_emu` is immutable per device lifetime (preventing in-memory `g_gfx` mixing), and `VkPipelineCache` keys internally on the actual `VkShaderModule` SPIR-V bytecode (preventing disk cache mixing between `=0` and `=1` runs).
- **Early-Z Differentiation**:
  1. Guest/translator-declared `EarlyFragmentTests` is detected during pre-`csm_pfb` SPIR-V inspection and **rejected fail-closed** (`fs_early_fragment_tests`).
  2. Backend `csm_pfb` pool-feedback modules are routed through `vka_shader_pfb_pick(mod, 1, 0)` to guarantee the late-Z twin is always used on clip-lowered pipelines.

---

## 3. Fail-Closed Admission Guards & Failure Safety

When `V.clip_emu == 1`, `pstate_fill()` returns `0` (clean pipeline refusal) on:
- Any VS inspection `ERROR` or `UNSUPPORTED` (`CullDistance` cap/use/var, dynamic index, read/escape, plane > 0, OOB plane, non-trailing member, unsupported interface).
- Any intermediate stage (`sh[2]` GS, `sh[3]` TCS, `sh[4]` TES) or mesh stage with ClipDistance.
- `k->samples > 1` (MSAA).
- Unsupported derived shader variants (`inst_bind`, `memu`, `vka_shader_remap` non-XFB).
- FS with `ClipDistance`/`CullDistance`, inspection error, `EarlyFragmentTests`, interlock, `OpControlBarrier`, or unsupported interface.
- Exhausted hardware varying locations (`vka_spv_clip_alloc_loc() < 0`).
- Lowered VS, synthesized FS, or patched FS module creation failure.

Returning `0` from `pstate_fill()` causes `gfx_build()` to publish `g->p = VK_NULL_HANDLE; g->busy = 0;` and broadcast `g_busy_cv`, preventing null-module `vkCreateGraphicsPipelines` calls, worker deadlocks, unresolved pending futures, or infinite retry loops.

---

## 4. Build & Host Verification Results (`VERIFIED`)

| Check | Result | Details |
|---|---|---|
| NDK `aarch64-linux-android33-clang -O2 -Wall` (8 modified `.c` files) | **`PASS`** | `0` errors, `0` warnings across `vka_spvpatch.c`, `vka_dev.c`, `vka_ctl.c`, `vka_shader.c`, `vka_pso.c`, `vka_draw.c`, `vka_memu.c`, `vka_tf.c` |
| `dm/gfx/tests/t_vk_clip_emu.c` (ASan/UBSan + `spirv-val`) | **`PASS`** | `0` failures, `19/19` `spirv-val --target-env vulkan1.3` PASS |
| `dm/host/tests/t_android_spvpatch.c` | **`PASS`** | `ok` |
| `dm/host/tests/t_android_pwlist.c` | **`PASS`** | `ok` (26/26 shipped prewarm seeds verified) |
| `dm/tools/tests/test_android_games.py` + `test_vk_android_abi.py` | **`PASS`** | `18` ran, `OK` (`9` platform-skipped) |
| Gradle unified debug build (`0.21.0-icg19-clipemu`, `-PnxGenericHost=true`) | **`PASS`** | `BUILD SUCCESSFUL in 1m 26s`, `libnxhost.so` linked cleanly, `verify_apk.py` `153/153` PASS |

*Note on Gate E5 (Capability Isolation)*: Code audit verifies `V.clip_emu = (!V.clip_dist && want) ? 1 : 0` unconditionally bypasses emulation when `V.clip_dist == 1` (e.g., Adreno/Turnip). Real-device Adreno/Turnip hardware testing was not executed and will be reported explicitly as hardware-unavailable in Gate E5.
