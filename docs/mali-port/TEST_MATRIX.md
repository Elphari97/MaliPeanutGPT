# Mali-G925 Test Matrix (`0100C49025D3E000` — EA SPORTS FC 27)

| Milestone / Build | Commit | APK | Env Switches | Menu / UI / Skin | Kick Off Gameplay | Status |
|---|---|---|---|---|---|---|
| Baseline (`M1`) | `3d42b0e` | `baseline` | `DM_VK_MALI_STAGING=1` | Blind/black menus & players | Black 3D pitch, `0x250002c2` MMU fault | Superseded |
| `M3` (`milestone3-sync2`) | — | `milestone3-sync2` | `DM_VK_MALI_STAGING=1` | 3D rooms restored; font/skin bugs | Black pitch/players | Superseded |
| `M4B` (`m4b-rt-narrow`) | — | `m4b-rt-narrow` | `DM_VK_MALI_STAGING=1` | Integer RT wrapping fixed | — | Verified |
| `M4C` (`mali-m4c-verified`) | `07c9fa6` | `m4c-verified` | `DM_VK_MALI_STAGING=1`, `DM_VK_PSO_ASYNC=0` | Text, logos, skin, faces, knees PASS | Stalls/flickers at load (`4918.1 ms` part, fence `1065` 2s timeout) | Verified Baseline |
| `M5B` (`m5b-sync-fix`) | `3466ae6` | `m5b-sync-fix` | `DM_VK_MALI_STAGING=1`, `DM_VK_PSO_ASYNC=0` | Menu/Skin PASS | `58.6 GB` `bytes_to_gpu`, `4035.7 ms` f1055 GPU stall | Diagnosed |
| `M5B` (`m5b-interval-cache`) | `ec54222` | `m5b-interval-cache` | `DM_VK_MALI_STAGING=1`, `DM_VK_PSO_ASYNC=0` | Menu/Skin PASS | `bytes_to_gpu` -5.65x, VB -10x, `30 fps` match, f1077 `4646 ms` stall + `11.5 ms` texprep | Verified Baseline |
| `M5C` (`m5c-tex-readback`) | `142a753` | `m5c-tex-readback` | `DM_VK_MALI_STAGING=1`, `DM_VK_PSO_ASYNC=0` | *(Verify on device)* | *(Pending Xiaomi 15T Pro Kick Off test)* | **Ready for Device Test** |
