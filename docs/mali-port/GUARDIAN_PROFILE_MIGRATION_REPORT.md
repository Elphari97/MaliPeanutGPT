# Operation Guardian — Profile & Settings Migration Report

- **Date**: `2026-12-07`
- **Install Method**: In-place `adb install -r` from `0.21.1-icg19-clipemu` (`2100100`) to `0.22.0-guardian` (`2200000`) on Xiaomi 15T Pro.

## Verification Results

1. **153/153 Catalog Profiles**:
   - Verified via `python dm/tools/verify_apk.py .mali-dev/artifacts/MaliPeanutGPT-0.22.0-guardian-nativepack-debug.apk --pack-engine native` → `Generic host: True | Profiles: 153/153 | Seeds: 153 | PASS`.
2. **Pre- vs Post-Install `launcher.xml` Preservation**:
   - Backed up `launcher.xml` and `games.xml` to `.mali-dev/diagnostics/guardian/pre_install_backup/`.
   - Post-install `Compare-Object` diff count against `pre_install_backup/launcher.xml`: **`0` differences** (all per-game settings, `env@<id>`, `fg_engine@<id>`, `bcn_decoder@<id>`, `bcn_alias@<id>`, `tex_output@<id>`, `mali_backend@<id>` preserved identically).
3. **Packs & Saves Preservation**:
   - Verified all 5 prepared packs (`010075101EF84000`, `01007EF00011E000`, `0100AD80208A8000`, `0100C49025D3E000`, `0100F7E00C70E000`) and all 5 save directories preserved intact.
4. **Explicit `Extra environment` Override Migration**:
   - `Prefs.tbufGw()`, `Prefs.maliPassDupNull()`, `Prefs.maliClipEmu()`, and `Prefs.texOutput()` read existing `Extra environment` keys (`DM_VK_TBUF_GW`, `DM_VK_MALI_PASS_DUP_NULL`, `DM_VK_MALI_CLIP_EMU`, `DM_VK_MALI_TEX_OUTPUT`) on first access when the new UI key is unset, preserving user overrides without silent overwrites.
