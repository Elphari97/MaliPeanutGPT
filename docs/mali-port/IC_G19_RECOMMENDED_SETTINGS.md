# IC-G19 Evidence-Based Recommended Settings

Updated after **IC-G19 Final Validation (Gates A–D)** on `0.21.1-icg19-clipemu` (`8ee1d468d0b2`, Xiaomi 15T Pro / Mali-G925 `r49p1`).

## 1. Global Default Policy
- `DM_VK_MALI_CLIP_EMU=0` (**MUST remain `0` by default**; experimental opt-in per-game).
- `DM_VK_TBUF_GW=0` (**MUST remain `0` globally** on Mali via `ADR-007` to preserve Stray/FC27 flicker elimination).

---

## 2. Per-Game Recommendations

### EA SPORTS FC 27 (`0100C49025D3E000`) — Production Baseline (`Gate A PASS`)
- `DM_VK_MALI_CLIP_EMU=0` (default)
- `DM_VK_TBUF_GW=0` (default)
- `DM_FG_ENGINE=0` (**Native 60 FPS** baseline: `57.74 FPS` avg / `59.92 FPS` med, `5.07 W` avg, `35.2–39.8°C`, `1723 MiB`, `0` crashes in 617.4s Kick Off) — optional `ZeroFG x2` (`DM_FG_ENGINE=2`) if 120 Hz output is desired (`119.8 FPS` in `G19-R11`).
- `DM_VK_MALI_BC_DECODE=1` (GPU), `DM_VK_MALI_BC_ALIAS=1`, `DM_VK_MALI_TEX_OUTPUT=1` (`ASTC 4x4`), `DM_RES_SCALE=0.75`, `DM_VK_SR_MODE=1` (`FSR1`, `sharp=0.50`), `DM_VK_MALI_POLICY=perf`.

### The Legend of Zelda: Breath of the Wild (`01007EF00011E000`) — Hyrule/Eclipse Baseline (`Gate B PASS`)
- `DM_VK_MALI_CLIP_EMU=0` (default)
- `DM_VK_TBUF_GW=0` (default)
- `DM_VK_CLASSIC_RP=1` (default on Mali)
- **`DM_VK_MALI_PASS_DUP_NULL=1`** (**Required** in Extra Environment to drop duplicate G-buffer slots; `128,280/128,280` dropped in `G19-GB`).
- `DM_VK_MALI_BC_DECODE=1`, `DM_VK_MALI_BC_ALIAS=1`, `DM_FG_ENGINE=0`, `DM_VK_MALI_POLICY=perf`.

### Stray (`010075101EF84000`) — Eclipse Baseline (`Gate C PASS`)
- `DM_VK_MALI_CLIP_EMU=0` (default)
- `DM_VK_TBUF_GW=0` (default on Mali)
- `DM_VK_CLASSIC_RP=1` (default on Mali)
- `DM_VK_MALI_BC_DECODE=1`, `DM_VK_MALI_BC_ALIAS=1`, `DM_VK_MALI_TEX_OUTPUT=1` (`ASTC 4x4`), `DM_FG_ENGINE=0`, `DM_VK_MALI_POLICY=perf`.
- *Observed (`G19-GC`, 324.3s)*: `29.65 FPS` gameplay avg, `1103 MiB` VRAM, `0` crashes.

### Demon Slayer -Kimetsu no Yaiba- The Hinokami Chronicles 2 (`0100AD80208A8000`) — Experimental Opt-In (`Gate D PASS`)
- **`DM_VK_MALI_CLIP_EMU=1`** (Required to lower `ClipDistance` and prevent stock Mali `libGLES_mali.so` SIGSEGV).
- **`DM_VK_TBUF_GW=1`** (**Required per-game override** in Extra Environment! Gate D3 proved `TBUF_GW=1` eliminates the white-screen flickering observed in D1/D2 with `TBUF_GW=0`).
- `DM_FG_ENGINE=2` (`ZeroFG x2`) + `DM_FPS_LIMIT=30` → `27.6–29.8 FPS` native → `~59–60 FPS` presented (`fg_pace 4/292/4/0` in `G19-GD3`, `0` flicker, `0` crashes).
- `DM_VK_MALI_BC_DECODE=0` (`CPU`), `DM_VK_MALI_BC_ALIAS=0`, `DM_VK_MALI_TEX_OUTPUT=0` (`ASTC OFF` validated in D3; `ASTC=1` + `ZeroFG x2` + `TBUF_GW=1` remains optional/unvalidated together as D4).
- `DM_VK_CLASSIC_RP=1`, `DM_VK_MALI_POLICY=perf`, `DM_VK_MALI_HOST_CACHED=1`.

### Hogwarts Legacy (`0100F7E00C70E000`)
- `DM_VK_MALI_CLIP_EMU=0` (default), preserve existing `launcher.xml` per-game profile (`DM_VK_CLASSIC_RP=0`, `DM_VK_TBUF_GW=1`, `ASTC=1`).

---

## 3. Known Limitations
- `DM_VK_MALI_CLIP_EMU=1` is bounded to static plane 0, single-sample, no GS/TCS/TES, no `CullDistance`, no `EarlyFragmentTests`.
- Nonfinite `NaN` smooth-varying `ClipDistance` values are not discarded on ARM Mali `r49p1`.
- Optional D4 (`ASTC=1` + `ZeroFG x2` + `TBUF_GW=1` on Demon Slayer 2) was not executed separately; `ASTC=0` is the validated D3 configuration.
