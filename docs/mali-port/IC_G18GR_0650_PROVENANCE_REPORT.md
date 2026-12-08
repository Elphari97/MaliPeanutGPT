# IC-G18G-R — Register `0x650` (`SET_USER_CLIP_OP`) Provenance Report

- **Date**: `2026-12-07`
- **Milestone**: `IC-G18G-R` Phase A (Bounded Provenance Investigation; elapsed ~5 min of 20 min max cap)
- **Target**: Maxwell B (`0xB197`, Tegra X1 `GM20B`) method byte `0x1940` / word register `0x650` (`NVB197_SET_USER_CLIP_OP`)
- **Evidence Archive**: `.mali-dev/diagnostics/ic-g18gr/phase_a/` (hashed in `.mali-dev/diagnostics/ic-g18gr/sha256_manifest.json`)

---

## 1. Executive Verdict

Primary NVIDIA silicon documentation (`open-gpu-doc` `clb197.h`) and NVIDIA's official Tegra X1 `GM20B` binary golden-context firmware (`nvidia/gm20b/gr/sw_method_init.bin` → `../../gm200/gr/sw_method_init.bin`) **explicitly initialize `class 0xB197` register `0x650` (byte offset `0x1940`, `NVB197_SET_USER_CLIP_OP`) to `0x00000000` (all 8 planes = `CLIP`)** during every `GM20B` graphics context creation (`VERIFIED`).

Combined with `deko3d` (which runs on retail Nintendo Switch Horizon OS `nvdrv` and writes `0x544 = 0xFF` without ever writing `0x650`) and IC-G18F's capture of Demon Slayer's real unmodified `subsdk0` NSO (NVN 55.15, which emitted `0x544 = 0xFF` at `seq = 1` and `0` writes to `0x650` across `446,400` draws), **`0x650 = 0x00000000` (`CLIP`) on retail Switch Horizon OS is `SUPPORTED INFERENCE` at the highest non-console confidence level**, while cleanly preserving the honest boundary that Nintendo's proprietary Horizon OS `nvdrv` binary itself was not directly inspected.

---

## 2. Layer-by-Layer Provenance Matrix

