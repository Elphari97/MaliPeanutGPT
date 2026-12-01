# Current Status

- **Branch**: `m7a-upstream-019-fullstack` (clean restart from `89d89b63` / `m7a-recovery-baseline`)
- **M7A Integration Status**: **Gates A, B, C, E PASSED on Xiaomi 15T Pro (Stock Mali-G925) — Gates D, F, G, H PENDING final 2-match/thermal run**
  - Upstream integrated: Peanuts Native `0.1.9` (`v0.1.9-1` / `21d82420`)
  - Shader chain: `DMSH_CHAIN f36b2a1bcf19`, `DMSH_VK_CHAIN c1eff1d2d8c1`, `DMSH_VK_ABI 288a138fa7d1`.
  - On-device FC27 preparation verified: 7,883/7,883 shaders translated on-device into `shaders/v-c1eff1d2d8c1/dmsh_vk.lib` (107 MB).
  - Runtime fixes applied: `Job.read` FUSE `EIO` retry (`Job.java`), `vka_tex_b2t_mirror` `V.mali_staging` guard (`vka_tex.c`).
  - Verified playable FC27 Kick Off (`0100C49025D3E000-20261201-155448.log`: 6,340+ frames, `avg=42.11 fps`, `GPU p50=17.22 ms`, 0 crash, 0 `GROUP_ERROR_FATAL`).
  - Genuine Native-Pack APK (installed on device, no `env.txt` required): `.mali-dev/artifacts/m7a-upstream-019-fullstack/MaliPeanutGPT-M7A-019-NativePack-debug.apk` (`54,598,289` bytes, SHA-256 `F08AC1FA6EAD0020400CCE2825212E374F574AA0A89A04D6194CC105566AF520`, package `dev.nxnative.peanutmali.m7a.fullstack`).
- **Baselines preserved**:
  - `main` (`1bbaa483`) untouched.
  - `m7a-recovery-baseline` (`89d89b63`) untouched.
  - `m7a-019-source-checkpoint` (`4f43f89f`) preserved.
