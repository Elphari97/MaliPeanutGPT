# M6D — Selftest & Staged Gameplay Benchmark

## 1. Selftest Results (`m6d-test`, Xiaomi 15T Pro)

- APK: `.mali-dev/artifacts/peanut-mali-gpt-0100C49025D3E000-m6d-test-55adef0-dirty-debug.apk` (`SHA-256: 0B8214C666B1A3165B42A5723FADFB0964CFA6803D32063BF418477C3F1BE6FA`)
- Pre-fix repro log (`.mali-dev/logs/m6d/repro_before_fix.log`): `m6d cross-frame-authority: FAIL` (`got 0xaaaaaaaa want 0xfa0`)
- Post-fix selftest log (`.mali-dev/logs/m6d/selftest_m6d_pass.log`):
  - `m5d cpu->gpu: PASS`
  - `m5d gpu->cpu: PASS`
  - `m5d gpu->newer-cpu: PASS`
  - `m5d partial-overlap: PASS`
  - `m5d pool-reuse-cross-seg: PASS`
  - `m6b atom-boundary-partial: PASS`
  - `m6b ownership-transitions-16x: PASS`
  - `m6c readback-opt: PASS`
  - `m6d cross-frame-authority: PASS` (includes SSBO + `OP_CLEAR_BUF` across 3 resets, partial `[60..132)` CPU overwrite, `reconcile` fallback, and pool reuse)
  - Result: `graphics selftest returned 0: PASS` (`0` `GROUP_ERROR_FATAL`).

## 2. Staged Gameplay A/B (`DM_VK_MALI_HOST_CACHED=0`)

| Metric | Gate A / Run A (`READBACK_OPT=0`) | Gate B+C+D / Run B (`READBACK_OPT=1`) | Delta |
|---|---|---|---|
| Log | `.mali-dev/logs/m6d/gateA_runA.log` | `.mali-dev/logs/m6d/gateB_runB_pass.log` | — |
| Frames reached | `6325` (>180 s) | `5433` (>150 s, >2 min gameplay) | — |
| Visual / Load Gates | PASS | PASS (menu bg, hair, match load OK) | — |
| `GROUP_ERROR_FATAL` | `0` | `2` (at frame `2637`; `0` in `2700–5433`) | `+2` |
| Steady FPS (frames >=3000) | `29.88` (`28.30–30.20`) | `29.33` (`22.80–30.10`) | `-1.8%` |
| GPU busy p50 / p90 | `15.53 / 20.57 ms` | `17.65 / 23.05 ms` | `+2.12 / +2.48 ms` |
| Rec->GPU end p50 / p90 | `28.23 / 37.94 ms` | `30.28 / 35.35 ms` | `+7.3% / -6.8%` |
| Replay recording avg | `15.14 ms` | `15.49 ms` | `+0.35 ms` |
| `longframes` count | `2,071` (`p50=49.4, p95=61.8 ms`) | `785` (`p50=46.6, p95=77.6 ms`) | **`-62.1%` count** |
| `bytes_from_gpu` (last 1800f) | `9.213 MB/frame` (`47,568.32 MB` total) | `0.792 MB/frame` (`3,697.52 MB` total) | **`-91.4%`** |
| `gw_syncs` (last 1800f) | `14.44 / frame` (`106,125` total) | `4.71 / frame` (`23,810` total) | **`-67.4%`** |
| `bytes_to_gpu` (last 1800f) | `40.03 MB/frame` (`222,543.19 MB` total) | `35.23 MB/frame` (`154,724.93 MB` total) | **`-12.0%`** |
| `M6D auth` avoided uploads | `0` | `2,454,878` (`40,453.42 MB` avoided) | — |
| `M6C opt` avoided readbacks | `0` | `1,366,079` (`298,498.63 MB` avoided) | — |
| `M6D auth` metadata & CPU | `0` | `1,209` ranges (`83.88 MB`), `2,511.55 ms` (`0.46 ms/f`) | — |
| `M5C texprof` (`gw_sync`/`gw_up`/`dirty_scan`) | `3328.3 / 8177.4 / 6844.2 ms` (6300 prep) | `3695.9 / 8840.8 / 5706.6 ms` (5400 prep) | — |
| Placed pools | `0.25 GiB` | `0.25 GiB` | `0` |

## 3. Decision

- **PARTIAL PASS**: Keep `DM_VK_MALI_READBACK_OPT=0` by default until the 2 early `GROUP_ERROR_FATAL` warnings (frame `2637`) are cleared and 2-consecutive-match extended validation passes.