| Layer | Primary Source Inspected | Exact Observed Evidence | Classification |
|---|---|---|---|
| **1. Hardware Register Encoding** | NVIDIA `open-gpu-doc` `classes/3d/clb197.h` (`404,915` B) | `L2673`: `NVB197_SET_USER_CLIP_ENABLE = 0x1510` (word `0x544`, bits `0..7` = `PLANE0..7`, `0=FALSE`, `1=TRUE`). `L3372`: `NVB197_SET_VIEWPORT_CLIP_CONTROL = 0x193c` (word `0x64f`). `L3401–3425`: `NVB197_SET_USER_CLIP_OP = 0x1940` (word `0x650`, bits `0, 4, 8, 12, 16, 20, 24, 28` = `PLANE0..7`, `0x0=CLIP`, `0x1=CULL`). | **`VERIFIED`** |
| **2. NVIDIA `GM20B` Golden-Context Firmware Netlist** | `linux-firmware` `nvidia/gm20b/gr/sw_method_init.bin` (`33` B symlink → `../../gm200/gr/sw_method_init.bin`, `10,800` B, `1,350` `(addr, val)` pairs, SHA-256 `6372e2f6f547d7bd...`) | Decoded `(reg = addr >> 16, cls = addr & 0xFFFF)`:<br>- `idx=1171`: `class=0xB197 reg=0x64f (0x193c) val=0x00002c1c`<br>- `idx=1175`: `class=0xB197 reg=0x544 (0x1510) val=0x00000000`<br>- **`idx=1176`: `class=0xB197 reg=0x650 (0x1940) val=0x00000000`** (`PLANE0..7 = CLIP`). | **`VERIFIED`** |
| **3. Linux Kernel Context Creation (Nouveau / L4T `nvgpu`)** | Linux `drivers/gpu/drm/nouveau/nvkm/engine/gr/ctxgm20b.c` (`3,039` B) | `L25–70` (`gm20b_grctx_generate_main`): executes `gf100_gr_mmio(gr, gr->sw_ctx)` (`L33`), then **`gf100_gr_mthd(gr, gr->method)` (`L64`)** which replays every `(class, reg, val)` entry from `gm20b/gr/sw_method_init.bin` into the golden PGRAPH context before `gf100_gr_icmd(gr, gr->bundle)` (`L67`). Identical mechanism in NVIDIA L4T `nvgpu` (`gr_ctx_gm20b`). | **`VERIFIED`** |
| **4. Retail Switch Hardware User-Space (`deko3d`)** | `devkitPro/deko3d`: `source/maxwell/engine_3d.def` (`14,922` B), `gpu_3d_base.cpp` (`22,679` B), `gpu_3d_state.cpp` (`10,565` B) | `engine_3d.def:457` defines `0x544 ClipDistanceEnable`; `gpu_3d_base.cpp:174` writes `ClipDistanceEnable = 0xFF`; `gpu_3d_state.cpp:42` writes `ViewVolumeClipControl (0x64F) = 0x181D` (exact match to IC-G18F `reg_0x64f = 6173 = 0x181d`). `deko3d` **never defines or writes `0x650`**, relying on Switch `GM20B` context default `0x650 = 0` (`CLIP`). | **`VERIFIED`** |
| **5. Guest NVN Driver (`subsdk0` 55.15)** | IC-G18F Android ARM64 NCE capture (`7C1A58CAC01C4AA3935C6243F69CF0D39B351C44`) | Unmodified guest `subsdk0` wrote `0x544 = 0xFF` (`seq = 1`) and `0x64f = 0x181D`, and emitted **0 writes to `0x650` across `446,400` draws**. NVN's 739-function API has no dynamic `SET_USER_CLIP_OP` setter. | **`VERIFIED`** |
| **6. Emulator Default (Eden `4ddefde5e1`)** | `Maxwell3D::InitializeRegisterDefaults()` (`maxwell_3d.cpp:71`) | `std::memset(&regs, 0, sizeof(regs))` zeros `regs.user_clip_op`. Consistent with `sw_method_init.bin` entry `1176`, but not treated as independent hardware proof. | **`VERIFIED` (non-authoritative)** |
| **7. Retail Horizon OS `nvdrv` Golden Context** | Proprietary Nintendo kernel driver (not inspected) | Because Horizon OS runs on the same `GM20B` silicon, uses NVIDIA's `gm20b` golden-context netlist, and both `deko3d` and real `subsdk0` rely on `0x650 = 0` (`CLIP`) without writing `0x650`, Horizon OS `0x650 = 0` (`CLIP`) is strongly supported, though uninspected directly. | **`SUPPORTED INFERENCE`** |

---

## 3. Clarification on `gm20b_sw_bundle_init.bin`

Parsing `gm20b_sw_bundle_init.bin` (`7,616` B, `952` pairs) showed entries `(833, 0x64f, 0x1)` and `(834, 0x650, 0x1)`. These are **internal PGRAPH bundle-RAM addresses** (`gf100_gr_icmd`), **not** Maxwell 3D class `0xB197` method offsets. Class `0xB197` methods live exclusively in `sw_method_init.bin` (`(reg << 16) | class_id`), where `idx=1176` explicitly sets `(class=0xB197, reg=0x650)` to `0x00000000`.

---

## 4. Gate Impact

- No further Eden captures are needed or justified.
- The `0x650 = CLIP` operating assumption for `ClipDistance[0]` in Demon Slayer is now grounded in **primary NVIDIA `GM20B` silicon firmware (`sw_method_init.bin` entry `1176`)**, eliminating circular reliance on Eden's `memset(0)`.
- IC-G19 admission guards still conservatively reject any shader declaring `BuiltIn CullDistance` (`OpCapability CullDistance` or `CullDistance` stores).
