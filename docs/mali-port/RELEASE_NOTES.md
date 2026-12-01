# MaliPeanutGPT v0.5 Preview — FullStack (`0.5-preview-rc1`)

## Release Highlights

- **Peanut Native `0.1.9` Foundation**: Integrated upstream `v0.1.9-1` (`21d82420`) with full generic-host multi-game support.
- **Full 87-Game Upstream Profile Database**: Dynamically validated against `peanuts/release-titles.txt` at Gradle build time so release builds cannot accidentally ship single-game assets.
- **Native On-Device Shader Preparation (`nxpack`)**: Eliminates manual PC shader packing; compiles all `7,883/7,883` FC27 shaders (`v-c1eff1d2d8c1`) directly on-device with FUSE `EIO` retry resilience in `Job.java`.
- **Smart Mali Backend Selection & Migration**:
  - Automatically defaults FC27 (`0100C49025D3E000`) on verified Mali-G925 stock to **M6G** (`MALI_STAGING`, `MALI_READBACK_OPT`, `MALI_UPLOAD_OPT`, `MALI_ARCH_OPT`).
  - Uses **FlowState** as safe default for other Mali GPUs/titles, keeps **Basic Mali** as compatibility fallback, and preserves explicit user preferences and 30/60 FPS cap choices.
- **B2T Mirror Guard for Mali Staging**: Guards `vka_tex_b2t_mirror` when `V.mali_staging` is active, preventing `SIGSEGV` on Mali stock drivers while preserving Adreno/Turnip behavior.
- **No Manual `env.txt` Required**: All verified Mali flags and effective configuration logging (`mali-config` + `[vk] mali-effective`) work out of the box.

## Known Limitations

- **Gameplay Micro-Stuttering**: Occasional `25–33.3 ms` frame drops remain in FC27 (`1% low ~25.08 FPS`), targeted for **M8B** optimization following the **M8A Operation Deep Scan** audit.
- **Verification Scope**: FC27 is device-verified on Xiaomi 15T Pro (Dimensity 9400+, Mali-G925 stock); other 86 upstream titles have packaged profiles (`87/87`) but are not individually gameplay-tested on Mali.
- **Pending Extended Gates**: Gates F (2 consecutive matches), G (Manager Mode), H (sustained thermal/power), and K (Prepare pause/resume) remain pending on-device validation on `v0.5-preview-rc1`.

## Artifact Info

- **File**: `.mali-dev/artifacts/m7c-v0.5-preview-rc1/MaliPeanutGPT-v0.5-preview-rc1-debug.apk`
- **Size**: `94,758,650` bytes
- **SHA-256**: `E5EE527B4EDBC9B6D0F22AF5BB66050CA7E420F9792A5D458B16BB1A142BBEE1`
- **Package ID**: `dev.nxnative.peanutmali.m7a.fullstack`
