# M10A — Adaptive Backend Architecture Design (M10A-3)

**Date**: `2026-12-04`  
**Goal**: Design a capability-driven, errata-aware runtime policy system that adapts across Mali generations and custom drivers while preserving the validated Mali-G925 (`M6G`) baseline, Adreno/Turnip behavior, and all explicit `DM_VK_*` overrides.

---

## 1. Proposed Pipeline

```text
GPU + Vulkan Driver (vka_dev.c)
  ├── 1. Driver Fingerprinting (vendorID, deviceID, driverID, driverVersion, rXXpY)
  ├── 2. Honest Capability Probes (API version, extensions, features, mem types, formats)
  ├── 3. Driver Errata Matching (M10A-2 database -> errata bitmask)
  ├── 4. Policy Selection (Compatibility / Balanced / Performance + User Overrides)
  └── 5. MaliPeanutGPT Rendering Backend (vka_mem, vka_draw, vka_tex, vka_shader)
```

---

## 2. Policy Classes vs. Legacy `Prefs.java` Profiles

Currently `Prefs.java:614-641` defines three static presets (`BASIC=0`, `FLOWSTATE=1`, `M6G=2`), defaulting **only** `deviceName.contains("Mali-G925")` to `M6G` and all other Mali GPUs to `FLOWSTATE`.

### Mapping to Capability-Driven Policies
| Policy Class | Legacy Equivalent | Target Hardware / Use Case | Key Settings |
|---|---|---|---|
| **Auto (Default)** | *(New)* | All Mali & PanVK devices | Selects **Performance** if CSF + `HOST_CACHED` + `push_desc` + `>= 8 GB` RAM; **Balanced** if Valhall JM / `push_desc`; **Compatibility** if Bifrost / `< VK 1.2` / known critical errata. |
| **Compatibility** | `MALI_BACKEND_BASIC` (`0`) | Bifrost (`G52/G76`), `r32–r47` errata devices, debugging | `CLASSIC_RP=1` (or non-imageless FB), `HOST_CACHED=0`, `UPLOAD_OPT=0`, `ARCH_OPT=0`, `READBACK_OPT=0`, `TEX_OUTPUT=0`, `BC_ALIAS=0`, conservative barriers. |
| **Balanced** | `MALI_BACKEND_FLOWSTATE` (`1`) | Valhall JM (`G57/G77/G68/G78`) & `6–8 GB` CSF devices | `CLASSIC_RP=1` (on ARM prop), `READBACK_OPT=1`, `HOST_CACHED=1` (if `HOST_CACHED` type exists), `BC_DECODE=Auto`, `TEX_OUTPUT` opt-in. |
| **Performance** | `MALI_BACKEND_M6G` (`2`) | Verified CSF flagships (`Mali-G925`, `G720`, `G715`) | Full M6G–M8B–M9B–M11D baseline: `HOST_CACHED=1`, `DM_DIRTY_CHUNK=1`, `SW_CACHE=1`, `PUSH_DELTA=1`, `GW_ROW_OPT2=1`, `PREP_OPT=1`, `CLASSIC_RP=1`, `BC_DECODE=GPU`. |

---

## 3. Backward Compatibility & Non-Negotiable Preservation

1. **Mali-G925 Baseline Preserved**: Under **Auto**, Mali-G925 (`r49p1`, 12 GB) resolves to the exact **Performance (`M6G`)** + `DM_VK_CLASSIC_RP=1` configuration validated in M11D.
2. **Existing UI & `DM_VK_*` Overrides Preserved**:
   - `DM_VK_MALI_STAGING=0/1`, `DM_VK_CLASSIC_RP=0/1`, `DM_VK_MALI_PASS_DUP_NULL=0/1`, `DM_VK_MALI_BC_DECODE=0/1/2`, `DM_VK_MALI_BC_ALIAS=0/1`, `DM_VK_MALI_TEX_OUTPUT=0/1`, `DM_RES_SCALE`, and `DM_VK_MALI_HOST_CACHED=0/1` always take precedence over Auto policy defaults.
   - `Prefs.java` keeps existing preference keys (`MALI_BACKEND_BASIC/FLOWSTATE/M6G`) mapped cleanly to the new policy classes.
3. **Adreno / Turnip Untouched**: Non-ARM devices (`driverID != VK_DRIVER_ID_ARM_PROPRIETARY && vendorID != 0x13B5 && driverID != VK_DRIVER_ID_MESA_PANVK`) bypass Mali policy selection completely.
4. **No Silent Accuracy Drops**: Policy selection never disables required draws, skips formats silently, or lowers resolution scale without user configuration.
