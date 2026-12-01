# M7A Shader Translator & Shader Update Report

**Date**: 2026-12-01  
**Branch**: `m7a-upstream-019-fullstack`

---

## 1. Version & Chain Synchronization

| Identifier | 0.1.7 Baseline (`719d4f7b`) | 0.1.9 Integrated (`21d82420`) |
|---|---|---|
| `DMSH_CHAIN` (`dmsh_chain.h`) | `cdcf140b1558` | `f36b2a1bcf19` |
| `DMSH_VK_CHAIN` (`dmsh_chain_vk.h`) | `c679ddfbc5db` | `c1eff1d2d8c1` |
| `DMSH_VK_ABI` (`dmsh_chain_vk.h`) | `3d4e8bb1e1e8` | `288a138fa7d1` |
| `Ryujinx.Graphics.Shader.dll` | 852,480 bytes | 854,016 bytes (adds `BindlessElimination.cs`) |
| `dmsh_chain.py --check` | Passed | **Passed** |

---

## 2. Desktop & On-Device Translator Status

- **Source & Lock Files**: `dm/gfx/tools/dmsh_chain.lock`, `dm/gfx/tools/dmsh_xlate_bin/`, `dm/gfx/tools/dmsh_xlate/`, `dm/gfx/tools/dmsh_xlate_android/`, and `dm/third_party/ryujinx/` are 100% synchronized with `v0.1.9-1` (`21d82420`).
- **Desktop Execution Check (`prepare_pc_translator.py`)**:
  - `dmsh_xlate_bin/dmsh_xlate.dll` failed to execute on this Windows host with exit code `2147516566` (`0x80008096` = `FrameworkMissingFailure`) because only `.NET 8.0.15` and `.NET 9.0.16` are installed (no `.NET 10.0` runtime or `.NET 10.0.114 SDK`).
- **On-Device Translator (`libdmsh_xlate.so`)**:
  - `dm/gfx/tools/dmsh_xlate_android/build.sh` requires `.NET 10 SDK` (NativeAOT `linux-bionic-arm64`) + Android NDK. Not built on this host due to missing `.NET 10 SDK`.
- **Shader Update (`vk_android_upgrade.py`)**:
  - Integrated and verified via `peanuts/tests/test_shader_upgrade.py` and `test_shader_reuse.py`.
- **Mali Shader Workarounds**:
  - Runtime SPIR-V patching (`vka_spvpatch.c`, `vka_shader.c`, narrow integer RT format list `vka_fmtlist.h`, subgroup 1-lane handling) is preserved unchanged.
