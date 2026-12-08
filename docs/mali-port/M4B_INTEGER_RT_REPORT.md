# Milestone 4B — Mali Integer Render Target Correctness Report

**Date**: 2026-11-26  
**Branch**: `mali-port-dev` (on top of checkpoint `264e483`)  
**Target Device**: Xiaomi 15T Pro (Dimensity 9400+, ARM Mali-G925-Immortalis MC12, stock Vulkan driver `v1.r49p1-03bet0`)  
**Focus Title**: EA SPORTS FC 27 (`0100C49025D3E000`)

---

## 1. Reference Provenance & Audit (Task 1)

### 1.1 Verified Reference Mechanisms
- **Primary Reference**: `D:\malipeanut-references\BOTWRecompAndroid` (commit `208746b`, `NOTICE.md:28-29` citing `SavageWindRecomp` branch `mali-fixes` commit `9950b9e`, MIT):
  - `rt_kind_key()` (`runtime/nvn/vulkan/exec.c:3842-3858`): distinguishes 16-bit UINT (`5`), 8-bit UINT (`6`), 16-bit SINT (`7`), and 8-bit SINT (`8`) on Mali (`vk_driver_is_mali()`).
  - `rt_format()` (`runtime/nvn/vulkan/exec.c:3863-3865`): selects the color view format when `cview[i]` overrides format.
  - Narrow integer fragment output masking/sign-extension (`runtime/nvn/maxwell/translate.c:3122-3128`): `& 0xFFFFu`, `& 0xFFu`, `int(r << 16) >> 16`, `int(r << 24) >> 24` because NVIDIA Maxwell keeps low bits while ARM Mali saturates out-of-range 32-bit integer outputs.

