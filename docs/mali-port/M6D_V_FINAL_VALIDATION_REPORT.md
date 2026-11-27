# Milestone M6D-V — Final Gameplay Verification & Fault Discrimination Report

- **Branch**: `mali-port-dev`
- **Verified Commit**: `2404689bbef8ffbbe84b1c64884243838132b746` (`2404689`), tag `mali-m6d-verified`
- **Clean Candidate APK**: [peanut-mali-gpt-0100C49025D3E000-m6d-v-clean-2404689-debug.apk](../../.mali-dev/artifacts/peanut-mali-gpt-0100C49025D3E000-m6d-v-clean-2404689-debug.apk)
- **APK SHA-256**: `CF47F2E92B29B5B2DAAD2DE61831A3FEAE6305AB93F430FB0DD5750E40FF8199`
- **Target Device**: Xiaomi 15T Pro (`Xiaomi 2506BPN68G`, Android 17 / SDK 37, `Mali-G925-Immortalis MC12`, driver `v1.r49p1-03bet0.4505ac1771886c7c25f13653ad4cdff7`, `driverID = 9`, `driverVersion = 0xc401000`, Vulkan `1.3.278`, stock system driver)
- **Compiled Defaults**: `DM_VK_MALI_READBACK_OPT=0`, `DM_VK_MALI_ROBUST_ACCESS=0` (unchanged pending explicit release approval)
- **Verdict**: **VERIFIED (PASS)** — Gates A, B, and C all passed across `113,333` total frames (`6` complete FC 27 matches) with `0` `GROUP_ERROR_FATAL` events.

---

## 1. Fault Discrimination Summary

See [M6D_V_EXTERNAL_RESEARCH.md](M6D_V_EXTERNAL_RESEARCH.md) for kernel/driver decoding and ARM errata analysis:
- **`sideband(...)` / `status(...)`**: Confirmed via `mali_kbase_csf.c` (`fatal_group.sideband = fault->addr`, `fatal_group.status = fault->status`) that `sideband` is a host GPU virtual address and `0xC2` / `0xC3` in `status[7:0]` are `AS_FAULTSTATUS_EXCEPTION_TYPE_TRANSLATION_FAULT_2` / `_3`.
- **Experimental Switch**: `DM_VK_MALI_ROBUST_ACCESS=0/1` (`vka_dev.c:269-276`, Mali `driverID = 9` only, Adreno/Turnip untouched, default `0`).

---

## 2. Selftest Coverage

| Build | `HOST_CACHED` | `READBACK_OPT` | `ROBUST_ACCESS` | `FAULT_TRACE` | Result | Log |
|---|---|---|---|---|---|---|
| `m6d-f-test` (`7637396`) | `0` | `0` | `0` | `0` | **9/9 PASS** | `.mali-dev/logs/m6df/selftest_m6df_coherent_off.log` |
| `m6d-f-test` (`7637396`) | `1` | `1` | `0` | `1` | **9/9 PASS** | `.mali-dev/logs/m6df/selftest_m6df_cached_opt.log` |
| `m6d-f-clean` (`7637396`) | `0` | `1` | `0` | `0` | **9/9 PASS** | `.mali-dev/logs/m6dv/selftest_m6dv_0_1.log` |
| `m6d-f-clean` (`7637396`) | `1` | `0` | `0` | `0` | **9/9 PASS** | `.mali-dev/logs/m6dv/selftest_m6dv_1_0.log` |
| `m6d-v-clean` (`2404689`) | `0` | `1` | `1` | `1` | **PASS** (`600` frames, `0` fatal) | `.mali-dev/logs/m6dv/selftest_m6dv_caseD_2404689.log` |
| `m6d-v-clean` (`2404689`) | `0` | `0` | `1` | `1` | **PASS** (`600` frames, `0` fatal) | `.mali-dev/logs/m6dv/selftest_m6dv_gateB_2404689.log` |

Both `2404689` selftests logged `[dm] [vk] Mali robustBufferAccess enabled (DM_VK_MALI_ROBUST_ACCESS=1)` and `[nxlaunch] graphics selftest returned 0: PASS`.

---

## 3. Matched 2-Match Validation Gates (A vs. B vs. C)

All three gates ran on `peanut-mali-gpt-0100C49025D3E000-m6d-v-clean-2404689-debug.apk` with `DM_VK_MALI_STAGING=1`, `DM_VK_MALI_HOST_CACHED=0`, `DM_VK_MALI_OPT_SCOPE=0`, `DM_VK_MALI_ROBUST_ACCESS=1`, playing two consecutive complete FC 27 Kick Off matches + >60 s post-match menu per gate:

