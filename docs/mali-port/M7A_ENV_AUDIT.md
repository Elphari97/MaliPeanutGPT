# M7A Environment & Configuration Audit

**Date**: 2026-12-01  
**Branch**: `m7a-upstream-019-fullstack`

---

## 1. Mali Environment Variables (Preserved)

| Variable | Default (Runtime) | Default (Launcher `Prefs.maliBackendEnv` M6G) | Purpose |
|---|---|---|---|
| `DM_VK_MALI_STAGING` | Auto-enabled on ARM Mali (`driverID == 9`) when `!placed && !fd_alias` | Auto | Shadow/staging Copy Mode |
| `DM_VK_MALI_ROBUST_ACCESS` | `0` | `1` | Enables `robustBufferAccess` on Mali staging |
| `DM_VK_MALI_READBACK_OPT` | `1` | `1` | GPU-auth readback optimization (M6C/M6D) |
| `DM_VK_MALI_UPLOAD_OPT` | `0` (guarded by `V.mali_staging`) | `1` | Dirty-tracked RO shadow cache (M6E) |
| `DM_VK_MALI_ARCH_OPT` | `0` (guarded by `V.mali_staging`) | `1` | TBDR mid-pass split avoidance (M6F) |
| `DM_VK_MALI_HOST_CACHED` | `0` | `0` | Opt-in `HOST_CACHED` shadow memory (M6B) |
| `DM_VK_MALI_TEX_SHADOW_SYNC` | `1` | `1` | Shadow sync for software BCn / texture uploads |
| `DM_VK_MALI_FENCE_READBACK` | `1` | `1` | Fence-ordered readback retirement |
| `DM_VK_MALI_BATCH_READBACK` | `1` | `1` | Batched RO subtraction |
| `DM_VK_MALI_INTERVAL_CACHE` | `1` | `1` | Coalesced interval RO cache |

---

## 2. Upstream 0.1.9 Environment Variables Integrated

- `DM_THERMAL_CAP` (default `1` when profile sets `thermal_cap`): holds frame caps above 30 FPS at 30 FPS when thermal state is serious or worse (`hle_fpslock.c`, `GameActivity.java`).
- `DM_VK_BAR_SCOPED` (default `1`): stage-scoped render-pass barriers (`vka_draw.c`, `vka.h`).
- `DM_VK_B2T_MIRROR` (default `1`): buffer-to-texture block-linear storage mirror (`vka_tex.c`).
- `DM_VK_TU_FLUSHALL`: Turnip-only `TU_DEBUG=flushall` diagnostic (`vka_dev.c` — gated on `VK_DRIVER_ID_MESA_TURNIP`, zero impact on Mali).
- `DM_XBOX_LABELS` / `DM_PAD_LABELLED`: removed from `GameActivity.java` UI in 0.1.9; remain available via Advanced switches / `env.txt`.

---

## 3. Compatibility Assessment

- All Mali defaults in `Prefs.maliBackendEnv()` remain intact and isolated from Adreno/Turnip/PanVK (`V.mali_staging` guard).
- `DM_FPS_TARGET` and `hle_fpslock.c` work with FC27 `v458752`, `v524288`, and `v589824` without requiring manual `env.txt` overrides.
