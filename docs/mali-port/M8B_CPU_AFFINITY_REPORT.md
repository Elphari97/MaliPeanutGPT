# M8B-0C CPU Affinity & Core Selection Report

## 1. Runtime Topology & Affinity Implementation (`nxlaunch.c`, `Native.java`, `CpuAffinity.java`, `GameSettings.java`)

- **No Hardcoded Topology**:
  - `Native.cpuTopology()` (`nxlaunch.c`) queries `sysconf(_SC_NPROCESSORS_CONF)`, `sched_getaffinity(0, ...)` (for Android `cpuset` / allowed mask), and `/sys/devices/system/cpu/cpu<i>/cpufreq/cpuinfo_max_freq` at runtime.
  - `CpuAffinity.java` dynamically builds core lists and frequency tiers from the detected `Topology` without assuming fixed logical CPU IDs (such as 1×X925 + 3×X4 + 4×A720).
- **Per-Game Settings (`GameSettings.java`)**:
  - Default for all games remains **`Auto`** (Android default scheduling).
  - Experimental presets (`Performance`, `Balanced`, `Efficiency`) are computed dynamically from detected frequency tiers and intersected with `allowedMask`.
  - `Custom cores...` displays each detected CPU and its max frequency (e.g., `CPU 7 · 3.63 GHz`), prevents saving an empty mask, and blocks selecting `cpuset`-restricted cores.
- **Graceful Fallback & Logging**:
  - `Native.applyAffinityMask(mask)` applies `sched_setaffinity()` to `vk-replay`, `vk-enc`, and guest (`0x...`) threads in `/proc/self/task`.
  - If `sched_setaffinity` fails (`rc < 0`), `CpuAffinity.applyAtRuntime()` logs `requested`, `allowed`, `result=err(...)`, `fallback=Auto` and restores `allowedMask` (`applyAffinityMask(0L)`).

## 2. Observed Device Topology (Xiaomi 15T Pro, Dimensity 9400+)

- Probed via `/sys/devices/system/cpu/cpu[0-7]/cpufreq/cpuinfo_max_freq`:
  - `cpu0..3`: `2,400,000 kHz` (`2.40 GHz`, 4 efficiency cores)
  - `cpu4..6`: `3,300,000 kHz` (`3.30 GHz`, 3 performance cores)
  - `cpu7`: `3,730,000 kHz` (`3.73 GHz`, 1 prime core)
- **Resolved Dynamic Presets on Xiaomi 15T Pro**:
  - `Performance`: `cpu4..7` (`0xF0`, 4 cores)
  - `Balanced` / `Efficiency`: `cpu0..6` (`0x7F`, 7 cores, excluding `3.73 GHz` prime)
  - `Custom`: any non-empty subset of allowed logical CPUs.

## 3. Device Benchmark Status (`0.6-m8b-2b`, Native `1.0x`, Unplugged)

| Mode | Samples (`>=45 FPS`) | Avg FPS | 1% Low FPS | GPU p50 / p95 (ms) | Gameplay Power | Energy / Frame | Battery Temp | Crashes |
|---|---|---|---|---|---|---|---|---|
| **`Auto`** | `232 / 270` | `59.10` | `47.3` | `12.44 / 14.10` | `6.57 W` | `111.2 mJ` | `34.1 -> 38.4°C` | `0` |
| **`Balanced`** (`cpu0..6`) | `226 / 260` | **`59.33`** | **`48.5`** | `12.54 / 14.29` | **`6.08 W`** (`-0.49 W`) | **`102.4 mJ`** (`-7.9%`) | `35.0 -> 38.7°C` | `0` |

- **Finding**: Excluding the 3.73 GHz prime core (`Balanced`, `cpu0..6`) reduced native `1.0x` gameplay power by **`0.49 W`** (`-7.5%`) and energy per frame by **`7.9%`** while improving both average FPS (`+0.23`) and 1% low (`+1.2`).
- **`Efficiency` / `Performance` / `Custom` A/B**: Pending optional user capture.
