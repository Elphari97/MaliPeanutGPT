# IC-G19 Remaining Required Tests (Before Closure)

Only essential tests required to close IC-G19 and clear Operation Guardian / Community Preview are listed below, ordered by release-blocking priority.

---

## P0 — FC27 Full-Match Regression Gate (Release Blocker)
- **Target**: EA SPORTS FC 27 (`0100C49025D3E000`) on `0.21.1-icg19-clipemu`.
- **Configuration**: `DM_VK_MALI_CLIP_EMU=0` (default), `DM_VK_TBUF_GW=0` (default), standard FC27 profile (`ASTC=1`, `BCn=GPU`, `Alias=1`, `ZeroFG x2` or Native `60`).
- **Scope**: 1 full Kick Off match (~8–10 minutes).
- **Acceptance Criteria**:
  - `[clip-emu] effective=0` confirmed in log.
  - `0` crashes, `0` `[RED]` regressions, no lighting flicker, FPS/power/thermals within H2B/Fidelity baseline (`~58–60 FPS` native / `119 FPS` ZeroFG).

## P1 — BOTW & Stray Regression Gates (Release Blocker)
- **Targets**:
  1. Zelda BOTW (`01007EF00011E000`): Great Plateau / grassy terrain + `+` menu open/close.
  2. Stray (`010075101EF84000`): Opening/mid-chapter 3D lighting scene (~2–3 minutes).
- **Configuration**: `DM_VK_MALI_CLIP_EMU=0` (default), `DM_VK_TBUF_GW=0` (default), `DM_VK_CLASSIC_RP=1`.
- **Acceptance Criteria**:
  - `[clip-emu] effective=0` confirmed.
  - `0` crashes, no Link feet-sinking (H2A), no Stray/BOTW lighting flicker (H2B/M11D).

## P2 — Demon Slayer 2 Controlled Flicker Isolation (Quality Gate)
- **Target**: Demon Slayer 2 (`0100AD80208A8000`) with `DM_VK_MALI_CLIP_EMU=1`, `BCn=CPU (0)`, `Alias=0`, `ASTC=0` (or `1`), `SR=OFF`.
- **Controlled A/B Pairs** (same gameplay area, explicit visual observation by Project Owner):
  1. **Run A**: `TBUF_GW=0`, `ZeroFG=OFF` (`DM_FPS_LIMIT=60`) — baseline native clip-emu.
  2. **Run B**: `TBUF_GW=0`, `ZeroFG=ON` (`DM_FPS_LIMIT=30`) — isolates `ZeroFG` flicker contribution.
  3. **Run C** *(only if Run A/B are clean)*: `TBUF_GW=1`, `ZeroFG=ON` (`DM_FPS_LIMIT=30`) — confirms `TBUF_GW=1` as flicker trigger.
- **Acceptance Criteria**: Identify whether white-screen flicker reproduces in Run A, Run B, or only Run C.

## P3 — Adreno / Turnip Hardware Check (Optional / Non-Blocking if Hardware Unavailable)
- **Target**: Any Adreno/Turnip device with `shaderClipDistance=1`.
- **Acceptance Criteria**: Verify `[clip-emu] native_clip=1 ... effective=0` even if `DM_VK_MALI_CLIP_EMU=1` is passed. (Already verified by code audit in `vka_dev.c:346-350`; hardware-unavailable otherwise).
