# Current Status

- **Branch**: `m7a-upstream-019-fullstack` (`v0.5-preview-rc1`)
- **M7C Release Stabilization**: **RC1 Built & Installed** (Source/Build/Packaging checks PASSED; extended device Gates F, G, H, K **PENDING**)
  - Upstream integrated: Peanuts Native `0.1.9` (`v0.1.9-1` / `21d82420`) with **87/87** game profiles (`nxGenericHost=true`, dynamic `release-titles.txt` Gradle safeguard).
  - APK: `.mali-dev/artifacts/m7c-v0.5-preview-rc1/MaliPeanutGPT-v0.5-preview-rc1-debug.apk` (`94,758,650` bytes, SHA-256 `E5EE527B4EDBC9B6D0F22AF5BB66050CA7E420F9792A5D458B16BB1A142BBEE1`, installed on `IJKJ6PBY55PZRWWW`).
  - Default Mali policy: FC27 on Mali-G925 defaults to **M6G**; other Mali GPUs/titles default to **FlowState**; **Basic Mali** remains fallback; startup logs `mali-config` + `[vk] mali-effective`.
  - M7B FC27 60 FPS Kick Off baseline (`0100C49025D3E000-20261201-161354.log`): **56.07 FPS avg** (`25.08 FPS 1% low`), **GPU p50/p95 12.58/16.83 ms**, **CPU recording 14.2 ms** (`draws 7.4 ms`, `tex prepare 5.5 ms`), **0 crash / 0 `GROUP_ERROR_FATAL`**.
- **M8A Operation Deep Scan**: **COMPLETED** (`docs/mali-port/M8A_DEEP_SCAN_REPORT.md`)
  - Steady gameplay long frames (`frame >= 1500`): `25–33.33 ms` is `57.2%` (M7B) / `60.5%` (M6G); dominant causes are **GPU-bound (`66.4%`)**, **Replay/CPU-bound (`24.9%`)**, **GuestWait (`8.7%`)**, and **Pipeline-compile (`0.0%`)**.
  - Top-3 M8B targets ranked: (1) `texture prepare` (`5.5 ms/frame`), (2) `draw path` descriptor/VB churn (`7.41 + 4.26 us/draw`), (3) Mali TBDR render-pass/barrier coalescing (`39 passes`, `71 barriers`).
- **Baselines preserved**: `main` (`1bbaa483`), `m7a-recovery-baseline` (`89d89b63`), `m7b-baseline-checkpoint` (`3bd1c640`), `m7b-019-recovered-build` (`de2fa073`), `m7c-baseline-checkpoint` (`de2fa073`).
