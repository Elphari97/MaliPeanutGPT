# IC-G18G-R — Demon Slayer (`0100AD80208A8000` v1.80) Full Shader Corpus Inventory

- **Date**: `2026-12-07`
- **Milestone**: `IC-G18G-R` Phase B (Full-Title Shader Inventory)
- **Input**: Owner's local NUP (`update/917504` + `base` RomFS: `pakchunk0-Switch.pak`, `pakchunk0-Switch.utoc`, `pakchunk10-Switch.utoc`), decoded via in-repo `unoodle` (`dm/third_party/ooz`) and matched against [shader_map.tsv](../../dm/games/0100AD80208A8000/shader_map.tsv) and [shader_pairs.tsv](../../dm/games/0100AD80208A8000/shader_pairs.tsv).
- **Raw Output**: `.mali-dev/diagnostics/ic-g18gr/phase_b/shader_inventory.json` (scan time `65.39 s` in WSL2).

---

## 1. Corpus Coverage (`VERIFIED`)

| Metric | Count | Notes |
|---|---|---|
| Profile `shader_map.tsv` entries | `128,449` | Full v1.80 (`917504`) shader table |
| Unique shaders scanned & matched | **`128,449` (`100.00%`)** | Exact 1:1 `skey(ctl, code)` match |
| Vertex Shaders (`VS`) | `16,538` | `115` engine, `16,342` game, `81` global |
| Pixel / Fragment Shaders (`PS`) | `101,593` | `364` engine, `99,756` game, `1,473` global |
| Compute Shaders (`CS`) | `10,314` | `33` engine, `8,994` game, `1,287` global |
| Geometry Shaders (`GS`) | **`4`** | `2` engine (`m_SimpleVolumetricCloud`), `2` global |
| Tessellation Shaders (`TCS` / `TES`) | **`0` / `0`** | Zero tessellation shaders in entire title |

---

## 2. Distinction Between Warnings, Unique Shaders, Pipelines, and Draws (`VERIFIED`)

| Quantity | Value | Source |
|---|---|---|
| **Unique `ClipDistance`-writing VS in full title** | **`11,926 / 16,538` (`72.11%`)** | Phase B full-corpus SPH + SASS scan |
| **Startup Eden warnings** (`Ignoring clip distance store`) | `91–93` (menu startup), `160` (longer run) | IC-G18F `eden_log.txt` (`40.3%` of `231` cached startup PSOs) |
| **Runtime draw occurrences in 1 captured frame window** | `401` `clip_sph_draws` (draws `5969..6369`) | IC-G18F `closure/summary.json` |
| **Unique `ClipDistance`-writing GS / TCS / TES** | **`0` / `0` / `0`** | Phase B full-corpus scan |
| **Unique `ClipDistance`-reading PS** | **`0 / 101,593` (`0.00%`)** | Phase B full-corpus scan (`imap_systemc == 0x0000`) |

**Key Conclusion**: `72.11%` of all Vertex Shaders in Demon Slayer (`11,926` unique modules) write `ClipDistance[0]`. This definitively rules out per-shader whitelisting or primary-shader-only fixes and proves a **general capability-gated SPIR-V lowering pass** is required.

---

## 3. ClipDistance Plane, Indexing, and Formula Classification (`VERIFIED`)

| Property across all `11,926` clip-writing VS | Result | Classification |
|---|---|---|
| **Active plane mask (`SPH[0x48]` `omap_systemc`)** | **`0x01` (plane 0 only) in `11,926 / 11,926` (`100.00%`)** | `VERIFIED` |
| **Planes `1..7` written** | **`0 / 11,926` (`0.00%`)** | `VERIFIED` |
| **SASS `AST a[0x2c0]` static vs dynamic indexing** | **`11,926` static `[0]`, `0` dynamic (`0.00%`)** | `VERIFIED` |
| **UE5 `cb3[122]` (`c[3][0x7a0..0x7ac]`) dot-product formula** | **`11,834 / 11,926` (`99.23%`)** | `VERIFIED` |
| **Non-`cb3[122]` clip-writing VS** | `92 / 11,926` (`0.77%`; Niagara Ribbon, VolumetricCloud, DLC VFX — still static plane 0 `AST a[0x2c0]`) | `VERIFIED` |
| **VS with `does_global_store`** | `49 / 11,926` (`0.41%`) | `VERIFIED` |

