# Development History Coverage Matrix

Distinguishes documentation status for all major MaliPeanutGPT milestones and research areas:

| Milestone / Topic | Documentation Status | Result Summary | Evidence / Reference |
|---|---|---|---|
| **M1–M2**: Initial Mali capability & zero-copy probe | **Already publicly documented** + **Expanded in `docs/TEST_RESULTS.md`** | `FAIL` (Decision Gate: Copy Mode mandatory) | `docs/mali-port/STATE.md`, `BASELINE.md` |
| **M3–M5E**: Copy Mode `vpool`, `tbuf`, `NaN-scan`, `mali_mem_lifetime_selftest` | **Newly recovered & consolidated** | `PARTIAL` (M3) → `PASS` (M5D/M5E) | `M4*`, `M5*`, `TEST_MATRIX.md` |
| **M6–M8B**: `HOST_CACHED`, `DM_DIRTY_CHUNK`, `gw_row_opt`, `sw_cache`, `PowerMonitor` | **Newly recovered & consolidated** | `PASS` (FC27 ~58.99 FPS, 5.93 W) | `M6*`–`M8B*` reports |
| **M9B-4 & M9C**: GPU BCn, Alias sync, ASTC 4×4 encoder | **Newly recovered & consolidated** | `PASS` (20/20 & 21/21 selftests; -248 MB VRAM) | `M9B4*`, `M9C*` reports |
| **M10A–M10C & M9U/M10U**: Adaptive `vka_drv_info` + 153-profile upstream sync | **Newly recovered & consolidated** | `PASS` (153/153 profiles) | `M9U*`, `M10*` reports |
| **M11, H2A, H2B**: BOTW G-buffer (`PASS_DUP_NULL`), Classic RP, writeback, Eclipse `TBUF_GW=0` | **Already publicly documented** + **Expanded** | `PASS` | `M11*`, `H2A_FINAL_REPORT.md`, `H2B_FINAL_REPORT.md` |
| **Operation Fidelity**: `ZeroFG`, FluidMotion, True SR (`FSR1`/`SGSR1`), Fusion | **Newly recovered & consolidated** | `PASS` (`4.30 W` ZeroFG x2 vs `5.46 W` Native 60) | `FIDELITY_*` reports |
| **IC-A..IC-G18**: DS2 ClipDistance failure series & PanVK/Eden/Oracle probes | **Newly recovered & consolidated** | `FAIL` (IC-A..G15) / `PASS` (IC-G18V/G18G-R oracle) | `IC_*` reports, `IC_TEST_MATRIX.md` |
| **IC-G19**: Bounded `vka_spvpatch.c` ClipDistance lowering (Gates A–D3) | **Already publicly documented** + **Expanded** | `PASS` (A–D3) / `PARTIAL` (D1/D2 flicker) | `IC_G19_FINAL_VALIDATION_REPORT.md` |
| **Hogwarts Legacy (`HL-R1`) & Guardian Precedence Fix** | **Already publicly documented** + **Expanded** | `PARTIAL` (`Classic RP=ON` `SIGSEGV`; `OFF` clean; `clearEnvKey()` fixed) | `GUARDIAN_*` reports |
| **Community Preview 1 & Operation Compliance** | **Newly documented** | `PASS` (GPL source `08647d5c` + `NOTICE.md` + cleanup) | `OPERATION_COMPLIANCE_FINAL_REPORT.md` |
| **Non-G925 Mali (`G57`–`G720`) & Custom PanVK** | **Missing evidence** (`UNVERIFIED`) | `UNVERIFIED` | `GAME_COMPATIBILITY.md` |
| **DRM / NCA Decryption (`libnximport`)** | **Requires legal review** (Local/Public source documented) | — | `OPERATION_COMPLIANCE_AUDIT_REPORT.md` |
| **Raw Device Logs & Power CSVs (`.mali-dev/logs/`, `diagnostics/`)** | **Local evidence only** / **Not suitable for public distribution** | — | Preserved locally in `.mali-dev/` |
