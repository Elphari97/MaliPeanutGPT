# MaliPeanutGPT — Game Compatibility (Community Preview 1)

> **Important**: The presence of **153 game profiles** in the catalog does **not** mean that all 153 games are playable. Only the titles listed below have been physically tested on **Xiaomi 15T Pro** (MediaTek Dimensity 9400+, **ARM Immortalis-G925 MC12**, ARM stock Vulkan `1.3.278` `v1.r49p1-03bet0`, no root, no custom driver). All remaining **148 titles** are **Untested**.
>
> Performance figures below are **historical reference measurements** from controlled validation gates (`IC-G19` / `Guardian`), **not** guaranteed performance on all devices, scenes, or future builds.

---

## Status Legend

- **Validated on Current Release / Baseline**: Verified through structured IC-G19 / Guardian gates and confirmed on `0.22.0-guardian` / `0.22.0-community-preview.1`.
- **Previously Tested (Boot / Short Gameplay)**: Verified in short smoke runs; longer gameplay or specific edge cases remain unverified.
- **Experimental**: Requires opt-in experimental Mali compatibility toggles (`ClipDistance Emulation`, etc.) with documented scope limits.
- **Known Issues**: Playable or bootable with documented visual, performance, or configuration constraints.
- **Untested**: Profile exists in catalog ([COMPATIBILITY.md](COMPATIBILITY.md)); never tested on MaliPeanutGPT.

---

## Validated & Reference Titles

### 1. EA SPORTS FC 27 (`0100C49025D3E000`)
- **Status**: **Validated (`Gate A PASS`)** — Native 60 FPS target
- **Reference Measurement (`IC-G19 Gate A`, `617.4s` full match)**:
  - **Average FPS**: **57.74 FPS** (median **59.92 FPS**)
  - **Average Power**: **5.07 W** (at **0.75x** resolution scale)
  - **Crashes**: `0`
- **Validated Configuration**:
  - Driver: ARM Stock `r49p1`
  - FPS Cap: `60`
  - Frame Generation: Optional (`OFF` in Gate A reference)
  - Texel Buffer GPU Writeback (`DM_VK_TBUF_GW`): **OFF**
  - Classic Render Passes (`DM_VK_CLASSIC_RP`): **ON**
  - BCn Decoder: **GPU** | BCn Alias: **ON** | ASTC Compression: **ON**

### 2. The Legend of Zelda: Breath of the Wild (`01007EF00011E000`)
- **Status**: **Validated (`Gate B PASS`)** — Playable with G-buffer Recovery (further optimization planned in Operation Hyrule III)
- **Reference Measurement (`IC-G19 Gate B`, `369.2s` gameplay)**:
  - **Average FPS**: **24.51 FPS** native (`0` crashes; `128,280/128,280` duplicate G-buffer slots deduplicated; `H2A` terrain writeback active)
- **Validated Configuration**:
  - Driver: ARM Stock `r49p1`
  - Frame Generation: `OFF`
  - Classic Render Passes (`DM_VK_CLASSIC_RP`): **ON** (avoids Mali `r49p1` Dynamic Rendering NaN/exposure flicker)
  - G-buffer Recovery (`DM_VK_MALI_PASS_DUP_NULL`): **ON** *(required for character/terrain G-buffer textures)*
  - Texel Buffer GPU Writeback (`DM_VK_TBUF_GW`): **OFF**

### 3. Stray (`010075101EF84000`)
- **Status**: **Validated (`Gate C PASS`)** — Playable
- **Reference Measurement (`IC-G19 Gate C`, `324.3s` gameplay)**:
  - **Average FPS**: **29.65 FPS** native (`1103 MiB` peak, `0` crashes)
- **Validated Configuration**:
  - Driver: ARM Stock `r49p1`
  - Frame Generation: `OFF`
  - Texel Buffer GPU Writeback (`DM_VK_TBUF_GW`): **OFF** (eliminates lighting flicker)
  - Classic Render Passes (`DM_VK_CLASSIC_RP`): **ON**
  - ASTC Compression (`DM_VK_MALI_TEX_OUTPUT`): **ON**
- **Remaining Limitations**: Occasional minor shader/scene stutter on uncached areas; long-session thermal behavior depends on ambient conditions.

### 4. Demon Slayer: The Hinokami Chronicles 2 (`0100AD80208A8000`)
- **Status**: **Experimental (`Gate D3 PASS`)** — Opt-in ClipDistance Emulation
- **Reference Measurement (`IC-G19 Gate D3`)**:
  - **Native FPS**: **~27.6 FPS** | **Presented FPS (ZeroFG x2)**: **~60.2 FPS** *(generated frames are interpolated, not native simulation frames)*
  - **PSOs**: `256/256` compiled cleanly (`0` crashes, `0` flicker in D3)
- **Validated Configuration (`D3`)**:
  - Driver: ARM Stock `r49p1`
  - ClipDistance Emulation (`DM_VK_MALI_CLIP_EMU`): **ON** *(required on Mali stock drivers lacking native `ClipDistance`)*
  - Texel Buffer GPU Writeback (`DM_VK_TBUF_GW`): **ON** *(eliminates white-screen flickering in D3)*
  - Classic Render Passes (`DM_VK_CLASSIC_RP`): **ON**
  - Frame Generation: **ZeroFG x2**
- **Important Caveat**: Do **not** assume universal flicker elimination across untested combinations (e.g., `FG=OFF + TBUF_GW=ON` or `ASTC=ON + ZeroFG x2 + TBUF_GW=ON` were not separately validated in D3).

### 5. Hogwarts Legacy (`0100F7E00C70E000`)
- **Status**: **Previously Tested / Known Historical Issue Mitigated**
- **Reference Measurement**:
  - Boot & short gameplay verified (~**35.69 FPS** native / **62.6 FPS** with ZeroFG x2 over `40.3s`, `0` crashes with `Classic Render Pass OFF`).
  - **Guardian Reverse Validation**: Identified and fixed a settings precedence bug where stale `DM_VK_CLASSIC_RP=0` in `Extra environment` could silently override the UI toggle. `Prefs.classicPasses()` now clears conflicting `Extra environment` keys so the UI toggle and effective backend state always match.
- **Recommended Configuration**:
  - Classic Render Passes (`DM_VK_CLASSIC_RP`): **OFF (Dynamic Rendering)**
- **Historical Issue**: `Classic Render Pass = ON` previously caused a reproducible `SIGSEGV (11)` at `libGLES_mali.so+0x92ca30` (`fault addr 0x10`) on builds `0.9`, `0.11`, and `0.20`. Dynamic Rendering (`Classic RP = OFF`) is therefore recommended.

---

## Untested Titles & Hardware

- **Remaining 148 Catalog Titles**: **Untested** on MaliPeanutGPT. See [COMPATIBILITY.md](COMPATIBILITY.md) for Title IDs and supported versions.
- **Other Mali GPUs (`G57`, `G68`, `G78`, `G610`, `G710`, `G715`, `G720`, etc.) & Custom PanVK Drivers**: **Untested / Unverified** in Community Preview 1.
