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

## 2. Device Benchmark Status

- **Code & Build**: Implemented and compiled in `0.6-m8b-diag1`.
- **A/B Benchmark (`Auto` vs `Performance` vs `Balanced` vs `Efficiency` vs thread-aware `pinThreads`)**: **PENDING** on Xiaomi 15T Pro after device cools.
