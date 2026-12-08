# MaliPeanutGPT — Game Compatibility (Community Preview)

Tested on **Xiaomi 15T Pro** (MediaTek Dimensity 9400+, **ARM Mali-G925-Immortalis MC12**, Stock Vulkan `1.3.278` `v1.r49p1-03bet0`, no root, no custom GPU driver).

> **Note**: Recommendations are based on Mali-G925 testing. Results may vary by device, driver, and game. Out of **153** profiles in the catalog, only the titles below have been validated on this build; all others remain **Untested** (see [COMPATIBILITY.md](COMPATIBILITY.md) for the full 153-title catalog).

## Validated Titles (`0.21.x` / Guardian Baseline)

| Game | Title ID | Validated Config Summary | Observed Performance | Status |
|---|---|---|---|---|
| **EA SPORTS FC 27** | `0100C49025D3E000` | `CLIP_EMU=OFF`, `TBUF_GW=OFF`, `Classic RP=ON`, `BCn=GPU`, `Alias=ON`, `ASTC=ON` (`FSR1` optional; `ZeroFG x2` optional) | **57.74 FPS** avg / **59.92 FPS** med native (`617.4s`, `5.07 W`, `0` crashes) | **Validated (`Gate A PASS`)** |
| **The Legend of Zelda: Breath of the Wild** | `01007EF00011E000` | **`Mali G-buffer Recovery=ON` (`DM_VK_MALI_PASS_DUP_NULL=1`)**, `TBUF_GW=OFF`, `CLIP_EMU=OFF`, `Classic RP=ON` | **24.51 FPS** avg native (`369.2s`, `0` crashes, H2A/M11C/M11D clean) | **Validated (`Gate B PASS`)** |
| **Stray** | `010075101EF84000` | `TBUF_GW=OFF`, `CLIP_EMU=OFF`, `Classic RP=ON`, `ASTC=ON` | **29.65 FPS** avg native (`324.3s`, `1103 MiB`, `0` crashes) | **Validated (`Gate C PASS`)** |
| **Demon Slayer: The Hinokami Chronicles 2** | `0100AD80208A8000` | **`ClipDistance Emulation=ON`** (Experimental), **`TBUF_GW=ON`**, `Classic RP=ON`, `ZeroFG x2` (`D3` validated) | **27.6→60.2 FPS** presented (`ZeroFG x2`, `0` flicker, `0` crashes; `~41–48 FPS` native unverified for flicker without FG) | **Experimental Opt-In (`Gate D PASS`)** |
| **Hogwarts Legacy** | `0100F7E00C70E000` | **`Classic RP=OFF`** (Dynamic Rendering), `TBUF_GW=ON`, `ASTC=ON` | **35.69 FPS** native (`62.6 FPS` ZeroFG x2, `40.3s`, `0` crashes) | **Boot & Short Gameplay Verified** |

## Untested Titles & Devices
- Remaining **148** catalog titles: **Untested** on Mali-G925.
- Non-G925 Mali GPUs (G57, G68, G78, G610, G710, G715, G720, etc.) and Mesa PanVK: **Unverified** in Community Preview.
