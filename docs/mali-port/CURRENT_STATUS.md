# Current Status

- **Branch**: `m7a-upstream-019-fullstack` (clean restart from `89d89b63` / `m7a-recovery-baseline`)
- **M7A Integration Status**: **Source & Build Integrated (Gate A Passed with `-PnxPackEngine=fake` limitation) — Gates B–H PENDING device testing**
  - Upstream integrated: Peanuts Native `0.1.9` (`v0.1.9-1` / `21d82420`)
  - Common ancestor: `719d4f7b` (Peanuts Native `0.1.7`)
  - Failed `m7a-upstream-019` branch changes were NOT reused or cherry-picked.
  - Shader chain: `DMSH_CHAIN f36b2a1bcf19`, `DMSH_VK_CHAIN c1eff1d2d8c1`, `DMSH_VK_ABI 288a138fa7d1` (breaking change vs 0.1.7 — FC27 shader rebuild required).
  - APK: `.mali-dev/artifacts/m7a-upstream-019-fullstack/MaliPeanutGPT-M7A-019-FullStack-debug.apk` (`18,226,139` bytes, SHA-256 `9D6F48993B276C7E75E6E1CDA25D8FE2AA5C891C093372607184BFF6ECCE48AB`, package `dev.nxnative.peanutmali.m7a.fullstack`).
  - Automated tests: 177 tests in Peanuts/Android suites passed (`OK (skipped=26)`).
  - **Environment limitation**: `.NET 10.0.114 SDK` / `.NET 10` runtime is not installed on this Windows/WSL host, so `dmsh_xlate_bin/dmsh_xlate.dll` cannot run locally and `nxPackStage` (`libdmsh_xlate.so`) could not be built (APK built with `-PnxPackEngine=fake`).
- **Baselines preserved**:
  - `main` (`1bbaa483`) untouched.
  - `m7a-recovery-baseline` (`89d89b63`) untouched.
  - `mali-m6g-verified` (`e97d8bfa`) untouched.
