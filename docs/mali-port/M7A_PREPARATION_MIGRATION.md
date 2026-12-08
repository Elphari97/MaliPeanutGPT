# M7A NUP & Game Pack Migration Strategy

**Date**: 2026-12-01  
**Branch**: `m7a-upstream-019-fullstack`

---

## 1. Artifact Compatibility Matrix

| Artifact | Location / Format | Compatibility (0.1.7 → 0.1.9) | Action Required |
|---|---|---|---|
| **User Game Dumps (`.nsp`/`.xci`/`.nsz`/`.xcz`)** | User storage | **Fully Compatible** | Keep untouched. |
| **Imported `.nup` Container** | `<title>-work/*.nup` | **Compatible** (container format unchanged) | Keep existing `.nup`; re-import only if truncated or missing updates/DLC. |
| **Prepared Native Code (`rewritten/` / `main.patched.bin`)** | `<pack>/code/` | **Rebuild Recommended** | Re-run Prepare so 0.1.9 `patch_nso.py` & `sdk_patches.py` metadata match. |
| **Shader Library (`dmsh_vk.lib`)** | `<pack>/shaders/v-<DMSH_VK_CHAIN>/` | **INCOMPATIBLE** (`c679ddfbc5db` → `c1eff1d2d8c1`, ABI `3d4e8bb1e1e8` → `288a138fa7d1`) | **Mandatory Shader Rebuild**. Verified directly with `vk_android_upgrade.py`: `NoPath: no upgrade from version c679ddfbc5db to c1eff1d2d8c1 (stops at 327c6383b614)`. |
| **Pipeline Cache (`vk_prewarm` / driver PSO cache)** | `<pack>/` & app cache | **Invalidate on shader rebuild** | Regenerated automatically on first launch after shader rebuild. |
| **Save Data** | `Android/data/<pkg>/files/saves*` | **Fully Compatible** | Never auto-deleted; isolated package ID `dev.nxnative.peanutmali.m7a.fullstack` keeps stable saves separate. |
| **Game Settings (`SharedPreferences` / `env.txt`)** | App private / files dir | **Compatible** | Preserved; Mali backend defaults (`M6G`) apply automatically. |

---

## 2. Mandatory Gate for FC27 (`0100C49025D3E000`)

Before running Gates E–H on Xiaomi 15T Pro, FC27 must be **freshly prepared** directly on-device using `MaliPeanutGPT-M7A-019-NativePack-debug.apk` (or via desktop `peanuts_build.py --push` with `.NET 10.0.114`).
