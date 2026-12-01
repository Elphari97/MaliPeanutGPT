# M8A — Operation Deep Scan Report (FC27 on Stock Mali-G925)

- **Target**: EA SPORTS FC 27 (`0100C49025D3E000`, v589824) on Xiaomi 15T Pro (Dimensity 9400+, ARM Mali-G925, stock Vulkan driver)
- **Analyzed Logs**:
  - **M7B (`0.1.9` + M6G profile)**: `.mali-dev/logs/m7b/0100C49025D3E000-20261201-161354.log` (`3,013+` frames, `537` `[longframe]` entries)
  - **M6G Baseline (`v0.4` Preview)**: `.mali-dev/logs/m6g/m6g_1match_60fps_clean.log` (`29,100+` frames, `5,827` `[longframe]` entries)
- **Methodology**: Zero-perturbation telemetry audit using built-in `[nvn] m6g_smooth_win/cum`, `[vk] pace`, `[vk] pace cost`, and `[dm] [longframe]` logs (no extra per-draw instrumentation overhead).

---

## 1. Frame Time Distribution & Long-Frame Classification

### A. Overall Log Summary

| Metric | M6G Baseline (`f28800` cum) | M7B Steady Gameplay (`f3000` win) | M7B Cumulative (`f2700` cum, incl. match load) |
|---|---|---|---|
| **Game FPS Avg** | `56.73` | `56.07` | `49.44` |
| **1% Low / 0.1% Low** | `12.00` / `2.71` | `25.08` / `24.14` | `5.83` / `1.97` |
| **Game p50 / p90 / p95 / p99 (ms)** | `16.55 / 26.24 / 28.38 / 36.28` | `17.07 / 27.49 / 30.85 / 36.90` | `17.03 / 29.01 / 39.18 / 81.53` |
| **Display p50 / p90 / p95 (ms)** | `16.62 / 24.83 / 24.95` | `16.62 / 24.93 / 24.99` | `16.62 / 24.93 / 33.24` |
| **GPU Busy p50 / p95 (ms)** | `12.90 / 15.28` | `12.58 / 16.83` | `—` |

### B. Steady Gameplay (`frame >= 1500`) Long-Frame Buckets

| Bucket (ms) | M7B Count (%) | M6G Count (%) | Interpretation |
|---|---|---|---|
| `16.7 – 20` | `20` (`5.4%`) | `275` (`4.7%`) | Slight frame-budget overshoot |
| `20 – 25` | `103` (`27.9%`) | `1,715` (`29.6%`) | 1.5x vsync / display cadence slip |
| `25 – 33.33` | **`211` (`57.2%`)** | **`3,502` (`60.5%`)** | **Dominant 30 FPS vsync-quantized drop** |
| `33.33 – 50` | `31` (`8.4%`) | `196` (`3.4%`) | Multi-frame CPU/GPU overlap stall |
| `50 – 100` | `1` (`0.3%`) | `68` (`1.2%`) | Rare transition/sync hitch |
| `> 100` | `3` (`0.8%`) | `36` (`0.6%`) | Guest condvar/pthread transition stall |
| **Total (`frame >= 1500`)** | **`369`** | **`5,792`** | |

### C. Dominant Root Causes in Steady Gameplay (`frame >= 1500`)

| Cause | M7B Count (%) | M6G Count (%) | Key Mechanism |
|---|---|---|---|
| **GPU-bound** | **`245` (`66.4%`)** | **`4,515` (`77.9%`)** | GPU busy `p90/p95` (`14.6–16.83 ms`) approaches/exceeds `16.67 ms`, triggering 25–33.33 ms vsync-quantized drops. |
| **Replay / CPU-bound** | **`92` (`24.9%`)** | **`871` (`15.0%`)** | Replay recording takes `13.8–17.4 ms/frame` (50% draws, 39% texture prepare), leaving near-zero CPU headroom for `16.67 ms`. |
| **Guest-wait / sync** | `32` (`8.7%`) | `396` (`6.8%`) | Accounts for `>100 ms` spikes (e.g., M7B `f1992: 343.3 ms`, guest waits `320.9 ms` across `Pthread_` workers; M6G `f17041: 1240.1 ms`). |
| **Pipeline-compile** | **`0` (`0.0%`)** | `3` (`0.05%`) | Precompiled `v-c1eff1d2d8c1` cache (`7,883/7,883` shaders) completely eliminated shader compile stutters in M7B. |

