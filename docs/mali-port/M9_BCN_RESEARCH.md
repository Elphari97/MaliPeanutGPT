# M9A — BCn Texture Pipeline Research & Audit

**Date**: `2026-12-02`  
**Branch**: `m9-operation-texture` (from `m8b-final` / `e4ae538e`)  
**Target**: Xiaomi 15T Pro (Dimensity 9400+, ARM Mali-G925, stock Vulkan 1.3.278 driver `v1.r49p1`)

---

## 1. Existing BCn Pipeline Audit (`dm/gfx/vk_android/`)

### 1.1 Format Detection & Substitution
- **`fmt_ent_of(int nf)`** ([vka_tex.c](../../dm/gfx/vk_android/vka_tex.c#L78-L81)): Maps NVN formats `0x41..0x50` to `VK_FORMAT_BC1_RGB_UNORM_BLOCK` through `VK_FORMAT_BC7_SRGB_BLOCK` and `VK_FORMAT_BC6H_SFLOAT_BLOCK` (`0x4F`) / `VK_FORMAT_BC6H_UFLOAT_BLOCK` (`0x50`).
- **`vka_fmt_of(int nf, vka_fmt *o)` -> `fmt_of_slow()`** ([vka_tex.c](../../dm/gfx/vk_android/vka_tex.c#L117-L161)):
  - Checks `feats(e.vk) & (VK_FORMAT_FEATURE_TRANSFER_DST_BIT | VK_FORMAT_FEATURE_SAMPLED_IMAGE_BIT)`.
  - If native BCn is supported, uses the native `VkFormat` (`bw=4, bh=4`).
  - If native BCn is unsupported and `V.mali_staging && vka_bc_is_bcn(nf)` ([vka_tex.c](../../dm/gfx/vk_android/vka_tex.c#L135-L149)):
    - `0x4F` / `0x50` (BC6H): mapped to `VK_FORMAT_R16G16B16A16_SFLOAT` (`8 bpp`, `bw=1, bh=1`).
    - `0x41..0x4E` (BC1–BC5, BC7): mapped to `VK_FORMAT_R8G8B8A8_UNORM` (or `R8G8B8A8_SRGB` view when `vka_bc_is_srgb(nf)` is true; `4 bpp`, `bw=1, bh=1`).
    - **Format semantic gap**: `0x4A` (`BC4_SNORM`) and `0x4C` (`BC5_SNORM`) are mapped to `RGBA8_UNORM` rather than `SNORM` (`R8_SNORM` / `R8G8_SNORM` / `R8G8B8A8_SNORM`), while `vka_bc_dec.cpp` passes `is_signed = true` to `bcn::DecodeBc4/Bc5`.

### 1.2 Image Creation & Usage Flags
- **`img_create_()`** ([vka_tex.c](../../dm/gfx/vk_android/vka_tex.c#L578-L679)):
  - Sets `im->mali_bc_dec = 1` when `V.mali_staging && vka_bc_is_bcn(d->format)`.
  - Omits `VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT` ([vka_tex.c](../../dm/gfx/vk_android/vka_tex.c#L603)) and `rt_storage` ([vka_tex.c](../../dm/gfx/vk_android/vka_tex.c#L605)) when `im->mali_bc_dec` is set.
  - Excludes `mali_bc_dec` from `zshare` ([vka_tex.c](../../dm/gfx/vk_android/vka_tex.c#L679)).
- **`storage_mode()` / `first_mode()`** ([vka_tex.c](../../dm/gfx/vk_android/vka_tex.c#L823), [L2317](../../dm/gfx/vk_android/vka_tex.c#L2317)):
  - Treats `V.mali_staging && vka_bc_is_bcn(d->format)` as compressed (`comp = 1`).
  - Forces `ST_TRACK` when `first_mode()` sees `ST_ZERO` with mapped storage data.

### 1.3 CPU BCn Decoder
- **Bridge**: [vka_bc_dec.h](../../dm/gfx/vk_android/vka_bc_dec.h) & [vka_bc_dec.cpp](../../dm/gfx/vk_android/vka_bc_dec.cpp).
- **Backend**: `dm/peanuts/third_party/bc_decoder/bc_decoder.cpp` (`SPDX-License-Identifier: MPL-2.0`, Skyline Team / SwiftShader derivative).
- **Supported formats**: BC1 (`0x41,0x42,0x45,0x46`), BC2 (`0x43,0x47`), BC3 (`0x44,0x48`), BC4 (`0x49,0x4A`), BC5 (`0x4B,0x4C`), BC6H (`0x4F,0x50`), BC7 (`0x4D,0x4E`).
- **Behavior**: Runs nested `(by, bx)` loops synchronously on the calling thread (replay thread). Allocates temporary `std::vector<uint8_t>` on every BC4/BC5 decode call ([vka_bc_dec.cpp](../../dm/gfx/vk_android/vka_bc_dec.cpp#L110-L143)).

### 1.4 Source-Level Call Graph (Decode, Upload, Alias, Render Target)
1. **Dense texture upload**: `img_first_use()` / `upload_tracked()` / `upload_fill()` -> `upload_()` ([vka_tex.c](../../dm/gfx/vk_android/vka_tex.c#L2919-L2965))
   - Skips `upload_mt()`. For each mip level `lv` and array layer `ly` (and `iz` slice for 3D):
     - Allocates `bc_linear = malloc(bc_piece)`.
     - Copies linear rows or calls `nvn_deswizzle(d, lv + im->base, ly, src, bc_linear, bc_pitch)`.
     - Allocates `vka_scratch(dec_piece, 16, &s)`.
     - Calls `vka_bc_decode(d->format, src_slice, dst_slice, w, h)` per Z-slice on CPU.
     - Records `vkCmdCopyBufferToImage(cb, s.buf, im->img, ...)`, frees `bc_linear`.
2. **Sparse/virtual texture upload**: `upload_()` -> `upload_sparse_parts()` ([vka_tex.c](../../dm/gfx/vk_android/vka_tex.c#L1776-L1875))
   - Gathers mapped bands (`maxrun = 1 MiB`), calls `nvn_sparse_copy()` + `nvn_deswizzle_rows()` into `bc_linear = malloc(sz)`, decodes via `vka_bc_decode()` into `vka_scratch(dec_sz)`, and calls `vkCmdCopyBufferToImage`.
3. **Buffer-to-texture / Texture-to-buffer copy**: `copy_bt()` ([vka_exec.c](../../dm/gfx/vk_android/vka_exec.c#L1257-L1346))
   - `OP_COPY_T2B` (`!to_tex`): **not supported** for `im->mali_bc_dec` (skipped with `VRED_ONCE`).
   - `OP_COPY_B2T` (`to_tex`): syncs `g_gw` via `vka_mali_sync_from_gpu()`, `vka_cpu_read()` into `bc_src`, repacks if `row != packed_pitch`, calls `vka_bc_decode()` per slice into `s_dec` scratch, records `vkCmdCopyBufferToImage`, marks `vka_img_written(im)`.
4. **Alias texture sync**: `vka_img_written_at()` -> `bc_sync_queue_locked()` -> `vka_tex_prepare()` -> `mali_bc_alias_sync_locked()` ([vka_tex.c](../../dm/gfx/vk_android/vka_tex.c#L4595-L4634), [L4681](../../dm/gfx/vk_android/vka_tex.c#L4681))
   - When an uncompressed image `src` (e.g., `RGBA16UI` / `RGBA32UI`) shares `mem` with a `mali_bc_dec` alias `dst` (`bc_alias_match()` at [vka_tex.c](../../dm/gfx/vk_android/vka_tex.c#L2290-L2301)):
     - Allocates a host buffer `vcap_hbuf`, records `vkCmdCopyImageToBuffer(src->img -> hb.b)` for all matching mips, runs **`vcap_cb_run(ocb)` (synchronous GPU wait!)**, then runs `vka_bc_decode()` on CPU for every mip and layer and records `vkCmdCopyBufferToImage` into `dst->img`.
5. **BCn render target shadow**: `bcrt_attach()` / `bcrt_flush()` ([vka_draw.c](../../dm/gfx/vk_android/vka_draw.c#L548-L606))
   - `bcrt_attach()` skips initial `vkCmdCopyImage` when `im->mali_bc_dec` ([vka_draw.c](../../dm/gfx/vk_android/vka_draw.c#L568)), draws into uncompressed shadow `sh`.
   - `bcrt_flush()` copies `sh->img` back to guest shadow buffer `vka_addr(im->mem + off)` via `vkCmdCopyImageToBuffer` and calls `vka_img_written(im)`.
6. **Bypassed partial-update fast paths**:
   - `upload_rows_tracked_ovr()` ([vka_tex.c](../../dm/gfx/vk_android/vka_tex.c#L1576)): returns `0` if `im->mali_bc_dec`.
   - `upload_bands_tracked()` ([vka_tex.c](../../dm/gfx/vk_android/vka_tex.c#L1624)): returns `0` if `im->mali_bc_dec`.
   - `vka_tex_prepare()` `DM_VK_MALI_GW_ROW_OPT` ([vka_tex.c](../../dm/gfx/vk_android/vka_tex.c#L4804)): excludes `im->mali_bc_dec`.
   - `vka_tex_write_region()` ([vka_tex.c](../../dm/gfx/vk_android/vka_tex.c#L3553)): falls back to `rw_fallback_whole_locked(im)` (whole-image re-upload).

---

## 2. External Research: `leegao/bcn_layer`

**Repository**: `https://github.com/leegao/bcn_layer` (cloned read-only to `D:\malipeanut-references\bcn_layer`, HEAD `50993a2`).  
**License**: **MIT** (`LICENSE`, Copyright (c) 2025 Pipetto-crypto; Granite shaders MIT Copyright (c) 2020-2024 Hans-Kristian Arntzen; ASTC/ETC2 Slang shaders MIT Copyright (c) 2026 Lee Gao). Compatible with MaliPeanutGPT (`MIT` / `GPL-3.0-or-later` APK). Attribution notices must be preserved if any shader/code is adapted.

### 2.1 Verified Capabilities & Shaders
- **Uncompressed BCn Compute Decoding** (`src/s3tc.comp`, `rgtc.comp`, `bc6.comp`, `bc7.comp`, plus `*_iv.comp` direct `writeonly image2D` variants):
  - **Formats**: BC1 RGB/RGBA (UNORM/SRGB), BC2 (UNORM/SRGB), BC3 (UNORM/SRGB), BC4 (UNORM/SNORM), BC5 (UNORM/SNORM), BC6H (UFLOAT/SFLOAT), BC7 (UNORM/SRGB).
  - **Output formats** (`get_format_for_bcn()` in `src/bcn.cpp:72-94`):
    - `BC1/2/3/7 SRGB` -> `VK_FORMAT_R8G8B8A8_SRGB`
    - `BC1/2/3/4/5/7 UNORM` -> `VK_FORMAT_R8G8B8A8_UNORM`
    - `BC4/5 SNORM` -> `VK_FORMAT_R8G8B8A8_SNORM`
    - `BC6H UFLOAT/SFLOAT` -> `VK_FORMAT_R16G16B16A16_SFLOAT`
  - **Workgroup & Bindings**: `local_size_x = 8, local_size_y = 8, local_size_z = 1` (each thread decodes one 4x4 block -> 32x32 pixels/workgroup). Set 0 binding 0 = output (`STORAGE_BUFFER` or `STORAGE_IMAGE` for `*_iv`), binding 1 = readonly `STORAGE_BUFFER` (BCn blocks), plus 40-byte push constants (`push_constants` in `src/bcn.hpp:8-19`).
  - **Mali-G615 measured throughput** (`benchmarks.md:321-326`): `~785–840 MB/s` overall (`BC1a` ~1,047 MB/s, `BC3` ~657 MB/s, `BC7` ~328 MB/s, `BC6` ~62 MB/s).
- **ASTC Transcoding** (`src/astc_encoder.slang`, `astc_pack.slang`, `lut2.bin`, `astc_2p_lut_s2.bin`):
  - **Supported output**: **ASTC 4x4 only** (`VK_FORMAT_ASTC_4x4_UNORM_BLOCK` / `SRGB_BLOCK`, 16 bytes/block). Does **not** support ASTC 6x6 or 8x8.
  - **Pipeline**: 2-pass compute (`BCn -> intermediate RGBA buffer -> ASTC 4x4 buffer -> vkCmdCopyBufferToImage`).
  - **Shader v3 (`88b6827`)**: Uses `uint8_t` (`storageBuffer8BitAccess` / `shaderInt8`), achieving `~554 MB/s` ASTC encode (`~289 MB/s` combined BCn+ASTC on Mali-G615) at `~38.01 dB` PSNR (`benchmarks.md:298-333`). Incompatible with pre-VK 1.1 Mali devices lacking `uint8_t` (`unsupported_mali_devices.csv`), though supported on Mali-G925 (Vulkan 1.3).
  - **Semantic limitations** (`src/bcn.cpp:675-681`):
    - `BC6H` sets `use_sfloat16` flag (`0b01000`) which **clamps/converts HDR to LDR UNORM8** for ASTC 4x4 (loses HDR > 1.0 range).
    - `BC4_SNORM` / `BC5_SNORM` sets `use_snorm8` flag (`0b10000`) which remaps `[-1, 1]` into `[0, 1]` `ASTC_4x4_UNORM_BLOCK` (changes shader-sampled range unless compensated).
- **ETC2 Transcoding** (`src/etc2_encode.slang`): Maps all BCn formats to `ETC2_R8G8B8A8_UNORM/SRGB_BLOCK`.

### 2.2 Integration Assessment
- **Do NOT integrate as a Vulkan implicit layer**: `bcn_layer` wraps `VkCommandBuffer`/`VkImage` via Vulkan layer dispatch tables, which duplicates tracking already owned by `vka_tex.c` and conflicts with MaliPeanutGPT's shadow memory, `vka_rs_on()`, and `bcrt_*`.
- **Recommended reuse**: Adapt the **MIT-licensed Granite compute shaders** (`s3tc.comp`, `rgtc.comp`, `bc6.comp`, `bc7.comp`) directly inside `dm/gfx/vk_android/` (compiled to C SPIR-V headers via `glslc`, just like `fsr3/` and `vka_ndsr_sgsr.h`) for M9B, and evaluate Lee Gao's Slang `astc_encoder` (alongside `BOTWRecompAndroid/bc1_astc.c`) for M9C.

---

## 3. Secondary & Community Research Comparison

### 3.1 Comparison Matrix vs. Upstream `leegao/bcn_layer`

| Source | Provenance & Availability | License | Actual BCn Mechanism & Key Differences vs. `leegao/bcn_layer` (`main` / `shader-v3`) | Reusable in Peanut Native? |
|---|---|---|---|---|
| **`leegao/bcn_layer`** (`main`, `shader-v3`, `default_astc`, `etc2_encode`) | Source-available (`50993a2`, `shader-v1`/`v2`/`v3` tags) | **MIT** | Granite GLSL compute decode (`s3tc`, `rgtc`, `bc6`, `bc7`, `*_iv`) + Slang ASTC 4x4 (`astc_encoder.slang` v3 `uint8_t`, ~554 MB/s, 38.01 dB PSNR) & ETC2. | **Yes**: adapt MIT GLSL/Slang shaders directly; do not use as Vulkan implicit layer. |
| **`WinlatorMali`** (`bionic-mali-1.2`, `GunaCharanTeja/WinlatorMali`) | **Binary-only** `.tzst` archives (`leegao_bcn.tzst` 3.03 MB, `leegao_bcn_legacy.tzst` 1.11 MB); Java UI source only | Mixed (GPL/Winlator UI; `.so` binary-only) | **Current (`leegao_bcn.tzst`, Fcharan/WinMali-Dev `22-10-26`)**: `libbcn_layer.so` strings confirm native-format transcode (`ETC2_R8G8B8`, `ETC2_R8G8B8A8`, `EAC_R11`, `EAC_R11G11`, `ASTC_LDR`, `ASTC_HDR`) via `BCN_NATIVE`, `BCN_NATIVE_DIRECT`, `BCN_KEEP_RAW`. **Legacy (`leegao_bcn_legacy.tzst`)**: `5c168f4` baseline + `BCN_QUALITY_PRESET` + `BCN_TRANSCODE_TO_ETC1/ETC2/ASTC`. Note: `wrapper-v2.tzst` (`3,816,921` B) is **byte-identical** to Bruno's original wrapper—it has **no** newer BCn algorithm. | **Concept only** (binary-only `.so`). Validates native-size Mali targets (`EAC_R11` for BC4, `EAC_R11G11` for BC5, `ETC2_RGB8` for BC1). |
| **`winlator-contents/wrappers.json`** (`The412Banner/winlator-contents`) | Manifest JSON + **binary-only** `.tzst` archives | Manifest / per-archive | `wmali-bcn-fcharan` (`bcn-fcharan.tzst`, `1,101,635` B) is a binary-only Fcharan fork of `leegao/bcn_layer` with ASTC quality, staging-cache, and queue-throttle controls; `wmali-v2` confirmed byte-identical to `original.tzst`. | **Concept only** (binary-only). Staging cache & queue throttling are handled natively by `vka_scratch` / `vka_enc` in `vk_android`. |
| **`Bannerlator` & Issue #70** (`The412Banner/Bannerlator`) | Java/UI integration (`GPL-3.0`) + bundled `leegao/bcn_layer` / `bionic-vulkan-wrapper` | **GPL-3.0** | Issue #70 verified Mali-G57 (`VK 1.1.177`, driver `32.1.0`) & Mali-G610 (`shader-v3`, `uint8_t` required; pre-VK 1.1 excluded). `XServerDisplayActivity.java` routes `wrapper-bcn_layer` to `ENABLE_BCN_COMPUTE=1`, `BCN_COMPUTE_IMAGE_VIEW=0|1` (direct `STORAGE_IMAGE` vs staging buffer), `BCN_TRANSCODE_TO_ASTC/ETC2`, or `wrapper-gamenative` (`WRAPPER_EMULATE_BCN`, `WRAPPER_USE_BCN_CACHE`). `BcnFastLayer.java` wraps Fcharan's `bcn_layer_fast.tzst` (noting crashes with default wrapper, issue #642). | **Architectural reference**: confirms `uint8_t` shader-v3 requirements on Valhall Mali and `STORAGE_IMAGE` vs staging buffer tradeoff. |
| **`FristOneRR-Wrapperv1`** (`FristOneRR-Admin/FristOneRR-Wrapperv1`) | Source-available Mesa fork (`src/vulkan/wrapper/` + `src/panfrost/`) | **MIT** (Mesa) | `src/panfrost/vulkan/` has **no** BCn handling; all BCn emulation lives in `src/vulkan/wrapper/` (`leegao/bionic-vulkan-wrapper`: `s3tc.comp`, `bc6.comp`, `bc7.comp`, `rgtc.h`, CPU `bcdec.h`, `needs_bc1_emulation` / `needs_bc4_emulation` in `wrapper_physical_device.c:267-268`). | **M10 reference**: shows how capability-gated BCn checks (`textureCompressionBC` / `has_bc1_support` / `has_bc4_support`) cleanly support custom PanVK drivers. |
| **`BOTWRecompAndroid`** (`bc1_astc.c`, `208746b`) | Source-available | **MIT** | Zero-search, bit-exact CPU **BC1 -> ASTC 4x4** transcoder (4x memory reduction vs `RGBA8` with zero GPU compute cost). | **Yes** (candidate for M9C CPU BC1->ASTC fast path). |
| **`MHGURecomp`** (`bcn.c`) & **`nx2android`** (`nvn_bc.c`) | Source-available | **MIT** | `R8`/`R8G8` narrow output for BC4/BC5 and SNORM `-128` clamping. | **Yes** (reference for M9B exact format mapping). |

### 3.2 Key Takeaways from Expanded Research
1. **Binary-only vs. Source-available**: `WinlatorMali`'s `leegao_bcn.tzst` ("Current"), `leegao_bcn_legacy.tzst` ("Legacy"), and `wrappers.json`'s `bcn-fcharan.tzst` are **binary-only `.tzst` distributions**; `wrapper-v2.tzst` is byte-identical to Bruno's original wrapper (no new BCn algorithm).
2. **Native-BCn-Equivalent Memory Mechanism**: Verified via `libbcn_layer.so` strings in `leegao_bcn.tzst` and `WinlatorMali`'s `BCNConfigDialog.java:18`: "native BCn-equivalent memory" works by transcoding BCn into **equal-block-size native Mali compressed formats** (`BC1 -> ETC2_R8G8B8`, `BC4 -> EAC_R11`, `BC5 -> EAC_R11G11`, `BC2/3/7 -> ASTC_4x4/ETC2_RGBA8`, `BC6H -> ASTC_HDR`), rather than uncompressed `RGBA8`.
3. **No Wrapper Import Needed**: Importing a Vulkan ICD wrapper (`bionic-vulkan-wrapper` / `GameNative`) into Peanut Native is unnecessary and counterproductive—`dm/gfx/vk_android/` already owns `VkImage` creation, staging (`vka_scratch`), and capability detection (`vka_fmt_of`). Only the **MIT compute shaders** and **capability-gating / target-format insights** should be reused.

---

## 4. Root-Cause Analysis: Community BCn Stall Case (4488x4488 Alias Texture on Mali-G615)

The reported 4–10 second frame stalls with low GPU busy (4–15 ms) on a ~4488x4488 alias BCn texture are **fully explained** by the current `vka_tex.c` architecture:
1. **Bypassed partial-update paths**: `upload_bands_tracked()` (`vka_tex.c:1624`), `upload_rows_tracked_ovr()` (`1576`), and `vka_tex_write_region()` (`3553`) all reject `im->mali_bc_dec`, forcing **full-surface** CPU deswizzle + CPU `vka_bc_decode()` across all mip levels (~20.1M pixels -> ~80–107 MB uncompressed, ~1.26M+ blocks) whenever a dirty page or `g_gw` range touches the texture.
2. **Synchronous GPU-to-CPU alias stall**: `mali_bc_alias_sync_locked()` (`vka_tex.c:4595-4634`) executes `vcap_cb_run()` (a synchronous GPU wait for `vkCmdCopyImageToBuffer`), then runs `vka_bc_decode()` on CPU on the replay thread for every mip and layer before `vkCmdCopyBufferToImage`.
3. **Repeated full-surface decode**: If adjacent objects in the same memory pool trigger `nvn_dirty` page faults or `g_gw` overlaps, the entire 4488x4488 surface is re-decoded on CPU repeatedly while GPU busy remains low (~4–15 ms).

---

## 5. BCn Workload Profiling Strategy (A5)

Before enabling GPU decoding or ASTC transcoding by default on FC27 or other titles, add **lightweight aggregated counters** (zero per-texture spam) to `M5C texprof` / `vka_tex.c` (`DM_VK_BC_PROF=1` or under `V.mali_staging`):
- Per-format decode counts (`BC1..BC7`, UNORM/SNORM/SRGB/UF16/SF16).
- Total compressed input bytes vs decoded output bytes.
- Cumulative CPU `vka_bc_decode()` time (`ns`) and GPU compute decode time (`ns`, M9B+).
- Upload call counts by site (`upload_`, `upload_sparse_parts`, `copy_bt`, `mali_bc_alias_sync_locked`).
- Repeated decode count (same `serial` decoded >1x) and alias-sync count.
- Decode-induced long frames (`>16.67 ms` / `>33.33 ms`) and peak decoded image memory estimate.
- Summarize via a small Python parser over device logs (measuring FC27's actual BCn workload first).
