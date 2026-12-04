# Operation Fidelity Phase 1 — Unified Frame Generation Control Plan

- **Date**: `2026-12-04`
- **Branch**: `operation-fidelity-fg`
- **Current Checkpoint**: `b9cfb7aa` (Fixed x2 ZeroFG + live `SidePanel` + `DM_VK_FG_GRID=1` + `fg_pace` telemetry, pending physical Gate C/E confirmation)

---

## 1. Status Classification

| Capability / Mode | Status | Notes |
|---|---|---|
| **ZeroFG Core Engine (`ReallyZero` / `Zero Light` / `Zero Full`)** | **Implemented** | Validated standalone (`F1C`, `3.77–6.59 ms` at `720p`); runtime `x2` (`30->60 FPS`, `4.41–4.58 W`) under active pacing validation |
| **Fixed x2 (`30 -> 60 FPS`)** | **Implemented (Validating)** | Priority 1: `DM_FG_ENGINE=2`, `DM_LSFG_MULT=2`, `DM_VK_FG_GRID=1`, live `SidePanel` controls |
| **LSFG (`vka_framegen.c`, `lsfg/`)** | **Preserved (Unsupported on Mali stock)** | Blocked by `!V.null_desc` (`VK_EXT_robustness2` `nullDescriptor`) + external `Lossless.dll`; remains available on supported drivers |
| **Custom Base / Target (Integer ratios: `20->60`, `30->90`, `30->120`, `60->120`)** | **Deferred (Phase 1.2)** | Requires validating `x3`/`x4` output ring (`Z.out[3]`) and `Base FPS` HLE capability gating |
| **Custom Base / Target (Fractional ratios: `40->60`, `45->60`)** | **Experimental / Deferred (Phase 1.2)** | Requires temporal resampling (`phase = 2/3, 1/3` for `40->60`; `0.75, 0.50, 0.25` for `45->60`) and rate-based HLE limiter support |
| **Base FPS `24` / `25` / `50`** | **Unsupported (Deferred)** | Not currently in `FrameRateCaps.rateBit()` (`15, 20, 30, 40, 45, 60`) or `hle_fpslock.c` |
| **Auto Target (`60 / 90 / 120 / 144 Hz`)** | **Deferred (Phase 1.3)** | Adaptive scheduling after Fixed `x2` and Custom Base/Target are validated |
| **Fixed x3 / x4 (`ZeroFG`)** | **Deferred (Phase 1.4)** | Enabled only after `x2` is stable and validated |
| **Super Resolution (Phase 2) & Operation 4W** | **Deferred** | Out of scope for Phase 1 |

---

## 2. Unified Control Architecture

1. **Engine Axis (`DM_FG_ENGINE`)**:
   - `0`: `OFF (Default)` — native presentation (`vka_fg_frame` returns `0` immediately).
   - `1`: `LSFG` — upstream Lossless Scaling path (preserved; disabled in UI when `!nullDescriptor`).
   - `2`: `ZeroFG (Experimental)` — `vka_zerofg.cpp` (`ReallyZero` / `Zero Light` / `Zero Full`).
2. **Control Mode Axis (`DM_FG_MODE`, planned for Phase 1.2+)**:
   - `0`: `Fixed Multiplier` (`x2` validated first; `x3`/`x4` gated behind validation).
   - `1`: `Auto Target` (`60 / 90 / 120 / 144` capped by active display refresh).
   - `2`: `Custom Base / Target` (independent `Base FPS` + `Target FPS`, gated by `FrameRateCaps` & engine support).
3. **Host Base FPS Enforcement (`DM_FPS_LIMIT` / `hle_fpslock.c`)**:
   - Audit of `FrameRateCaps.java` & `hle_fpslock.c` confirms supported host rate mask bits are `{15, 20, 30, 40, 45, 60}`.
   - `40` and `45` FPS are only enabled for games with rate-based regulators (such as FC27 Frostbite `ForceSimRate` / `MaxSimFps`), never for `60 % target == 0` vsync-divisor games.
   - `24`, `25`, and `50` FPS remain disabled until HLE/host support is explicitly audited and validated.

---

## 3. Fractional Frame Generation Design Notes (`40->60`, `45->60`)

- `zerofg::Interpolator::Interpolate(..., float phase, ...)` accepts any `phase` in `(0, 1)`.
- **Why simple alternating insertion fails**: at `40 -> 60 FPS`, real frames arrive every `25.0 ms` while `60 Hz` presentation slots are `16.67 ms` apart; showing every real frame unchanged produces `25 ms / 8.33 ms` judder.
- **Temporal Resampling Cadence**:
  - **`40 -> 60 FPS` (2:3)**: `A (0ms)` -> `Gen(A,B, 0.667) (16.67ms)` -> `Gen(B,C, 0.333) (33.33ms)` -> `C (50ms)` (`B` is resampled, not shown raw).
  - **`45 -> 60 FPS` (3:4)**: `A (0ms)` -> `Gen(A,B, 0.75) (16.67ms)` -> `Gen(B,C, 0.50) (33.33ms)` -> `Gen(C,D, 0.25) (50.0ms)` -> `D (66.67ms)`.
- **Implementation Gate**: Remains disabled/deferred until **Priority 1 (Fixed x2: 30 -> 60 FPS)** passes Gates C, D, E, F, and G.

---

## 4. Priority Execution Sequence

1. **Priority 1 (Current)**: Stabilize & validate **ZeroFG Fixed x2 (`30 -> 60 FPS`)** on FC27 (Gates C–G), verify `fg_pace` 120 Hz refresh alignment, and record FC27 power/thermal comparison vs native `60 FPS` and `30 FPS`.
2. **Priority 2**: Implement **Custom Base / Target** (integer `20->60`, `30->90`, `30->120`, `60->120` + experimental fractional temporal resampling `40->60`, `45->60` on FC27).
3. **Priority 3**: Implement **Auto Target** adaptive scheduler.
4. **Priority 4**: Enable **Fixed x3 / x4** for ZeroFG.
5. **Priority 5**: Unified UI polish, `STATE.md`/`ROADMAP.md`/`DECISIONS.md` closeout, and final regression gates before `fidelity-fg-validated` tag.
