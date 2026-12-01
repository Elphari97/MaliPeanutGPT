# Current Status

- **Branch**: `m7a-upstream-019-fullstack` (clean restart from `89d89b63` / `m7a-recovery-baseline`)
- **M7A Integration Status**: **Gate A PASSED (Genuine `-PnxPackEngine=native` APK built) — Gates B–H PENDING device testing**
  - Upstream integrated: Peanuts Native `0.1.9` (`v0.1.9-1` / `21d82420`)
  - Common ancestor: `719d4f7b` (Peanuts Native `0.1.7`)
  - Environment resolved: `.NET SDK 10.0.114` installed on Windows (`C:\Users\lydan\.dotnet10`) and WSL `Ubuntu-24.04` (`/root/.dotnet10`) + Android NDK `r28b` (`/root/Android/Sdk/ndk/android-ndk-r28b`).
  - Desktop & on-device translators synchronized (`xlate_source = d8620367e2650772`, `tree b7dd533fc98c15bc`).
  - Shader chain: `DMSH_CHAIN f36b2a1bcf19`, `DMSH_VK_CHAIN c1eff1d2d8c1`, `DMSH_VK_ABI 288a138fa7d1`.
  - Genuine Native-Pack APK: `.mali-dev/artifacts/m7a-upstream-019-fullstack/MaliPeanutGPT-M7A-019-NativePack-debug.apk` (`39,713,973` bytes, SHA-256 `FD2724F60D09A143605955AE806EF6B1E18A33F2D3739572DFC086B5B1C92E64`, package `dev.nxnative.peanutmali.m7a.fullstack`, `BuildConfig.NX_PACK_ENGINE = "native"`).
- **Baselines preserved**:
  - `main` (`1bbaa483`) untouched.
  - `m7a-recovery-baseline` (`89d89b63`) untouched.
  - `m7a-019-source-checkpoint` (`4f43f89f`) preserved.
