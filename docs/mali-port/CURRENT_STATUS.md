# Current Status

- **Branch**: `m6f-overdrive` (branched from `28a81d1`, `mali-m6e-verified`)
- **M6F Checkpoint Status**: **IMPLEMENTED & VALIDATED (EXPERIMENTAL, `DM_VK_MALI_ARCH_OPT=0` DEFAULT)** — Mali-only (`V.mali_staging`); Adreno/Turnip untouched.
  - **Attribution (`M6F_ARCHITECTURE_ATTRIBUTION.md`)**: CPU draw recording (`11.20 ms/f`, `71%`) and Adreno-tuned 150-draw mid-pass splits (`51.5` passes/f, `86.3` barriers/f) identified as primary targets on Mali-G925 TBDR+CSF.
  - **Optimization (`M6F_OPTIMIZATION_REPORT.md`)**: `DM_VK_MALI_ARCH_OPT=0/1` (default `0`) disables mid-pass `VKA_CHUNK_PASS_DEFAULT=150` splits (`cp=0`) while preserving pass-boundary `DM_VK_CHUNK=150` pipelining (`vka_exec.c`, `vka_mem.c`, `vka.h`).
  - **Selftest (`selftest_arch2.log`)**: **11/11** Mali selftests **PASS** (`m5d` 5 + `m6b` 2 + `m6c` + `m6d` + `m6e` + `m6f`).
  - **Controlled A/B (`m6f-arch2`, `M6F_BENCHMARK.md`)**: `Passes/frame 47.3 -> 41.8` (`-11.6%`), `Longframes 112.7 -> 102.2 / 1k` (`-9.3%`), `Thermal headroom min 0.23 -> 0.33`, `0` GPU fatal events.
  - **2-Match Extended Validation (`m6f_2match_arch_opt1.log`, `34,265` frames)**: `64,029` mid-pass splits avoided, `0 GROUP_ERROR_FATAL`, `0 MTK_SUPPRESS_DEVICE_LOST`, `0 fence stall`, `0 OOM`, `Thermal Status 0`, `bytes_to_gpu 13.16 MB/f`, `bytes_from_gpu 0.181 MB/f`, `M6D auth` peak `1,702/8,192` (`0` evictions).
- **M6E Checkpoint (`mali-m6e-verified`)**: `28a81d12923389dd0d5c74c09c5573020077fbf7` (`DM_VK_MALI_UPLOAD_OPT=0/1`, default `0`; backup in `D:\MaliPeanutGPT-Backups\M6E-28a81d1\`).
- **Current Baseline Release (`v0.2-FlowState`)**: `D:\MaliPeanutGPT-Releases\MaliPeanutGPT-v0.2-FlowState.apk` (SHA-256: `E7BED779C0D7C24A4E69F3D86829499C683202F7CC6D05B5DE6277F7C5D86516`, commit `c34566961158a3d69b975ed0da35e8338fd18611`, tag `mali-v0.2-flowstate`).
- **Preserved M5E Baseline Release**: `D:\MaliPeanutGPT-Releases\MaliPeanutGPT-v0.1-FirstKickoff.apk` (SHA-256: `85980D29B69C64EF55407A12CF1CA4CB77E40BA188BE4A6F4E6C11C368FF646A`, `mali-m5d-verified` `ee86deb`).
- **Remaining Known Issues (Deferred)**: Manager Mode missing news visuals, suspected temporal auto-exposure/luminance issues, existing lighting and cutscene flicker, startup banner black screen.
