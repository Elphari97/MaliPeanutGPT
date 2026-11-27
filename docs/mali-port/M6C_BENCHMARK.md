# M6C — Controlled A/B Benchmark & Selftest Results

## 1. Selftest Verification (`m6c-test`, Xiaomi 15T Pro)

Log: `.mali-dev/logs/m6c/selftest_m6c_v2.log` (`selftest-20261127-102259.log`), `DM_VK_MALI_STAGING=1`, `DM_VK_MALI_HOST_CACHED=0`.
APK: `.mali-dev/artifacts/peanut-mali-gpt-0100C49025D3E000-m6c-test-7624b63-dirty-debug.apk` (`SHA-256: DFF72B2C7AF52DE6ED28F92A9AC22A18B450FC6CECB25E8D7748835E5F25A939`).

- `selftest: m5d cpu->gpu: PASS`
- `selftest: m5d gpu->cpu: PASS`
- `selftest: m5d gpu->newer-cpu: PASS`
- `selftest: m5d partial-overlap: PASS`
- `selftest: m5d pool-reuse-cross-seg: PASS`
- `selftest: m6b atom-boundary-partial: PASS`
- `selftest: m6b ownership-transitions-16x: PASS`
- `selftest: m6c readback-opt: PASS`
- Result: `graphics selftest returned 0: PASS` (`0` `GROUP_ERROR_FATAL`).

## 2. Controlled Gameplay A/B Results (`DM_VK_MALI_HOST_CACHED=0`)

| Metric | Run A (`READBACK_OPT=0`) | Run B (`READBACK_OPT=1`) |
|---|---|---|
| Log | `.mali-dev/logs/m6c/runA_baseline.log` | `.mali-dev/logs/m6c/runB_opt.log` |
| Scope reached | Active Kick Off match (frame 5447, >180 s) | Menu / team selection / stuck loading (frame ~900) |
| Visual / Functional | Normal baseline rendering | **FAIL**: black background, missing players, flicker, cannot load match |
| `GROUP_ERROR_FATAL` | `0` | `2` warnings |
| `bytes_from_gpu` | `37,766.93 MB` (frame 5400) | `0.03 MB` (frame 600) |
| `bytes_to_gpu` | `182,121.44 MB` (frame 5400) | `3,139.01 MB` (frame 600) |
| `gw_syncs` | `66,866` | `327` (frame 600) |
| `rb_opt` att / acc / rej / avoided | `0 / 0 / 0 / 0.00 MB` | `13,459 / 13,045 / 414 / 689.60 MB` |
| Steady FPS (Run A gameplay) | `29.5–30.1 fps` (GPU busy p50 `14.8–16.0 ms`) | N/A (match failed to load) |

## 3. Decision

- **Keep `DM_VK_MALI_READBACK_OPT=0` as default.**
- Do not promote M6C or tag `mali-m6c-verified` until `vka_mali_sync_ro` / `vka_mali_sync_reset` is prevented from overwriting `s.mali_mapped` with stale guest RAM on `CPU_NO_ACCESS` pools.
