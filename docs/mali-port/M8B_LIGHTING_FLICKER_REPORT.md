# M8B-0D Lighting Flicker Investigation Report

## 1. User Observation (`v0.5-preview-rc1`)

- Lighting flicker in FC27 (`0100C49025D3E000`) occurs primarily when moving toward either edge of the football pitch, appearing potentially related to Bloom, Auto Exposure, or camera-dependent luminance changes.

## 2. Source Audit & Root-Cause Hypotheses (`dm/gfx/vk_android/`)

1. **Temporal Auto-Exposure / Bloom NaN or Inf Propagation**:
   - When the camera pans toward pitch edges (high-contrast stadium sunlight vs. deep shadow / ad-board transitions), a single `NaN`/`Inf` texel written into an HDR intermediate (`R16G16B16A16F` / `R11G11B10F`) propagates across temporal luminance reduction / auto-exposure history buffers, causing frame-to-frame brightness flicker.
   - **Available Diagnostic**: `DM_VK_NANSCAN=1` (`vka_nanscan.c` + `vka_draw.c:493`) already scans float color attachments per pass and logs the offending shader key + texel coordinates.
2. **B2T Mirror Guard (`vka_tex.c:3144`) & `tiled_wb` Interaction**:
   - In M7A, `vka_tex_b2t_mirror()` was guarded with `if (V.mali_staging || ...)` to eliminate the `SIGSEGV` crash on Mali stock. While returning `0` preserves prior `copy stands alone` semantics, any buffer-to-texture copy into a luminance/exposure texture that subsequently reads back via guest storage would not mirror into block-linear storage.
3. **Render Pass Load/Store & Alias Synchronization (`vka_draw.c`, `vka_tex.c`)**:
   - Missing barriers or stale `gw_sync` / `mali_synced` state on temporal history buffers reused across passes could expose uninitialized or partially flushed tile contents on Mali TBDR.

## 3. Diagnostic Plan (Preserving Bloom/HDR/Auto Exposure)

- Do **not** disable Bloom, HDR, or Auto Exposure.
- Capture a short pitch-edge reproduction on `0.6-m8b-diag1` with `DM_VK_NANSCAN=1` (diagnostic-only via `env.txt`) to isolate whether NaN/Inf in HDR float attachments triggers the flicker, and compare against `DM_VK_TILED_WB=0` if needed.
- **Status**: Source hypotheses documented; controlled pitch-edge diagnostic capture **PENDING**.
