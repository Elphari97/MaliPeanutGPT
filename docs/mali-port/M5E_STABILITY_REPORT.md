# Milestone 5E — Stability Validation Report

Date: `2026-11-27`  
Branch: `mali-port-dev` (APK: `peanut-mali-gpt-0100C49025D3E000-m5d-clean-ee86deb-debug.apk`, SHA-256: `85980D29B69C64EF55407A12CF1CA4CB77E40BA188BE4A6F4E6C11C368FF646A`)  
Device: Xiaomi 15T Pro (`Mali-G925-Immortalis MC12`, stock driver `v1.r49p1-03bet0`, `DM_VK_MALI_STAGING=1`, `NXHOST_VK_SELFTEST=0`)

## 1. Automated ADB Stability Matrix

| Test | Scope | Crashes | `GROUP_ERROR_FATAL` | Fence Timeouts | OOM | Notes |
|---|---|---|---|---|---|---|
| **10x Cold Startup / Stop-Start** | 10 consecutive `force-stop` + `am start` cycles (`0100C49025D3E000_m5e_test` save) | `0` | `0` | `0` | `0` | Clean startup to `nnMain` / Frostbite init on all 10 runs (`085410`–`085624.log`). |
| **Handheld (`DM_OPMODE=0`) + Pause/Resume** | 35s boot/menu + `KEYCODE_HOME` (5s) + resume (15s) (`085711.log`) | `0` | `0` | `0` | `0` | Reached frame `585` (`whole frame 30.5 ms`, `GPU 18.7 ms`), memory `809 MiB` (`placed 362`, `images 383`, `scratch 64`). Audio underruns dropped from `166` (boot) to `4`. |
| **Docked (`DM_OPMODE=1`) + Pause/Resume** | 35s boot/menu + `KEYCODE_HOME` (5s) + resume (15s) (`085808.log`) | `0` | `0` | `0` | `0` | Reached frame `635` (`whole frame 32.7 ms`, `GPU 20.4 ms`), memory `853 MiB` (`placed 386`, `images 387`, `scratch 80`). |

## 2. Two-Match Gameplay Session (`0100C49025D3E000-20261127-085949.log`)

- **Duration & Frames**: `1157.95 s` (~19.3 minutes), `28,826+` frames (`13,392` log lines), covering **2 matches in a single launch** (Match 1: Nighttime Kick Off + Restart Match; Match 2: Daytime Kick Off full-time).
- **Faults**: `0` crashes, `0` `GROUP_ERROR_FATAL`, `0` fence timeouts, `0` OOM.
- **Memory Trajectory (`[vk] memory:`)**:
  - `placed pools`: `234 MiB` -> `390 MiB` -> `498 MiB` (peak) -> `443 MiB` (steady state; no pool leak across match restart).
  - `scratch`: `48 MiB` (3 blocks) -> `96 MiB` (6 blocks) -> `80 MiB` (5 blocks).
  - `images`: `124 MiB (174)` -> `1608 MiB (2960)` across 2 matches (total tracked `2131 MiB`, well within `11.0 GiB` RAM).
- **Frame Pacing & Audio**:
  - Frame `28,793–28,826`: `whole frame 29.4–38.7 ms`, `GPU 18.3–21.8 ms`, `submit+present 0.0–0.1 ms`.
  - Audio underruns: `0` during steady-state gameplay (`callbacks 4000..180000`), `156` at initial startup, `228` at match-end/transition (`callbacks 182000`).
- **M6A Profiling Signals (`M5B diag` at frame ~28,800)**:
  - `bytes_to_gpu`: `1,000,014.69 MB` (~1.0 TB cumulative); `bytes_from_gpu`: `309,811.74 MB` (~310 GB cumulative).
  - Interval Sync Cache hit rate: `82.5%` (`70.8M` hits / `15.05M` misses / `0` collisions / `29,239` resets / `1,090,322` range invalidations).
  - `gw_syncs`: `1,090,171`; `tex_reup`: `52,957 gw` / `288,151 dirty` / `324 sparse`; `readback_wait`: `3,538` (`10,247.9 ms`).

## 3. Known Visual Issues (Tracked, Not Claimed Resolved)

- **Nighttime Kick Off**: Intermittent brightness flickering ("nháy sáng") still occurs.
- **Daytime Kick Off**: Clean during active gameplay; brief brightness flickering observed during replays/cutscenes.
- **30-minute / 60-minute soak sessions**: Deferred/optional after 19.3-minute 2-match verification; memory and fault stability across 28,826 frames and match restart are verified acceptable for M5E baseline.