### 1.2 Peanuts Audit (`<REPO_ROOT>`)
- **NVN RT format conversion & Vulkan format selection**: `vka_fmt_of()` / `fmt_ent_of()` ([vka_tex.c:44-159](../../dm/gfx/vk_android/vka_tex.c#L44-L159)).
- **Color view format selection**: [vka_draw.c:626, 644](../../dm/gfx/vk_android/vka_draw.c#L626-L644) already uses `rt->cview[i].format` when `rt->has_cview[i] && rt->cview[i].set_format` (and `bcrt_attach` for compressed targets).
- **Fragment shader variants & output retyping**:
  - `MOD_UINT` / `MOD_UINT_MIXED` ([vk_android_spv.py:594-632](../../dm/gfx/tools/vk_android_spv.py#L594-L632)) and `VKA_FS_RETYPE` ([vka_spvpatch.c:396-503](../../dm/gfx/vk_android/vka_spvpatch.c#L396-L503), [vka_draw.c:2880-2916](../../dm/gfx/vk_android/vka_draw.c#L2880-L2916)) retyped 32-bit float outputs to 32-bit `uint` / `int` via `OpBitcast`, and pipeline keys (`vka_gkey`) already included `k->cfmt[0..7]` and `k->fs_variant`.
  - **Gap found**: Neither `vk_android_spv.py`, `vka_spvpatch.c`, `vka_shader.c`, nor `vka_pso.c` masked or sign-extended 32-bit integer outputs when targeting narrow **8-bit or 16-bit `UINT`/`SINT` attachments** (`R8*_UINT`, `R8*_SINT`, `R16*_UINT`, `R16*_SINT`).

---

## 2. Deterministic Hardware Reproduction on Mali-G925 (Task 2)

Added `integer_rt_test()` in [vka_selftest.c](../../dm/gfx/vk_android/vka_selftest.c) (using SPIR-V shaders in [vka_selftest_rt_spv.h](../../dm/gfx/vk_android/vka_selftest_rt_spv.h) from `dm/gfx/vk_android/selftest/rt_*.vert/.frag`) and executed via `SelftestActivity` on Xiaomi 15T Pro (`r49p1`).

**Pre-fix APK**: `peanut-mali-gpt-0100C49025D3E000-m4b-repro-selftest2-264e483-dirty-debug.apk` (SHA-256 `EFA3B64752364C75066A0746A47865806AAFBE92AF57E3D183C8331D45933DFC`)  
**Pre-fix Log**: `selftest-20261126-154113.log`

| Test Case | Input / Bit Width | Expected (Maxwell) | Mali-G925 Pre-Fix | Status |
|---|---|---|---|---|
| `R8_UINT inside` | `0x42` (8-bit) | `0x42` | `0x42` | **PASS** |
| `R8_UINT outside` | `0x12345642` (32-bit -> 8-bit) | `0x42` | **`0xff`** (saturated) | **FAIL** |
| `R8_SINT inside` | `-42` (8-bit) | `0xd6` | `0xd6` | **PASS** |
| `R8_SINT +300` | `300` (> 127) | `0x2c` | **`0x7f`** (saturated) | **FAIL** |
| `R8_SINT -200` | `-200` (< -128) | `0x38` | **`0x80`** (saturated) | **FAIL** |
| `R16_UINT inside` | `0x1234` (16-bit) | `0x1234` | `0x1234` | **PASS** |
| `R16_UINT outside` | `0x12345678` (32-bit -> 16-bit) | `0x5678` | **`0xffff`** (saturated) | **FAIL** |
| `R16_SINT inside` | `-1234` (16-bit) | `0xfb2e` | `0xfb2e` | **PASS** |
| `R16_SINT +40000` | `40000` (> 32767) | `0x9c40` | **`0x7fff`** (saturated) | **FAIL** |
| `R16_SINT -40000` | `-40000` (< -32768) | `0x63c0` | **`0x8000`** (saturated) | **FAIL** |
| `R32_UINT ctrl` | `0x12345678` | `0x12345678` | `0x12345678` | **PASS** |
| `R32_SINT ctrl` | `-123456` (`0xfffe1dc0`) | `0xfffe1dc0` | `0xfffe1dc0` | **PASS** |
| `RGBA8_UNORM ctrl` | `(0.5, 0.25, 1.0, 0.0)` | `0x00ff4080` | `0x00ff4080` | **PASS** |
| `RGBA8_SNORM ctrl` | `(-0.5, 0.5, 1.0, -1.0)` | `0x817f40c0` | `0x817f40c0` | **PASS** |
| `RGBA16F ctrl` | `(1.5, -2.0, 0.0, 1.0)` | `0x3c000000c0003e00` | `0x3c000000c0003e00` | **PASS** |
| `FS_RETYPE flt->R32_UINT` | `uintBitsToFloat(0x12345678)` | `0x12345678` | `0x12345678` | **PASS** |
| `FS_RETYPE flt->R8_UINT` | `uintBitsToFloat(0x12345642)` | `0x42` | **`0xff`** (saturated) | **FAIL** |
| `FS_RETYPE flt->R16_SINT` | `uintBitsToFloat(40000)` | `0x9c40` | **`0x7fff`** (saturated) | **FAIL** |
| `FS_COMPAT uint->R32_SINT` | `uint` output -> `SINT` RT (`mask=0`) | `0x00000000` | `0x12345678` | **FAIL** (mask=0 note) |

**Conclusion**: Mali-G925 `r49p1` **100% reproduces narrow 8/16-bit integer RT saturation** on both native integer fragment outputs and `VKA_FS_RETYPE` float-to-int retyped outputs (`8/8` narrow out-of-range cases failed with exact saturation values).

---

## 3. Implementation (Task 3)

Implemented minimal, reversible, per-attachment SPIR-V narrow-integer wrapping gated on Mali (`DM_VK_RT_NARROW=1` default when `V.driver_id == VK_DRIVER_ID_ARM_PROPRIETARY || V.mali_staging`, `0` on Adreno/Turnip):

- `vka_spv_fout_narrow()` ([vka_spvpatch.h](../../dm/gfx/vk_android/vka_spvpatch.h), [vka_spvpatch.c](../../dm/gfx/vk_android/vka_spvpatch.c)):
  - Uses a packed per-RT 3-bit mode (`0 = none`, `1 = u8 (& 0xFF)`, `2 = u16 (& 0xFFFF)`, `3 = s8 ((x << 24) >> 24)`, `4 = s16 ((x << 16) >> 16)`).
  - Applies only to `Output` variables/components matching narrow 8/16-bit `UINT`/`SINT` attachments; leaves 32-bit integer, `UNORM`, `SNORM`, and floating-point targets untouched.
- `vka_rt_narrow_on()`, `vka_rt_narrow_mask()`, `vka_shader_narrow_module()`, updated `vka_shader_fout_module()` & `vka_shader_tex_module()` ([vka.h](../../dm/gfx/vk_android/vka.h), [vka_shader.c](../../dm/gfx/vk_android/vka_shader.c)):
  - Caches modules by `(variant, umask, smask, narrow_mask)` in `s->narrow_mods` (and `vka_texmod_key.narrow`).
- `pstate_fill()` ([vka_pso.c:440-462](../../dm/gfx/vk_android/vka_pso.c#L440-L462)):
  - Passes per-attachment `narrow` computed from `k->cfmt[0..k->ncolor-1]`; `vka_gkey` already keys pipelines on `k->cfmt[]` and `k->fs_variant`.

---

## 4. Validation Results (Task 4)

**Post-fix APK**: `peanut-mali-gpt-0100C49025D3E000-m4b-narrow-rt-264e483-dirty-debug.apk` (SHA-256 `CA6281AA5FBD47FB84CE6D564F614027AA92F3D80CAD52FA9A0811EC19870907`)

### 4.1 Deterministic Vulkan Selftest (`selftest-20261126-154625.log`)
- `DM_VK_RT_NARROW=1` active.
- **All 18/18** narrow 8/16-bit `UINT`/`SINT`, 32-bit control, `UNORM`/`SNORM`/`RGBA16F` control, and `FS_RETYPE` cases: **PASS** (`8/8` previously failing saturation cases fixed: `0x42`, `0x2c`, `0x38`, `0x5678`, `0x9c40`, `0x63c0`).
- (`FS_COMPAT uint->R32_SINT` remains `0x12345678` because `colorWriteMask=0` on numeric class mismatch still wrote on Mali; `!placed` remains `1` as expected on Mali).

### 4.2 EA SPORTS FC 27 Scenes (`0100C49025D3E000-20261126-154801.log`)

| Scene | Result | Observation |
|---|---|---|
| Main menu text / room | **PARTIAL** | England crest + player + lighting render well, unchanged from baseline. |
| Striped team logos / UI | **FAIL** | Striped/grid UI boxes in Team Selection remain unchanged. |
| Player skin & body parts | **FAIL** | Speckled skin/arms and missing thighs/knees in Team Selection remain unchanged. |
| Actual match rendering (Kick Off) | **FAIL** | Pitch & players remain black; FPS fluctuates (`longframe` 33–75 ms) with screen flicker. |

### 4.3 Final Milestone 4B Conclusion
- **Hardware Fix**: Verified **PASS** (`selftest`: `8/8` narrow integer RT saturation failures resolved on Mali-G925 `r49p1`, gated cleanly via `DM_VK_RT_NARROW=1` on Mali, `0` on Adreno).
- **FC 27 Hypothesis Result**: **NEGATIVE** — Narrow 8/16-bit integer RT saturation is **NOT** the root cause of FC 27's missing menu text, striped UI boxes, corrupted player skin, or black Kick Off pitch.
- **Recommended Next Step (Milestone 4C)**: Investigate **virtual pool aliasing** (`[RED] virtual pool 0x4025fd4a00: aliasing physical pool pages is not yet on Android`) and **Mali staging / GPU-written texture / BCn & texel buffer readback/upload paths** (`DM_VK_MALI_STAGING=1`), which directly explain missing/corrupted textures and geometry/skinning data in FC 27.
