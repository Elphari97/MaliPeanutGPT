# Milestone 6B — `HOST_CACHED` vs `HOST_COHERENT` Benchmark

Date: `2026-11-27`  
APK: `peanut-mali-gpt-0100C49025D3E000-m6b-test-d9c0417-dirty-debug.apk` (`SHA-256: CFD1A5FAA1210B8D51DB83160E689946AF30ADFD80BED3117349D21483AC99CC`)  
Device: Xiaomi 15T Pro (`Mali-G925-Immortalis MC12`, `nonCoherentAtomSize = 64`)

## 1. Microbenchmark (`4 KiB – 64 MiB`, `093234.log`)

| Size | Mode | `cpuW` (GB/s) | `cpuR` (GB/s) | `gpuRB` (GB/s) | `gpuUP` (GB/s) | `fi` (us/call) |
|---|---|---|---|---|---|---|
| **4 KiB** | `HOST_COHERENT` (`type 0`) | `40.45` | `1.86` | `0.01` | `0.02` | `0.0` |
| **4 KiB** | `HOST_CACHED` (`type 1`) | `7.20` | **`4.24` (2.28x)** | `0.02` | `0.02` | `0.1` |
| **64 KiB** | `HOST_COHERENT` (`type 0`) | `13.06` | `1.72` | `0.15` | `0.31` | `0.0` |
| **64 KiB** | `HOST_CACHED` (`type 1`) | **`21.00`** | **`15.91` (9.25x)** | **`0.30` (2.00x)** | `0.24` | `1.0` |
| **1 MiB** | `HOST_COHERENT` (`type 0`) | `27.76` | `2.00` | `1.11` | `3.15` | `0.0` |
| **1 MiB** | `HOST_CACHED` (`type 1`) | `16.89` | **`18.78` (9.39x)** | **`2.95` (2.66x)** | `2.80` | `15.2` |
| **16 MiB** | `HOST_COHERENT` (`type 0`) | `24.56` | `2.94` | `1.27` | `7.31` | `0.0` |
| **16 MiB** | `HOST_CACHED` (`type 1`) | `15.38` | **`17.80` (6.05x)** | **`9.03` (7.11x)** | `8.05` | `223.5` |
| **64 MiB** | `HOST_COHERENT` (`type 0`) | `17.21` | `1.13` | `1.29` | `8.26` | `0.0` |
| **64 MiB** | `HOST_CACHED` (`type 1`) | `13.72` | **`15.29` (13.53x)** | **`10.03` (7.78x)** | `8.66` | `806.4` |

## 2. Automated A/B Game Benchmark (45s EA SPORTS FC 27 Menu/Boot)

| Metric | `DM_VK_MALI_HOST_CACHED=0` (`093318.log`) | `DM_VK_MALI_HOST_CACHED=1` (`093403.log`) |
|---|---|---|
| **Crashes / `GROUP_ERROR_FATAL`** | `0` / `0` | `0` / `0` |
| **Whole Frame (`p50` / `p95` / `p99`)** | `35.10` / `78.80` / `147.60 ms` | `35.85` / **`71.30`** / `161.40 ms` |
| **GPU (`p50` / `p95` / `p99`)** | `17.70` / `23.50` / `95.30 ms` | **`11.20`** / `23.00` / `89.70 ms` |
| **Replay Recording (`p50` / `p95` / `p99`)** | `2.90` / `68.30` / `75.60 ms` | `2.95` / **`28.90`** / `69.60 ms` |
| **`bytes_to_gpu` / `bytes_from_gpu`** | `962.53 MB` / `61.11 MB` | `2957.37 MB` / `82.61 MB` |
| **`M5C texprof` (`gw_sync` / `dirty_scan`)** | `0.2 ms` / `155.7 ms` | `1.6 ms` / `117.4 ms` |
| **Memory (`placed` / `images` / `total`)** | `386` / `387` / `853 MiB` | `390` / `387` / `841 MiB` |