*Note*: The `92` non-`cb3[122]` clip-writing VS further demonstrate why a general SPIR-V `ClipDistance` lowering is strictly superior to any UE5 `cb3[122]` constant-buffer pattern matcher.

---

## 4. Varying Location Headroom (`VERIFIED`)

Stock ARM Mali-G925 (`r49p1`) reports `maxVertexOutputComponents = 128` (`32` `vec4` locations) and `maxFragmentInputComponents = 128` (`32` `vec4` locations).

| Max Used Generic Output Location (Maxwell SPH `omap_generic`) | Clip-Writing VS Count |
|---|---|
| `-1` (0 generic outputs; `Position` + `ClipDistance[0]` only) | `2,420` |
| `0` | `2,045` |
| `1` | `2,402` |
| `2` | `2,162` |
| `3` | `1,741` |
| `4` | `839` |
| `5` | `275` |
| `6` | `33` |
| **`7` (global maximum across all `11,926` clip VS)** | **`9`** |
| `8..31` | **`0`** |

- Every single clip-writing VS in Demon Slayer uses at most **`8` generic locations (`0..7`)** out of `32` available.
- Even after `vk_android_build.py` (`spvn.c:init_outputs`) injects up to `17` `dm_pad*` locations (`0..16`), **`Location 17..31` (`15` full `vec4` slots = `60` scalar components)** remain completely free for collision-free `ClipDistance` lowering.

---

## 5. Geometry Shaders & Pass Classifications (`VERIFIED`)

All **4 / 4** Geometry Shaders in the entire game were individually audited:

| Key | Source | `imap_systemc` | `omap_systemc` | `AST a[0x2c0..0x2dc]` | `does_load_or_store` |
|---|---|---|---|---|---|
| `ce78904f1bb1e837` | `GlobalShaderCache-SP_GLSL_SWITCH.bin#UE6ef71e` | `0x0000` | `0x00` | `[]` | `0` |
| `671c6c8ac7d8a573` | `GlobalShaderCache-SP_GLSL_SWITCH.bin#UE718e2f` | `0x0000` | `0x00` | `[]` | `0` |
| `f3557c7244ccae9a` | `m_SimpleVolumetricCloud.uasset#UEcece` | `0x0000` | `0x00` | `[]` | `0` |
| `ad183b4ab4c6237a` | `m_SimpleVolumetricCloud.uasset#UE1f463` | `0x0000` | `0x00` | `[]` | `0` |

- **Pass classes confirmed in IC-G18F traces**:
  1. **Opaque Depth PrePass (`ns=1`, VS-only)**: `rt_active=0`, `D24S8`, `GEQUAL`, `depth_write=1`, `stencil=0`, `msaa=1x` (e.g., `206f0c6f284f21e1`). Requires **VS lowering + synthesized minimal discard-only FS**.
  2. **Masked Depth PrePass (`ns=2`, VS+FS with `KIL`)**: `rt_active=0`, `D24S8`, `GEQUAL`, `depth_write=1`, `stencil=0`, `msaa=1x` (e.g., `7ae2d605ff360404` + `d64c6e2e7d9f058c`). Requires **VS lowering + FS prologue-discard injection before existing `KIL`s**.
  3. **BasePass G-Buffer (`ns=2`, VS+FS)**: `rt_active=7`, same `D24S8`, `EQUAL`, `depth_write=0`, `stencil=1`, `msaa=1x`. Requires **VS lowering + FS prologue-discard injection preserving `Position` invariance and late-Z stencil/color ordering**.
- **SPIR-V `EarlyFragmentTests` note**: In MaliPeanutGPT's HLE shader library, `EarlyFragmentTests` is checked directly on the compiled SPIR-V module (`OpExecutionMode EarlyFragmentTests`), and `vka_shader_pfb_pick` (`vka_shader.c:295`) already maintains a non-`EarlyFragmentTests` twin for any pool-feedback FS.
