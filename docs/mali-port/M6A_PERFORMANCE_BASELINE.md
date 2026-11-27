# Milestone 6A — Performance Baseline

Date: `2026-11-27`  
Baseline: `d9c0417` (`mali-m5e-verified`), Xiaomi 15T Pro (`Mali-G925-Immortalis MC12`, `DM_VK_MALI_STAGING=1`)  
Sources: `0100C49025D3E000-20261127-085949.log` (28,826 frames, 1157.95 s, 2 matches), `085711.log` (Handheld), `085808.log` (Docked).

## 1. Counter Accuracy & Traffic vs Resident Memory

- `bytes_to_gpu` and `bytes_from_gpu` in `vka_mem.c` (`mali_sync_dir()`) count exact `memcpy` bytes transferred between guest RAM and `s.mali_mapped` shadow buffers. They represent **cumulative copy traffic** over time, **not** resident Vulkan memory.
- At session end (frame `28,826`, `1157.95 s`):
  - **Cumulative CPU<->Shadow traffic**: `bytes_to_gpu = 1,000,014.69 MB` (`~34.7 MB/frame` avg), `bytes_from_gpu = 309,811.74 MB` (`~10.75 MB/frame` avg) — **`~1.13 GB/s` sustained** across uncached `HOST_COHERENT` memory (`memoryType 0: 0x7`).
  - **Resident Vulkan memory**: `2,131 MiB` total (`placed pools 443 MiB`, `images 1,608 MiB` across `2,960` images, `scratch 80 MiB`).

## 2. Phase-by-Phase Breakdown (`085949.log`)

| Phase | Frame Range | `to_gpu` (MB/f) | `from_gpu` (MB/f) | Interval Cache Hit % | `readback_wait` | `gw_reup` | `dirty_reup` |
|---|---|---|---|---|---|---|---|
| **Menu / Boot** | `f0–f600` | `6.01` | `0.14` | `3.8%` | `0.0 ms` | `0` | `583` |
| **Match 1 Loading** | `f600–f1200` | `20.04` | `6.09` | `71.5%` | `4,381.2 ms` | `462` | `2,724` |
| **Nighttime Match 1** | `f1200–f8700` | `38.95` | `10.83` | `83.0%` | `0.0 ms` | `15,493` | `112,736` |
| **Restart / Menu** | `f8700–f10500` | `11.56` | `3.45` | `51.1%` | `5,816.9 ms` | `299` | `2,144` |
| **Daytime Match 2** | `f13500–f28800` | `36.48` | `12.00` | `83.4%` | `0.0 ms` | `30,585` | `142,225` |

- **Replay & Cutscenes**: Included within the match intervals above (`Night-Match1` / `Day-Match2`); `readback_wait` remained `0.0 ms` throughout both matches.

## 3. Handheld vs Docked (`085711.log` vs `085808.log`, Menu/Boot)

| Mode | Logged `[longframe]` | `whole frame` p50 | `GPU` p50 | `replay recording` p50 | `to_gpu` | `from_gpu` |
|---|---|---|---|---|---|---|
| **Handheld (`DM_OPMODE=0`)** | `48` | `35.0 ms` | `12.5 ms` | `2.2 ms` | `968.39 MB` | `61.08 MB` |
| **Docked (`DM_OPMODE=1`)** | `47` | `34.1 ms` | `15.4 ms` (`+23%`) | `2.7 ms` | `961.42 MB` | `61.08 MB` |

## 4. Frame Pacing & Limiting Factor (`085949.log`, 9,859 `[longframe]` samples)

- `whole frame`: **p50 = `53.9 ms`**, **p95 = `65.4 ms`** (guest target: `ForceSimRate 30` -> `33.3 ms`).
- `GPU`: **p50 = `20.5 ms`**, **p95 = `37.4 ms`**.
- `replay recording`: **p50 = `10.1 ms`** (spiking to `32–58.6 ms` during heavy `vka_tex_prepare()` frames); `encoder wait p50 = 0.0 ms`, `fence wait p50 = 0.0 ms`.
- **Limiting Factor**:
  - **Steady-state match**: Primarily **CPU replay + Copy Mode synchronization overhead** (`36.5–39.0 MB/f` `to_gpu`, `10.8–12.0 MB/f` `from_gpu` on uncached `HOST_COHERENT`, plus `vka_tex_prepare()` `110.3 s` cumulative across `29,100` prepares), with **GPU `p95` (`37.4 ms`)** as secondary limit on heavy scenes.
  - **Match loading / restart**: **Synchronous `copy_bt` BCn `readback_wait` (`10.25 s` total)** and guest asset streaming/page faults.
