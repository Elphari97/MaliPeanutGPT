# M11D-1 — BOTW Remaining Rendering Defects & Classic Render Pass Fix

Date: `2026-12-04`  
Branch: `m11-operation-hyrule`  
Base checkpoint: `m11c-gbuf-validated` (`1e1aee2e`)  
Target: Xiaomi 15T Pro (`2506BPN68G`, Dimensity 9400+, ARM Mali-G925-Immortalis MC12, Stock Vulkan `1.3.278` `v1.r49p1-03bet0`, `IJKJ6PBY55PZRWWW`)

## 1. Reproducible Trigger & Symptom

After M11C (`DM_VK_MALI_PASS_DUP_NULL=1`) restored BOTW (`01007EF00011E000`) Shrine & Great Plateau 3D rendering, outdoor gameplay remained normal until Link:
1. Picked up the first **Tree Branch** near the beginning of the Great Plateau,
2. Pressed **`+`** (Pause/Inventory menu), and
3. Backed out to gameplay.

Across **three identical runs** on `0.8-m11c-gbuf` (`mode=dynamic`, `M6G` profile, `DM_VK_MALI_PASS_DUP_NULL=1`), the exact same sequence produced **three different outcomes** (non-deterministic):
- `01007EF00011E000-20261203-224741.log`: intermittent black screen flickering.
- `01007EF00011E000-20261203-224835.log`: normal rendering.
- `01007EF00011E000-20261203-224921.log`: persistent localized **cyan** overexposure on sunlit terrain/rocks/Temple of Time (`red/yellow` overexposure also observed in earlier M11C runs).

## 2. Differential Diagnostics (`DM_VK_NANSCAN`)

- `01007EF00011E000-20261203-224026.log` (`DM_VK_NANSCAN=1`, `DM_VK_NANSCAN_LINES=500`):
  - **Frames `1..1166`**: **0 NaN, 0 Inf**.
  - **First NaN** at `frame 1167 pass 25` (`serial 59653`, `format 0x5` `R16_SFLOAT` `144x81`): `178 NaN` (`d1c4552c9b93c638` / `84a5a96c5a30fc35`).
  - `frame 1173 pass 111` (`serial 60429`, `format 0x3f` `B10G11R11_UFLOAT_PACK32` `8x8` layer 2): `1 NaN` (`2ab186d450f5b32c`).
  - Propagated to `frame 1215` (`serial 25252` `8x8` `cfc85e532ccf8dd2`, 6–8 Inf), `frame 1219` (`serial 60126` `512x288` `8d86a30ea20df71b`, `493 -> 8894 NaN + 375 Inf`), and `frame 1222` (`serial 25251` `64x64` layer 3, `4096 NaN`).
- `01007EF00011E000-20261203-225709.log` (`DM_VK_NANSCAN=2`, `DM_VK_NANSCAN_FROM=850`, `DM_VK_NANSCAN_FS=d1c4552c9b93c638`):
  - Proved all **3 sampled input textures** of `d1c4552c9b93c638` (`144x81` `0x5`, `72x40` `0x5`, `4x4` `0x25`) had **0 NaN/Inf** before `pass 146` on `frame 1224`, yet `pass 75` (`2ab186d450f5b32c` `8x8` layer 3) still emitted `1 NaN` and `pass 146` (`d1c4552c9b93c638` / `84a5a96c5a30fc35` `144x81`) emitted `215 NaN`.
- `224921.log` (`M8B tbdr`): `store_dont_care 0`, ruling out `DM_VK_MALI_TBDR_OPT`.

## 3. Root Cause & Fix

- **Root Cause**: On ARM Mali `r49p1` (`v1.r49p1-03bet0`), Vulkan **Dynamic Rendering (`vkCmdBeginRendering`)** exhibits non-deterministic render-pass / tile state corruption across pause/inventory (`+`) transitions, corrupting small HDR/auto-exposure and cubemap passes (`2ab186d450f5b32c`, `d1c4552c9b93c638`) into NaN/Inf cascades (black flicker, cyan, or red/yellow overexposure). This matches M11R findings in `BOTWRecompAndroid` (`c1a29d9`) and `TOTKDroid` (`23e6966`), both of which default to Classic `VkRenderPass` on Mali `r49p1`.
- **A/B Verification on `0.8-m11c-gbuf`**: Enabling `Classic render passes` (`DM_VK_CLASSIC_RP=1`) in Game Settings resolved the Tree Branch -> `+` -> back-out defect in **3/3 consecutive runs** (`0` cyan, `0` red/yellow, `0` black flicker).
- **Code Change (`dm/gfx/vk_android/vka_draw.c`)**:
  - Updated `vka_classic_rp()` to default to `1` (Classic `VkRenderPass` with imageless `VkFramebuffer`) when `V.driver_id == VK_DRIVER_ID_ARM_PROPRIETARY || V.mali_staging` and `V.imageless` is supported.
  - Preserved explicit `DM_VK_CLASSIC_RP=0/1` override and left Adreno/Turnip (`def = 0`) untouched.

## 4. Candidate Build & Cross-Game Verification (`0.8-m11d-classicrp`)

- **APK**: `MaliPeanutGPT-0.8-m11d-classicrp-debug.apk` (SHA-256 `E7AEE57C1D9983B1D7514B8128A2EFF599E11B46DBCFF7EAE1271777B43AA1A5`, `verify_apk.py PASS`, `153/153` profiles).
- **BOTW (`01007EF00011E000-20261204-101324.log`)**:
  - `mode=classic`, reached `frame 1876 (293.77 s)`, `59.5–59.8 fps`, `0` crashes.
  - Tree Branch -> `+` -> back-out repeated multiple times + outdoor gameplay: **0 cyan, 0 red/yellow, 0 black flicker**.
- **EA SPORTS FC 27 (`0100C49025D3E000-20261204-101622.log`)**:
  - `classic render passes (Mali default)` active automatically with UI toggle OFF and `DM_VK_MALI_PASS_DUP_NULL=0`.
  - Kick Off regression reached `frame 2217 (218.66 s)`, `59.9–60.0 fps` (menu/transition) and `54.2–57.3 fps` (kickoff/gameplay), `M11C dup_diag: passes=0 slots=0 dropped=0`, `0` crashes, visuals clean.
- **Cross-game summary**: See [M11D_CROSS_GAME_BASELINE.md](M11D_CROSS_GAME_BASELINE.md) for Stray (`010075101EF84000`, `30.5–32.4 fps`, `0` color corruption) and Demon Slayer (`0100AD80208A8000`, UE 5.3.2 `1.80`, VRAM/OOM SIGSEGV at frame 558 — deferred to dedicated memory milestone).
