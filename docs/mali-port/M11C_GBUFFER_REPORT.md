# M11C — Operation Hyrule: G-buffer Recovery Report

**Date**: `2026-12-03`  
**Branch**: `m11-operation-hyrule`  
**Checkpoint**: `m11c-gbuf-validated` (built on `m11r-research-complete` / `642f3740`)  
**Device**: Xiaomi 15T Pro (`2506BPN68G`), Dimensity 9400+, ARM Mali-G925-Immortalis MC12 (`v1.r49p1-03bet0`), Stock Vulkan `1.3.278`  
**Test App**: `dev.nxnative.peanutmali.m9b4.test` (`0.8-m11c-gbuf`, `D88A0B49...`, `153/153` profiles)

---

## 1. Confirmed Root Cause (Step 1)

`M11C dup_attach` diagnostics in `dm/gfx/vk_android/vka_draw.c` (`rp_begin()`) directly confirmed the M11R hypothesis on Mali-G925:
- BOTW's G-buffer pass (`mode=dynamic`, `ncolor=6`) binds identical `VkImageView`s to paired color attachment slots in every G-buffer pass:
  - **`slots=(1,2)`**: `nvn=0x38` (`VK_FORMAT_R8G8B8A8_UNORM`, albedo), `serial=34450`/`38121`
  - **`slots=(3,4)`**: `nvn=0x25` (`VK_FORMAT_R8G8B8A8_UNORM`, normals), `serial=34452`/`38123`
- On Mali-G925 TBDR, each color attachment slot owns an independent tile buffer and stores back at pass end; the masked/unwritten duplicate slot (`2` and `4`) stored stale/zero tile contents **last**, overwriting albedo and normals and leaving Link and world geometry as pitch-black silhouettes.
- **Pass-opening `chmask=0` discovery**: In `~10%` of G-buffer passes (`neither=10,796` out of `99,576` duplicate slots in `213803.log`), the opening draw is depth-only (`chmask=0x00000000`, `fout=0x01`). Leaving both duplicate slots bound on such passes caused frame-to-frame flickering between restored rendering and black silhouettes. Dropping the higher slot `i` conservatively on `!wi && !wj` (with `R.dup_null` pass-splitting in `vka_draw()` if a later draw writes `i`) eliminated the flicker completely (`split=0`).

---

## 2. Implementation (`dm/gfx/vk_android/vka_draw.c`)

- **Experimental Toggle**: `DM_VK_MALI_PASS_DUP_NULL=0/1` (default **`0` = OFF**, Mali-gated via `V.mali_staging`).
- **Mechanism**:
  - `rp_begin()` compares `ca[i].imageView == ca[j].imageView` for `0 <= j < i < n`.
  - If both slots have active write masks and fragment outputs (`wi && wj`), both are kept conservatively (`both_active`).
  - Otherwise (`wi != wj` or `!wi && !wj`), drops the non-written (or higher `i` when neither writes) slot by setting `ca[drop].imageView = VK_NULL_HANDLE`, `R.cf[drop] = VK_FORMAT_UNDEFINED`, `R.ckind[drop] = 0`, and `R.dup_null |= 1u << drop` (preserving slot numbering for both dynamic rendering and `vka_classic_rp()`).
  - `vka_draw()` checks `R.dup_null` before `rp_begin()` and calls `vka_rp_end()` if a later draw in the same open pass actively writes a dropped slot.
  - Diagnostics: `M11C dup_attach:` (bounded) and `M11C dup_diag:` in `vka_drv_memo_stats()`.

---

## 3. A/B & Regression Validation Results

### 3.1 BOTW (`01007EF00011E000`, Update `1.6.0`)

| Arm / Scene | Log | `M11C dup_diag` | Visual & Stability Result |
|---|---|---|---|
| **Arm A (`DM_VK_MALI_PASS_DUP_NULL=0`)** — Shrine | `01007EF00011E000-20261203-213140.log` | `passes=2368 slots=4736 dropped=0` | Unchanged from M11B: Link and Shrine walls pitch-black silhouettes, fog/HUD only. |
| **Arm B1 (initial, `=1`)** — Shrine | `01007EF00011E000-20261203-213223.log` | `passes=1685 slots=3370 dropped=3040 neither=330` | Link skin & Shrine carvings restored, but flickered back to black on `neither=330` passes. |
| **Arm B2 (fixed `neither`, `=1`)** — Shrine + Great Plateau | `01007EF00011E000-20261203-213803.log` (`6,917+` frames) | `passes=49788 slots=99576 dropped=99576 both_active=0 neither=10796 split=0` | **Flicker eliminated.** Shrine of Resurrection, Great Plateau cliffs, Death Mountain, Hyrule Castle, grass, trees, shadows, Link, and HUD all render (`18.7–30.0 fps`, `0` crashes, `0` new `[RED]` errors). **Remaining defect**: localized **cyan** and **red/yellow** overexposure ("cháy xanh / cháy đỏ") in certain outdoor views. |

### 3.2 FC27 Quick Regression Gate (`0100C49025D3E000`, `1.0x`, `60 FPS`, `DM_VK_MALI_PASS_DUP_NULL=1`)
- **Log**: `0100C49025D3E000-20261203-214549.log` (`7,710+` frames).
- **`M11C dup_diag`**: `passes=0 slots=0 dropped=0 both_active=0 neither=0 split=0 on=1` (zero duplicate attachments in FC27).
- **Result**: Kick Off gameplay ran cleanly at **`59.9–60.0 fps`** (`GPU busy p50 11.1–11.7 ms`), `0` crashes, `0` new `[RED]` errors. (User noted a pre-existing Career-mode black background flicker unrelated to M11C.)
- **Default Policy**: Keep `DM_VK_MALI_PASS_DUP_NULL=0` as default until two full FC27 matches are validated (Step 4 promotion gate).

---

## 4. Decision Gate & Next Step (M11D)

- **Decision**: **Partially Restored** — G-buffer albedo/normals and 3D world/character rendering are restored and flicker-free.
- **Remaining BOTW Visual Defect**: Localized **cyan** and **red/yellow** overexposure in outdoor Great Plateau scenes.
- **Next Isolated Investigation (**M11D**)**: Run targeted `DM_VK_NANSCAN=1` / `2` and inspect HDR/bloom render targets (`R11G11B10_FLOAT` / `RGBA16F`), non-BCn `LOAD_OP_LOAD` RTs (`7077d56`), `vk_sampler_plain`, and `format 0x25` linear writes to isolate the overexposure root cause.