---

## 2. Workload Segmentation (M7B `0100C49025D3E000-20261201-161354.log`)

| Phase | Frame Range | Avg FPS | 1% Low | GPU p50/p90 (ms) | Replay Recording (ms) | Draws / Frame | Dominant Bottleneck |
|---|---|---|---|---|---|---|---|
| **Boot / Menu** | `f0 – f900` | `59.94 – 59.97` | `24.50 – 28.68` | `5.3–6.3 / 7.8–8.2` | `2.5 – 4.0` (`draws 0.6–1.2`, `tex 0.1–0.3`) | `102 – 186` | Locked 60 FPS; minor initial file/acquire waits |
| **Match Load / Cutscene Entry** | `f900 – f1500` | `22.3 – 44.0` | `2.29 – 5.36` | `7.2–21.1 / 23.1–35.5` | `9.3 – 39.4` (`draws 1.8–23.6`, `tex 0.3–6.4`, `other 6.5–12.7`) | `220 – 747` | Burst texture creation/uploads (`f1209: 33 first + 5 re-uploads, 469.4 ms`), GPU `48.5 ms` (`f1264`) |
| **Steady Kick Off Gameplay** | `f1500 – f3013` | `51.2 – 59.4` | `19.71 – 31.26` | `11.8–12.7 / 14.4–15.6` | `13.8 – 17.4` (`draws 7.4–9.5`, `tex 4.8–6.8`) | `430 – 600` | **Dual-edge CPU (`14.2–17.4 ms`) + GPU (`p95 16.83 ms`) saturation** |

---

## 3. Architecture-Aware Deep Breakdown (M7B `f3013` vs M6G `f29012`)

### CPU Recording & Draw Path
- **M7B (`f3013`, 445 draws)**: `recording 14.2 ms` = **`draws 7.4 ms`** (`52.1%`) + **`texture prepare 5.5 ms`** (`38.7%`) + `submission start 0.1 ms` + `commit 0.3 ms` + `other 0.9 ms`.
- **Per-draw breakdown (`16.51 us/draw` in M7B; `18.59 us/draw` in M6G)**:
  - **`sets`: `7.41 us` (`44.9%`)** — dominated by `writes 6.43 us` (`14.7 images 1.83 us`, `driver segments 0.59 us`), `push 0.90 us`, `walk 0.50 us`.
  - **`vertex buffers + dynamic`: `4.26 us` (`25.8%`)** — vertex buffer keeping is only `0–13%` (`DM_VK_VIN_SKIP`), `driver segments` `0%` kept (`69%` bound again).
  - **`images + pass + key`: `3.29 us` (`19.9%`)**.
- **Encoder & Render Passes**: `39 passes/frame`, `71–73 barriers/frame`, `81–82 part submits/frame`, `21 dispatches/frame`, `42–46 copies/clears/frame`. Encoder spends `7.3 ms` on core (`+0.6 ms` core wait).

### Mali-G925 Tile-Based & Memory Characteristics
- **Render Pass / Barrier Churn**: `39` render passes and `71` barriers per frame on a tile-based GPU (Mali-G925) multiplies tile-load/store traffic and TBDR dependency stalls (`GPU p95 16.83 ms`).
- **`texture prepare` (`4.8 – 6.8 ms/frame`)**: Runs every gameplay frame on `vk-replay` (`38.7%` of total recording time), competing directly with `draws` (`7.4–9.5 ms`) to push `replay recording` over the `16.67 ms` frame budget.

---

## 4. Power & Thermal Baseline (Observed & Limits)

