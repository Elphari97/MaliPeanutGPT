# MaliPeanutGPT — Feature Status & Transparency Matrix

> **Hidden does not mean obsolete.** Hiding a control from the Android UI does **not** remove its backend implementation.

| Feature | Classification | UI Location / ENV | Notes |
|---|---|---|---|
| **Stock Mali Driver Support (`DM_VK_MALI_STAGING`)** | **Available in public APK** (Default ON on Mali) | Automatic / `Mali backend profile` | Copy-mode shadow staging; no root or custom driver required. |
| **Native-Pack On-Device Builder** | **Available in public APK** | Home › **Prepare** | Includes `libdmsh_xlate.so`, `libunoodle.so`, `libzbicdec.so`, Python 3.14. |
| **Fake-Pack Engine** | **Excluded from public APK** | Build flag `-PnxPackEngine=fake` | Used only for fast UI dev builds; never shipped in Community Preview. |
| **BCn Decoder (`CPU` / `GPU` / `Auto`)** | **Available in public APK** | `ADVANCED / Mali Texture` (`DM_VK_MALI_BC_DECODE`) | Default `CPU (0)`. |
| **BCn Alias** | **Available in public APK** / **Opt-in** | `ADVANCED / Mali Texture` (`DM_VK_MALI_BC_ALIAS`) | Simple ON/OFF toggle; default `OFF`. |
| **ASTC Compression (4×4)** | **Available in public APK** / **Opt-in** | `ADVANCED / Mali Texture` (`DM_VK_MALI_TEX_OUTPUT`) | Simple ON/OFF toggle; default `OFF`. |
| **G-buffer Recovery** | **Available in public APK** / **Opt-in** | `ADVANCED / Mali Compatibility` (`DM_VK_MALI_PASS_DUP_NULL`) | Simple ON/OFF (`"BOTW needs this ON."`), default `OFF`. |
| **Texel Buffer GPU Writeback** | **Available in public APK** | `ADVANCED / Mali Compatibility` (`DM_VK_TBUF_GW`) | Default `OFF` on Mali (`"OFF for FC27, BOTW and Stray. ON for Demon Slayer 2."`). |
| **ClipDistance Emulation** | **Available in public APK** / **Experimental** / **Opt-in** | `ADVANCED / Mali Compatibility` (`DM_VK_MALI_CLIP_EMU`) | Default `OFF`; bounded to static `ClipDistance[0]`. |
| **ZeroFG Frame Generation** | **Available in public APK** / **Opt-in** | `GRAPHICS / Frame Generation` (`DM_FG_ENGINE=2`) | Sole user-facing FG engine (`Fixed x2` & `FluidMotion`). |
| **True Super Resolution (`FSR 1` / `SGSR 1`)** | **Available in public APK** / **Opt-in** | `GRAPHICS / Super Resolution` (`DM_VK_FSR` / `DM_VK_PRESENT_SGSR`) | Spatial presentation SR; bypassed at `1.0x` native scale. |
| **Recommended Game Profiles** | **Available in public APK** | Game page / launch prompt (`RecommendedProfiles.java`) | 5 Title-ID profiles with explicit consent (`Keep My Current Settings` preserved). |
| **Experimental PanVK Driver Links** | **Available in public APK** / **Unverified** | `Settings › GPU driver` (`DriverFetch.java`) | Optional links (`FristOneRR`, `adesyaefull`); binaries not bundled. |
| **LSFG (Lossless Scaling FG)** | **Hidden from UI** / **Dormant backend** | `vka_lsfg.c`, `DM_FG_ENGINE=1` | Removed from UI; legacy prefs migrate to `OFF`; C backend retained. |
| **Original Upstream Upscaler UI** | **Hidden from UI** / **Dormant backend** | `GameUpscaler.java`, `DlssTune.java` | Replaced by unified `Graphics` SR UI; backend retained. |
| **Adreno & Turnip Support** | **Hidden from UI on Mali** / **Preserved in source** | `DriverActivity.java`, `vka_dev.c` (`mali_staging==0`) | Driver download list filtered on Mali GPUs; Adreno/Turnip runtime path untouched. |
| **Xbox Button Label Swap** | **Removed from UI** / **Dormant switches** | `DM_XBOX_LABELS` / `DM_PAD_LABELLED` | Replaced by `Button mapping`; switches remain in `Advanced switches`. |
| **`AHardwareBuffer` Zero-Copy / BOTW `Hyrule III` / `M10D` / AA** | **Planned** (Not implemented) | — | Future roadmap only; not present in Community Preview 1. |