| Metric | Gate A (Case D: `OPT=1, FT=1`) | Gate B (Matched Ctrl: `OPT=0, FT=1`) | Gate C (Production: `OPT=1, FT=0`) |
|---|---|---|---|
| Log file | `gateA_caseD_2match.log` | `gateB_ctrl_2match.log` | `gateC_prod_2match.log` |
| Total frames / duration | `32,511` frames (`1,274.34 s`) | `37,618` frames (`2,373.39 s`) | `43,204` frames (`1,596.43 s`) |
| `GROUP_ERROR_FATAL` (`2c2`/`2c3`) | **`0`** | **`0`** | **`0`** |
| `MTK_SUPPRESS_DEVICE_LOST` / `fence-stall` | **`0`** | **`0`** | **`0`** |
| All-frame FPS (pace median / avg) | `30.00` / `29.49 fps` (`219` windows) | `30.00` / `29.31 fps` (`255` windows) | `30.00` / `29.15 fps` (`296` windows) |
| All-frame GPU busy p50 / p90 (pace med) | `17.30` / `20.00 ms` | `18.70` / `21.60 ms` | `17.10` / `20.70 ms` |
| All-frame Rec-to-GPU-end p50 / p90 (pace med) | **`29.70` / `33.00 ms`** | `33.40` / `43.90 ms` | **`30.40` / `34.10 ms`** |
| Replay recording avg (pace) | `14.27 ms` (`13.31 ms` CPU) | `14.92 ms` (`12.47 ms` CPU) | `15.37 ms` (`14.30 ms` CPU) |
| Longframes / 1,000 frames | **`126.5 / 1k`** (`4,113`) | `340.2 / 1k` (`12,797`) | **`119.9 / 1k`** (`5,178`) |
| Longframe-subset whole p50/p90/p95/p99/max* | `39.1/52.7/58.7/159.2/944.2 ms` | `54.4/62.3/64.7/75.8/991.8 ms` | `42.5/54.4/64.4/233.4/1737.7 ms` |
| `bytes_from_gpu` (total / per frame) | `24,356.57 MB` (**`0.752 MB/f`**) | `362,392.70 MB` (`9.664 MB/f`) | `29,909.34 MB` (**`0.692 MB/f`**) |
| `bytes_to_gpu` (total / per frame, cache hit) | `1,019,062 MB` (`31.45 MB/f`, `83.8%`) | `1,187,249 MB` (`31.66 MB/f`, `83.5%`) | `1,249,888 MB` (`28.93 MB/f`, `83.0%`) |
| `M6D auth` intervals (peak / limit) | `1,303 / 8,192` (`87.46 MB`, `evict 0`) | Disabled (`OPT=0`) | `1,046 / 8,192` (`91.70 MB`, `evict 0`) |
| `M6D auth` CPU overhead | `0.534 ms/frame` | `0.00 ms/frame` | `0.504 ms/frame` |
| Image cache / MemAvailable (end) | `514 MiB` / `1,292 MiB` | `648 MiB` / `1,136 MiB` | `512 MiB` / `1,288 MiB` |
| Thermal state (end) | Status `0`, Skin `39.6°C`, GPU `47.8°C` | Status `0`, Skin `39.9°C`, GPU `52.6°C` | Status `0`, Skin `39.7°C`, GPU `66.7°C` |

*\*Note on percentiles: `pace` p50/p90 values are computed across **all** frames in each 5-second window; `[longframe]` percentiles are computed over the **longframe-only subset** (frames exceeding the longframe threshold), not all frames.*

### Readback Reduction Summary
- **Matched experimental control (Gate A / Gate C vs. Gate B)**:
  - Gate A vs. Gate B: **`9.664 -> 0.752 MB/frame` (-92.2%)**.
  - Gate C vs. Gate B: **`9.664 -> 0.692 MB/frame` (-92.8%)**.
  - Matched `Rec-to-GPU-end p90`: **`43.90 -> 33.00–34.10 ms` (-22.3% to -24.8%)**; longframes/1k: **`340.2 -> 119.9–126.5` (-62.8% to -64.8%)**.
- **Descriptive historical comparisons** (not matched experimental controls):
  - Approximately **93.0%** reduction relative to the M5E historical per-frame value.
  - Approximately **91.8%** reduction relative to M6D Gate A OFF (`9.213 -> 0.752 MB/frame`).

---

## 4. Final Assessment & Remaining Uncertainty

- Across `113,333` total frames (`6` complete matches in Gates A, B, and C), `DM_VK_MALI_ROBUST_ACCESS=1` + `DM_VK_MALI_READBACK_OPT=1` demonstrated **extended gameplay stability** with zero `GROUP_ERROR_FATAL`, zero `MTK_SUPPRESS_DEVICE_LOST`, zero visual regressions, and ~92–93% readback bandwidth reduction.
- **Root-cause distinction**: Demonstrated stability with `ROBUST_ACCESS=1` does **not** conclusively prove ARM Erratum 3779191 was the sole original cause of the M6D-R `0x...2c3` cascade, and `robustBufferAccess` does not clamp raw `PhysicalStorageBuffer`/BDA reads.
- Device `env.txt` has been cleaned; compiled defaults remain `READBACK_OPT=0` and `ROBUST_ACCESS=0` awaiting explicit user approval for standalone `MaliPeanutGPT-v0.2-FlowState.apk` export (see [M6D_FINAL_RELEASE_REPORT.md](M6D_FINAL_RELEASE_REPORT.md)).
