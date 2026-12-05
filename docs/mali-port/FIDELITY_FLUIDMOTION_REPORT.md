# Operation Fidelity: FluidMotion — Implementation Report

- **Date**: `2026-12-05`
- **Branch**: `operation-fidelity-fluidmotion` (branched from `fidelity-fg-x2-validated` `28ba2331`)
- **Latest Source Commit**: `c7f68e26` (on top of `9b31d267` and `cf348e7b`)
- **Candidate APK**: `MaliPeanutGPT-0.9-fidelity-fluidmotion-debug.apk`
  - **Size**: `131,418,050` bytes
  - **SHA-256**: `82021BB4D775EA41CF92D62C6867EA6334E8EB72E50D22A8750E7D490942EC8B`
  - **`verify_apk.py`**: `PASS` (`153/153` profiles, `Generic host: True`)
- **Protected Baselines Preserved**:
  - `m10c-validated` (`5e7e5dc6`)
  - `fidelity-fg-x2-validated` (`28ba2331`, `MaliPeanutGPT-0.9-fidelity-zerofg-debug.apk`)

---

## 1. Completed FluidMotion Stages

### FM-A — Motion Quality and Latency Audit (`cf348e7b`)
- Audited `ReallyZero` (`df_context.cc`), `Zero Light` / `Zero Full` (`rc7_context.cc`), `vka_present.c`, `vka_framegen.c`, and `hle_fpslock.c`.
- Documented root causes of perceived micro-warp at `30->60` (`33.3 ms` displacement of small objects like the football vs `1/4`-res `DenseFlow` base, `ReallyZero` fallback on fast pans, and `1` real-frame algorithmic lookahead).
- Identified the avoidable `A2B10G10R10 -> RGBA8` internal ZeroFG output blit.
- Classified guest motion vectors from FC27 Frostbite as **Not currently feasible / Game-specific** at the NVN replay layer.
- Deliverable: [FM_A_MOTION_LATENCY_AUDIT.md](FM_A_MOTION_LATENCY_AUDIT.md).

### FM-B — Custom Base / Target & Fractional Temporal Resampling (`9b31d267`, `c7f68e26`)
- **Real FPS Regulation**: Unified `DM_FPS_TARGET=60` + `DM_FPS_LIMIT=<base>` emission for Custom Base FPS (`20, 30, 40, 45, 50, 60`) in `GameActivity.java` and live `Native.fpsLimitSet(base)` in `SidePanel.java`, preserving simulation speed (`ForceSimRate 30, MaxSimFps 30 -> 60`).
- **Timestamp-Driven Fractional Resampling (`vka_framegen.c`)**:
  - Replaced naive frame-duplication assumptions with continuous phase calculation `ph = (next_out_t - last_real_t) / dt` against `out_period` snapped to the active panel refresh grid (`120.34–120.43 Hz`).
  - Added `vka_fg_should_present_real()` and `vka_fps_note_rendered()` (`vka.h`, `vka_fps.c`, `vka_present.c`) so intermediate real frames that are resampled into generated phases (e.g., `gen(0.75)` and `gen(0.50)` in `45->60`) can skip raw presentation while still accurately reporting `real_fps` and ticking `dm_guest_frame_tick()`.
  - Preserved the Fixed x2 fast path (`fg_mode == 0 && mult == 2 && target == 0`) with zero behavioral regression.
  - Bumped ZeroFG `ci.frame_context_count` from `3` to `6` (`vka_zerofg.cpp`) to support multi-phase fractional frames safely.

### FM-E — Direct `A2B10G10R10` Output Optimization (`9b31d267`)
- Allocated `Z.out[VKA_FG_MAX]` as `VK_FORMAT_A2B10G10R10_UNORM_PACK32` (`out_fmt=64`, with `DM_ZEROFG_RGBA8_OUT=1` fallback) in `vka_framegen.c`.
- Eliminated ZeroFG's internal full-res `A2B10G10R10 -> RGBA8` output blit pass.
- **Measured impact on Mali-G925 (`720p`, `Zero Full`)**: `fg_gpu` dropped from `5.47–7.74 ms` (`fidelity-fg-x2-validated`) to **`4.01–5.64 ms`** (`4.11–4.24 ms` steady-state at `42–43 real FPS`).

### FM-G — Unified Capability-Aware FG UI & Live Quick Panel (`9b31d267`, `c7f68e26`)
- Added unified configuration in `Prefs.java`, `GameSettings.java`, `GameActivity.java`, `Native.java`, `nxlaunch.c`, and `vk_android.h` (`nxhost_framegen_set3`):
  - **FG Engine**: `OFF`, `LSFG`, `ZeroFG`
  - **Generation Mode**: `Fixed Multiplier`, `Auto Target`, `Custom Base / Target`
  - **Base FPS Limit**: `Auto`, `20`, `30`, `40`, `45`, `50`, `60`
  - **Target FPS**: `60`, `90`, `120`, `144` (gated by `Prefs.displayMaxHz(a)`)
  - **ZeroFG Quality**: `ReallyZero (Fast)`, `Zero Light`, `Zero Full`
- Added live in-match `SidePanel.java` quick presets (`Fixed x2 (30→60)`, `Custom 40→60`, `Custom 45→60`, `Custom 50→60`, `Auto Target 60`) with `Prefs.fgBaseFpsIdx` / `Prefs.fgTargetIdx` persistence and `Auto Target 60` GPU budget guard (`vka_framegen.c`).

---

## 2. Stages Not Yet Executed / Deferred

- **FM-F (`Zero Adaptive`)**: Dynamic `Zero Full -> Zero Light -> ReallyZero` switching under GPU pressure not yet implemented.
- **FM-H (`Fixed x3 / x4`, `90/120/144 FPS` Targets)**: UI scaffolding exists, but `x3`/`x4` and `>60 FPS` targets are not yet validated on device.
- **Controlled Standalone Isolation Benchmarks & Endurance**: Only interactive mixed-mode FC27 validation runs were executed (no isolated 3-min single-mode power runs per `40->60` / `45->60` / `50->60`, no 2-full-match endurance run, and no FluidMotion-branch Stray/BOTW re-run).