- **Driver/Telemetry Observed in Logs**:
  - `[vk] pace`: `thermal 0`, `headroom 0.31 – 0.34` (M7B) / `0.48 – 0.50` (M6G); `ADPF span against 16.7 ms`; CPU cluster frequencies active (`1000–1400 / 1700–1900 / 1900–2400 MHz`).
  - `GPU MHz not readable` on stock non-root Mali driver (`[vk] pace`).
- **ADB Battery Sensor Probe (`IJKJ6PBY55PZRWWW`)**:
  - Idle baseline: `dumpsys battery` -> `temperature: 367` (`36.7°C`), `voltage: 3801 mV`, `level: 37%` (USB charging).
  - Post-~10 min RC1 FC27 session (`0100C49025D3E000-20261201-163657.log`, `30,900+` frames): `temperature: 436` (**`43.6°C`**), `voltage: 3757 mV`, `level: 33%`.
  - **Observed Thermal Drift (RC1 `f15675` -> `f30766`)**:
    - `GPU busy p50/p90`: `12.7 / 14.8 ms` -> **`14.6 / 15.9 ms`** (`+1.9 ms` on GPU p50 as temperature climbed to `43.6°C`).
    - `CPU MHz`: `1300 / 1300 / 1900` -> `1300 / 1300 / 1500 MHz` (big core throttled `-400 MHz`).
    - `ADPF headroom`: `0.28` (menu) -> `0.46` (mid-match) -> **`0.55`** (43.6°C).
    - Steady gameplay FPS: `56.0 fps` -> **`53.3–54.0 fps`** (`5,336` steady longframes: `GPU 3,339`, `Replay 1,294`, `GuestWait 696`).
- **Non-Root Measurement Limits**: Per-rail SoC wattage (`GPU W` vs `CPU W`) and GPU clock (`GPU MHz`) are not exposed to unprivileged user-space on stock Xiaomi 15T Pro.

---

## 5. Top-3 Ranked M8B Optimization Candidates

| Rank | Candidate | Evidence & Measured Cost | Expected Impact | Risk |
|---|---|---|---|---|
| **1** | **Reduce `texture prepare` overhead (`4.8 – 6.8 ms/frame`)** (`vka_tex_prepare` / dirty-check & `gw_sync` fast-path) | Consumes **38.7% of replay CPU time** (`5.5–6.8 ms/frame` in steady Kick Off), pushing total recording to `14.2–17.4 ms`. | `-2.0 to -3.5 ms` CPU/frame; eliminates most `Replay/CPU-bound` long frames (`24.9%` of drops) and stabilizes `60 FPS` pacing. | **Medium** (must preserve `M5D` shadow-memory & `gw_sync` correctness invariants). |
| **2** | **Optimize `draw path` descriptor & VB/dynamic-state churn (`7.4 – 9.5 ms/frame`)** (`sets 7.41 us` + `VB 4.26 us` per draw) | `sets` writes (`6.43 us`, `14.7 images/draw`) + `VB/dynamic` (`4.26 us`, `0–13%` kept, `69%` driver segments rebound) = **70.7% of `16.51 us/draw`**. | `-1.5 to -2.5 ms` CPU/frame across `445–600` draws; lowers big-core MHz (`2400 -> ~1800 MHz`) and power/thermals. | **Low–Medium** (dirty-bit / stamp caching in `vka_draw.c` / descriptor writer). |
| **3** | **Mali TBDR Render-Pass / Barrier & Part-Submit Coalescing (`39 passes`, `71 barriers`, `81 part submits`)** | **66.4% of steady gameplay drops are GPU-bound** (`GPU p95 16.83 ms`), causing `25–33.3 ms` vsync drops (`57.2%` of all long frames). | `-1.0 to -2.0 ms` GPU `p95`, pulling `GPU p95` safely below `15 ms` and cutting `25–33.3 ms` stutter. | **Medium–High** (must preserve render-target/alias barriers and Mali correctness). |
