# M7A Shader Translator & Shader Update Report

**Date**: 2026-12-01  
**Branch**: `m7a-upstream-019-fullstack`

---

## 1. Version & Chain Synchronization

| Identifier | 0.1.7 Baseline (`719d4f7b`) | 0.1.9 Integrated (`21d82420`) | Verified In |
|---|---|---|---|
| `DMSH_CHAIN` | `cdcf140b1558` | `f36b2a1bcf19` | `dm/gfx/nvn/dmsh_chain.h` & `BuildConfig.java` |
| `DMSH_VK_CHAIN` | `c679ddfbc5db` | `c1eff1d2d8c1` | `dm/gfx/nvn/dmsh_chain_vk.h` & `BuildConfig.java` |
| `DMSH_VK_ABI` | `3d4e8bb1e1e8` | `288a138fa7d1` | `dm/gfx/nvn/dmsh_chain_vk.h` & `BuildConfig.java` |
| `xlate_source` | — | `d8620367e2650772` | `dmsh_chain.lock`, `dmsh_xlate.dll --source-sha`, `BuildConfig.java` |
| `Ryujinx.Graphics.Shader.dll` | 852,480 bytes | 854,016 bytes (`8a904d81756f9958`) | `dm/gfx/tools/dmsh_xlate_bin/` |

---

## 2. Desktop & On-Device Translator Verification

- **Desktop Translator (`prepare_pc_translator.py`)**:
  - `.NET SDK 10.0.114` installed in `<USER_HOME>\.dotnet10` (resolving previous `FrameworkMissingFailure`).
  - `prepare_pc_translator.py` verified all 3 locked DLL fingerprints (`dmsh_xlate.dll`, `Ryujinx.Graphics.Shader.dll`, `Ryujinx.Common.dll`) and `xlate_source = d8620367e2650772`.
- **On-Device Translator (`libdmsh_xlate.so`)**:
  - Built in WSL `Ubuntu-24.04` using `.NET SDK 10.0.114` NativeAOT (`linux-bionic-arm64`) + Android NDK `r28b`.
  - Verified ELF64 AArch64 (`libc.so`, `libdl.so`, `libm.so` only) and `xlate_tree.py --check-lib` (`tree b7dd533fc98c15bc`) both standalone and during Gradle `:nxPackXlateCheck`.
  - `libSPIRV-Tools-shared.so` (`vulkan-sdk-1.4.363.0`) built and packaged for on-device SPIR-V validation.
- **Mali Shader Workarounds**:
  - Runtime SPIR-V patching (`vka_spvpatch.c`, `vka_shader.c`, `vka_fmtlist.h`, subgroup 1-lane handling) preserved unchanged.
