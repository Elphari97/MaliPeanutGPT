# M10B-0 — Baseline & Custom-Driver (`panvk-kbase-android`) Research

**Date**: `2026-12-04`  
**Branch**: `m10-operation-legacy` (from `m10u-0111-validated` `02ddf6f9`)  
**Upstream**: Peanuts Native `v0.1.11-1` (`663e598b`)

---

## 1. M10B-0 Baseline Limitations (From M10U)

M10U (`0.8-m10u-0111`) was accepted as a development checkpoint with short smoke-test validation only. Before accepting the final **M10B** checkpoint, the following full validations must be completed on Xiaomi 15T Pro:
1. **FC27 (`0100C49025D3E000`)**: Two complete Kick Off matches.
2. **Stray (`010075101EF84000`)**: Regression run confirming ~30 FPS, clean color rendering, and `0` crashes.
3. **Extended Power & Temperature Comparison**: Unplugged discharge comparison against the M11D / M9C-D++ baselines.

---

## 2. Custom-Driver Research: `zenithblue-oss/panvk-kbase-android`

- **Repository**: `https://github.com/zenithblue-oss/panvk-kbase-android`
- **License**: Mixed — scaffolding/scripts/docs under **MIT** (`LICENSES/MIT.txt`), Mesa upstream under **MIT/X11**, vendored Winlator X server under **LGPL-2.1** (see `NOTICE.md`). *(Research reference only; no code copied.)*
- **Architecture**: Standalone Mesa **PanVK** (`libvulkan_panfrost.so`, `VK_DRIVER_ID_MESA_PANVK`) communicating directly with Android's `/dev/mali0` (`mali_kbase`) without root, targeting Bifrost (`v6`, `v7`) and Valhall (`v9`–`v14`, JM & CSF).

### Key Findings for MaliPeanutGPT M10B-3
1. **Staging / Copy Mode (`V.mali_staging`)**:
   - Currently `vka_dev.c:341` only auto-enables `V.mali_staging` when `!V.placed && !V.fd_alias && pdr0.driverID == VK_DRIVER_ID_ARM_PROPRIETARY`.
   - On PanVK (`VK_DRIVER_ID_MESA_PANVK`), `peanuts_placed_probe()` (`vka_dev.c:454`, `#47`) can reject placed maps. If `!V.placed && !V.fd_alias`, PanVK **must** also fall back to `V.mali_staging = 1` automatically instead of failing with `guest memory stays anonymous`. Conversely, if a PanVK build passes `peanuts_placed_probe()` or `vka_fd_probe()`, `V.mali_staging` stays `0` (no redundant staging).
2. **BCn Decoding**:
   - Mali hardware lacks native BCn; `panvk-kbase-android` relies on external/wrapper BCn decoding (e.g., `bcn_layer`) unless PanVK adds internal emulation. `vka_tex.c` should key BCn emulation strictly on `!hw_bcn` (format feature check) when `V.mali_staging || is_mali_gpu`, never assuming `V.mali_staging` is required for BCn decode.
3. **Proprietary Driver Workarounds Must Be Gated Off on PanVK**:
   - `panvk-kbase-android` does **not** use `libGLES_mali.so`:
     - Does **not** suffer from `r49p1` Dynamic Rendering Scudo `mmap/munmap` churn (`MALI-ERR-001`).
     - Does **not** suffer from `r42–r47` proprietary compiler erratum `3787671` (`MALI-ERR-004`).
     - Exposes `VK_EXT_robustness2` `nullDescriptor` on `PAN_ARCH >= 10` (and patched `jm-v7`).
   - Hardware TBDR semantics (`MALI-ERR-002` `pass_dup_null`, `MALI-ERR-003` `rt_narrow`, `MALI-ERR-007` `slin` format capability) still apply if hardware lacks the feature, keyed on capability/TBDR rather than `libGLES_mali` bugs.
