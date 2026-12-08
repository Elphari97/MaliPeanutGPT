# M7A Game Preparation Audit (Upstream 0.1.9)

**Date**: 2026-12-01  
**Branch**: `m7a-upstream-019-fullstack`

---

## 1. End-to-End 0.1.9 Preparation Pipeline

The preparation pipeline in `m7a-upstream-019-fullstack` is fully synchronized with Peanuts Native `v0.1.9-1` (`21d82420`) and built with the **genuine native packer (`-PnxPackEngine=native`)**:

1. **Game Importer (`dm/peanuts/import/`)**:
   - `nx_nca.c`, `nximport.c`, `nximport_cli.c`, `nximport_jni.c`: XCI `secure` partition selection (`#280`), 64-char NCA IDs, truncated container diagnostics (`#488`, `#674`), dynamic title/update/AOC capacity.
   - Packaged into APK as `lib/arm64-v8a/libnximport.so` (`220,080` bytes).
2. **Desktop Builder (`peanuts/scripts/peanuts_build.py`, `scripts/pack_android.py`)**:
   - `.NET SDK 10.0.114` installed in `<USER_HOME>\.dotnet10` (preserving existing .NET 8/9).
   - `prepare_pc_translator.py` verified `dm/gfx/tools/dmsh_xlate_bin/dmsh_xlate` (`xlate_source = d8620367e2650772`).
3. **On-Device Preparation Stage (`android/ondevice/build.sh` + `dm/peanuts/pack_worker/build.sh`)**:
   - Built in WSL `Ubuntu-24.04` with `.NET SDK 10.0.114` (`/root/.dotnet10`) and Android NDK `r28b` (`/root/Android/Sdk/ndk/android-ndk-r28b`), staged to `<REPO_ROOT>\.mali-dev\ondevice-stage`:
     - `libdmsh_xlate.so` (`4,423,296` bytes, `tree b7dd533fc98c15bc`)
     - `libSPIRV-Tools-shared.so` (`2,752,776` bytes)
     - `libpython3.14.so` (`5,821,368` bytes)
     - `libnxpack.so` (`14,848` bytes)
     - `libzbicdec.so` (`89,072` bytes)
     - `libcra.so` (`4,064` bytes)
     - `assets/pack/python.zip` (`5,655,773` bytes — includes `nxpack_worker`, `_nxaes`, `_nxyaz0`, `capstone`, `lz4`)
     - `assets/pack/tools.zip` (`2,671,050` bytes)
     - `assets/pack/version.txt` (`17` bytes)
4. **Build Queue & Pack Validation (`BuildConfig.NX_PACK_ENGINE = "native"`)**:
   - Verified `PackService`, `BuildQueue`, `BuildWatch`, `HeatHold`, `ShaderUpgrade`, `FirstImport`, `Reimport`, and `KeysCheck` wiring via automated tests.
   - `BuildCheck.java` / `Pack.java` validate `DMSH_VK_CHAIN` (`c1eff1d2d8c1`) and `DMSH_VK_ABI` (`288a138fa7d1`).
