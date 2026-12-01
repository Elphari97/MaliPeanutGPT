# Current Status

- **Branch**: `m7a-upstream-019-fullstack` (tag `m7b-019-recovered-build`)
- **M7B Performance Recovery & 87-Game Integration**: **PASSED on Xiaomi 15T Pro (Stock Mali-G925)**
  - Upstream integrated: Peanuts Native `0.1.9` (`v0.1.9-1` / `21d82420`) with **87/87** game profiles (`nxGenericHost=true`).
  - APK: `.mali-dev/artifacts/m7b-upstream-019-fullstack/MaliPeanutGPT-M7B-019-87Games-NativePack-debug.apk` (`101,983,335` bytes, SHA-256 `8B1F5A8C9BFCE8C994EC58CF7EE455F70C0E6D03CCA9C8A7185226E312101426`, package `dev.nxnative.peanutmali.m7a.fullstack`).
  - FC27 60 FPS Kick Off (`0100C49025D3E000-20261201-161354.log`, M6G profile, no `env.txt`): **56.07 FPS avg** (`25.08 FPS 1% low`), **GPU p50 12.58 ms**, **CPU recording 14.2 ms** (`draws 7.4 ms`), **0 crash / 0 `GROUP_ERROR_FATAL`**.
  - Known remaining item (same as M6G): occasional frame stuttering during gameplay (queued for **M8 — Operation Deep Scan**).
- **Baselines preserved**: `main` (`1bbaa483`), `m7a-recovery-baseline` (`89d89b63`), `m7b-baseline-checkpoint` (`3bd1c640`).
