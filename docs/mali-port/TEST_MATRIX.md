# Mali-G925 Test Matrix (`0100C49025D3E000` — EA SPORTS FC 27)

| Milestone / Build | Commit | APK | Env Switches | Menu / UI / Skin | Kick Off Gameplay | Status |
|---|---|---|---|---|---|---|
| Baseline (`M1`) | `3d42b0e` | `baseline` | `DM_VK_MALI_STAGING=1` | Blind/black menus & players | Black 3D pitch, `0x250002c2` MMU fault | Superseded |
| `M3` (`milestone3-sync2`) | — | `milestone3-sync2` | `DM_VK_MALI_STAGING=1` | 3D rooms restored; font/skin bugs | Black pitch/players | Superseded |
| `M4B` (`m4b-rt-narrow`) | — | `m4b-rt-narrow` | `DM_VK_MALI_STAGING=1` | Integer RT wrapping fixed | — | Verified |
| `M4C` (`mali-m4c-verified`) | `07c9fa6` | `m4c-verified` | `DM_VK_MALI_STAGING=1`, `DM_VK_PSO_ASYNC=0` | Text, logos, skin, faces, knees PASS | Stalls/flickers at load (`4918.1 ms` part, fence `1065` 2s timeout) | Verified Baseline |
| `M5B` (`m5b-sync-fix`) | `3466ae6` | `m5b-sync-fix` | `DM_VK_MALI_STAGING=1`, `DM_VK_PSO_ASYNC=0` | *(Verify M4C non-regression on device)* | *(Pending Xiaomi 15T Pro test)* | **Ready for Device Test** |
