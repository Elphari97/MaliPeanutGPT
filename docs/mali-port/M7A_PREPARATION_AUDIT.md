# M7A Game Preparation Audit (Upstream 0.1.9)

**Date**: 2026-12-01  
**Branch**: `m7a-upstream-019-fullstack`

---

## 1. End-to-End 0.1.9 Preparation Pipeline

The preparation pipeline in `m7a-upstream-019-fullstack` is fully synchronized with Peanuts Native `v0.1.9-1` (`21d82420`):

1. **Game Importer (`dm/peanuts/import/`)**:
   - `nx_nca.c`: XCI `secure` partition selection (fixes multi-partition card XCI failures, `#280`), 64-char NCA IDs, truncated container diagnostics (`#488`, `#674`).
   - `nximport.c`: Dynamic title/update/AOC capacity (`j->cap`), NCZ cleanup on failure.
   - `nximport_cli.c`: Portable `ru_maxrss` reporting.
   - Android JNI (`libnximport.so`) compiled into the APK when `-PnxApp=peanuts`.
2. **Desktop Builder (`peanuts/scripts/peanuts_build.py`, `scripts/pack_android.py`)**:
   - Supports `.nsp`, `.xci`, `.nsz`, `.xcz`, `.nup`, and dump folders.
   - `prepare_pc_translator.py` resolves `dm/gfx/tools/dmsh_xlate_bin/dmsh_xlate` or builds from source using `.NET SDK 10.0.114` and verifies against `dm/gfx/tools/dmsh_chain.lock`.
   - `incremental-check.py`, `dm/peanuts/reuse/*` (`rewrite_reuse.py`, `shader_reuse.py`, `split_reuse.py`) enable incremental reuse of rewrites, splits, and shader libraries.
3. **On-Device Preparation & Build Queue (`android/app/src/ondevice/`, `dev/peanuts/build/`)**:
   - `PackService`, `BuildQueue`, `BuildWatch`, `HeatHold` (thermal-aware pause/resume), `ShaderUpgrade`, `FirstImport`, `Reimport`.
   - Keys validation (`KeysCheck`) via `ImporterPort`.
   - **Build-Environment Limitation**: Building the native on-device packer stage (`nxPackStage` containing `libpython3.14.so`, `libnxpack.so`, `libzbicdec.so`, `libcra.so`, `libdmsh_xlate.so`, `libSPIRV-Tools-shared.so`) requires `.NET 10 SDK` + `android/ondevice/build.sh` on Linux/macOS. Because `.NET 10 SDK` is not installed on this Windows host/WSL, the experimental APK was built with `-PnxPackEngine=fake` (simulated on-device packer).
4. **Pack Validation & Runtime Loading (`BuildCheck.java`, `Pack.java`)**:
   - Validates `DMSH_VK_CHAIN` (`c1eff1d2d8c1`), `DMSH_VK_ABI` (`288a138fa7d1`), `NX_DMSH_VK_ABI_COMPAT`, and `shaderInputsOf(game)` before marking a pack `Ready`.
