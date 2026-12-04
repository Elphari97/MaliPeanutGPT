# Operation Fidelity Phase 1 — ZeroFG Implementation Report (`Fixed x2`)

- **Date**: `2026-12-04`
- **Branch**: `operation-fidelity-fg` (branched from `m10c-validated` `5e7e5dc6`, preserved intact)
- **Validated Checkpoint**: `fidelity-fg-x2-validated`
- **Candidate APK**: `.mali-dev/artifacts/MaliPeanutGPT-0.9-fidelity-zerofg-debug.apk` (`131,415,002` bytes, SHA-256 `B95B87CA3B39DB18608B100841FAB0D81283FE528629C5A7F8CC10C6ED358B73`, `verify_apk.py` **PASS** `153/153` profiles, `153` seeds)
- **ZeroFG Upstream**: `https://github.com/hy300leosquizz-ctrl/ZeroFG` (`1.2.2`, commit `9a0616a`, `Apache-2.0 OR GPL-2.0-or-later`), vendored core (`include/`, `src/`, `shaders/prebuilt/`) in `dm/peanuts/third_party/zerofg/`.

---

## 1. Completed Substages (F1A–F1G, Priority 1 Fixed x2)

| Substage | Checkpoint | Summary |
|---|---|---|
| **F1A (Gate A)** | `12f4acf6` | Verified ZeroFG upstream (`9a0616a`), dual license (`Apache-2.0 OR GPL-2.0-or-later`), and Mali-G925 `r49p1` Vulkan 1.3 capability matrix ([F1A_ZEROFG_RESEARCH.md](F1A_ZEROFG_RESEARCH.md), [F1A_MALI_CAPABILITY_MATRIX.md](F1A_MALI_CAPABILITY_MATRIX.md)). |
| **F1B** | `963835cf` | Audited `vka_present.c`, `vka_framegen.c`, `vka_fg_pace.h`, `vka_fps.c`; confirmed LSFG blocked on Mali stock by `!V.null_desc` + `Lossless.dll`; preserved LSFG untouched ([F1B_PRESENTATION_AUDIT.md](F1B_PRESENTATION_AUDIT.md)). |
| **F1C (Gate B)** | `db97dfb5` | Built & executed `/data/local/tmp/zerofg_mali_proto` on Mali-G925 `r49p1`: all 5 formats (`0x7dd83`), `ReallyZero_Auto` `1280x720` `3.77–5.48 ms` GPU p50 (`16.95 MB`), `Zero_Full_Auto` `4.55–6.59 ms` (`30.87 MB`), 6 synthetic patterns clean ([F1C_ZEROFG_STANDALONE_REPORT.md](F1C_ZEROFG_STANDALONE_REPORT.md)). |
| **F1D–F1F** | `64cdd47b`, `d727f06d`, `462eadaa`, `164ed7e0`, `b9cfb7aa`, `47deec88` | Added `vka_zerofg.h/.cpp` bridge, `OFF / LSFG / ZeroFG` router in `vka_framegen.c`, GPU timestamp `fg_gpu_ms` (`vka_fps.c`), `DM_VK_FG_GRID=1` + 4ms gen deadline headroom + `[mali-diag] fg_pace:` (`vka_present.c`), per-game `Frame Generation` UI (`GameSettings.java`, `Prefs.java`), compact HUD (`Overlay.java`), and live in-match `SidePanel.java` ZeroFG controls (`Native.frameGenSet2`). |
| **F1G (Gates C–G)** | This report | Validated FC27 `ZeroFG x2`, `Native 30 FPS`, `Native 60 FPS`, `Stray`, and `BOTW` on Xiaomi 15T Pro (`charging=0` unplugged). See [FIDELITY_FG_BENCHMARK_REPORT.md](FIDELITY_FG_BENCHMARK_REPORT.md). |

---

## 2. Capability & Mode Status

- **Validated**: `ZeroFG Fixed x2` (`30 -> 60 FPS`, `ReallyZero`, `Zero Light`, `Zero Full`), `OFF (Native)`, `Frame Generation HUD` (`30->60 fps`, `ZeroFG x2`, `FG X.X ms`).
- **Preserved**: `LSFG` (`vka_framegen.c`, `Lsfg.java`, disabled in Mali UI when `!nullDescriptor`), `M10C` ASTC 4x4 & adaptive policies, `M11C`/`M11D` BOTW fixes.
- **Deferred (Phase 1.2–1.4)**: `Custom Base / Target` (`40->60`, `45->60`, `20->60`, `30->90/120`, `60->120`), `Auto Target`, `Fixed x3 / x4` ([FIDELITY_FG_IMPLEMENTATION_PLAN.md](FIDELITY_FG_IMPLEMENTATION_PLAN.md)).
