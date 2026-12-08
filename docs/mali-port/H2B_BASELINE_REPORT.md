# H2B-A Baseline & Diagnostic Plan — Operation Eclipse

- **Checkpoint**: `0343c91632d8` (`operation-hyrule-ii`, tag `h2a-writeback-validated`, `MaliPeanutGPT v0.12`)
- **APK**: `.mali-dev/artifacts/MaliPeanutGPT-0.12-h2a-validated-debug.apk` (`22,341,539` bytes, `153/153` profiles, `-PnxPackEngine=fake`)

---

## 1. Baseline State & Previously Eliminated Causes

From M5C (`215559.log`) and H2A (`H2A_FINAL_REPORT.md`), the following are **already ruled out** for FC27 nighttime/stadium-edge lighting flicker:
- `vka_tex_writeback()` (`DM_VK_WB_MALI_SYNC=1`): `0` hits in FC27 and Stray.
- `DM_VK_NANSCAN=1/2` (with `R.cf[i]` float filter): `0` NaN/Inf hits in M5C, though pitch-edge camera transitions should still be spot-checked.
- `DM_VK_CLASSIC_RP=1` (already default on Mali since M11D).
- `DM_VK_BAR_NARROW=0`, `DM_VK_UBWC=0`, `DM_VK_PASS_KEEP=0`, `DM_VK_UB_DEFER=0`, `DM_VK_TBUF=2`, `DM_VK_MALI_INTERVAL_CACHE=0`, `DM_VK_MALI_BATCH_READBACK=0`.

---

## 2. Strongest Evidence-Backed Hypotheses for FC27 Flicker

1. **H1 (P0 — Stage-Scoped Barrier / Mali Dual-Slot Visibility)**:
   - `vka_tex.c:214` enables `DM_VK_BAR_SCOPED=1` by default, replacing `ALL_COMMANDS -> ALL_COMMANDS` barriers with `vka_barrier_stages()`. On Mali-G925's concurrent Vertex/Compute and Fragment slots, any under-scoped stage or access mask between compute/transfer/color-attachment writes and subsequent fragment/compute reads can cause intermittent stale-cache reads during lighting/exposure transitions.
   - **Test**: `DM_VK_BAR_SCOPED=0` via `env.txt` on the existing `v0.12` APK.
2. **H2 (P0/P3 — M6C Readback Reconciliation / Shadow-to-Guest Sync)**:
   - `vka_draw.c:1279` and `vka_tex.c:1621,1684,1698` enable `DM_VK_MALI_READBACK_OPT=1` by default. If a Frostbite lighting/exposure buffer or `tbuf` is reconciled lazily or skipped, stale guest/shadow data could cause frame-to-frame exposure jumps.
   - **Test**: `DM_VK_MALI_READBACK_OPT=0` via `env.txt` on the existing `v0.12` APK.
3. **H3 (P0 — Temporal HDR / Auto-Exposure NaN or Inf on Pitch Edges)**:
   - As noted in `M8B_LIGHTING_FLICKER_REPORT.md`, panning toward stadium edges (high-contrast sunlight/floodlight vs. shadow) may introduce a transient `NaN`/`Inf` in an HDR float target.
   - **Test**: `DM_VK_NANSCAN=1` during a narrow pitch-edge reproduction.

---

## 3. Immediate Device Validation Gate (No APK Rebuild Required)

**Workload Priority Update**:
1. **Stray (`010075101EF84000`) — Primary Diagnostic Workload**: Faster load times and more frequent lighting flicker / overexposure; used for rapid A/B/A isolation.
2. **FC27 (`0100C49025D3E000`) — Primary Production Validation Workload**: Release-blocking; validates promising fixes from Stray (without assuming shared root cause).
3. **BOTW (`01007EF00011E000`) — Secondary Regression Workload**: Preserves H2A feet-sinking fix and lighting correctness.

Because `v0.12` (`MaliPeanutGPT-0.12-h2a-validated-debug.apk`) already includes `DM_VK_BAR_SCOPED`, `DM_VK_MALI_READBACK_OPT`, and `DM_VK_NANSCAN`, we can run **H2B-A diagnostics directly on the validated `v0.12` APK** using `env.txt` on **Stray** before making any source changes:

- **Baseline Settings**: Stock Mali driver, Native `1.0x`, Frame Generation `OFF`, Super Resolution `OFF`, `DM_VK_WB_MALI_SYNC=1` (default).
- **Test 1 (H1)**: `DM_VK_BAR_SCOPED=0`
- **Test 2 (H2)**: `DM_VK_MALI_READBACK_OPT=0`
- **Test 3 (H3)**: `DM_VK_NANSCAN=1`

---

## 4. Stray H2B-A Device Results (`2026-12-05`)

- **Test 1 (`DM_VK_BAR_SCOPED=0`, `010075101EF84000-20261205-113007.log`)**: Flicker/overexposure still occurred (slightly less frequent in the tested run, not eliminated). Scoped-barrier hypothesis deprioritized as primary root cause.
- **Test 2 (`DM_VK_MALI_READBACK_OPT=0`, `010075101EF84000-20261205-113131.log`)**: Flicker/overexposure still occurred (slightly less frequent in the tested run, not eliminated). M6C readback optimization deprioritized as primary root cause.
- **Test 3 (`DM_VK_NANSCAN=1`, `010075101EF84000-20261205-113349.log`)**: Heavy overexposure/flicker observed; `DM_VK_NANSCAN=1` captured **exact `NaN` and `+Inf` generation** in two Stray fragment shaders:
  1. `frame 623 pass 0`: `1680 NaN + 25 infinite texels` in `serial 15447` (`format 0x3f` `B10G11R11`, `1280x25`), fragment shader `70df3514ec084ad4`.
  2. `frame 790..1016 pass 2`: `0 NaN + 1..1068 infinite texels` per frame in `serial 16517` (`format 0x11` `R16G16B16A16_SFLOAT`, `640x360`), fragment shader `9816b326580f2de4`.

## 4A. H2B-A2 Results (`0.12-h2b-diag1`, `dev.nxnative.peanutmali.m9b4.test`, caches reused: FC27 `631 shaders, 0 stale`, Stray `624 shaders, 0 stale`)

- **FC27 `DM_VK_NANSCAN=1` (`115650.log`, `120341.log`)**: only hit is `256 NaN` (every texel) in a `256x1` `0x29` (`RGBA16F`) target (`serial 2101/2102`), pass 2, `vertex b41b28a60db798cd / fragment b8e5d704c13cb6e0`, in bursts (frames ~610–640, ~780–850). M5C reported `0` NaN hits, so this is either new or scene-dependent. Not yet proven to be the flicker source.
- **Correction**: the `DM_VK_NANSCAN_FS=b8e5d704c13cb6e0` run used `DM_VK_NANSCAN=1`; the input probe requires `DM_VK_NANSCAN=2` (`vka_nanscan.c:153`), so its inputs were **not** scanned. Producer vs. propagation for FC27 is still open.
- **Stray SPIR-V** (`spirv-dis`): `70df3514ec084ad4` and `9816b326580f2de4` are **compute** shaders, FP32 only (no `Float16`, no `RelaxedPrecision`). `70df...` only fetches two 3D textures and writes them out (copy; propagates, cannot generate NaN/Inf). `9816...` contains many unguarded `1/x` (`OpFDiv 1.0, x`), `Sqrt`/`InverseSqrt`, and writes an `RG16F` (`0x11`) target where FP32 results above `65504` become `+Inf` on store; its subgroup ops are rewritten as one-invocation subgroups on Mali. Whether those `+Inf` values reach the visible exposure chain is unproven.
- **Stray, ASTC + BCn Alias effectively OFF** (`120531.log`: `tex_eff=0 alias_eff=0`): flicker persists → rejected.
- **Stray, 7 Mali optimizations OFF** (`120813.log`, verified `upload_opt=0 arch_opt=0`, partial pushes `0 %`): `SW_CACHE`, `PUSH_DELTA`, `GW_ROW_OPT`, `GW_ROW_OPT2`, `PREP_OPT`, `UPLOAD_OPT`, `ARCH_OPT` → flicker persists → rejected.
- **Still active and untested**: `DM_VK_MALI_HOST_CACHED=1` (non-coherent `HOST_CACHED` guest memory, `caps: host_cached=1`), one-invocation subgroup rewrite, M11D Classic RP.

- **Stray, `DM_VK_MALI_HOST_CACHED=0` (`121222.log`)**: flicker persists → rejected.
- **Stray, `DM_VK_MALI_PASS_DUP_NULL=1`**: flicker persists → rejected (preserve M11C/M11D for BOTW).
- **FC27 `DM_VK_NANSCAN=2` + `DM_VK_NANSCAN_FS=b8e5d704c13cb6e0` (`121341.log`)**: both `256x1` `RG16F` inputs (`serial 2165`, `2164`) scanned before first draw and were clean; `b8e5d704c13cb6e0` itself generates the `256 NaN`s in `serial 2166` (`256x1` `RGBA16F`).

- **Stray, `DM_VK_ONE_LANE_BASE=0` (`161307.log`)**: `DM_VK_SHUFFLE_LDS` defaulted to `0` on Mali, so `9816b326580f2de4` still ran `one-invocation subgroups` (and `SHUFFLE_LDS` is incompatible with `single_lane` per `vka_shader.c:71-72`). Flicker persisted; subgroup rewriting deprioritized as primary cause. `161307.log:787` also logged `tbuf gw: frame 619 shader 9816b326580f2de4 binding 3: ... holds stores of work that is not done: read in place`.

## 5. Next Diagnostic Gate (H2B-A5 — Earliest Invalid Value / `tbuf_gw`)

1. **Stray `DM_VK_MALI_HOST_CACHED=0`**: tests whether non-coherent cached guest memory exposes stale constant/texture data (intermittent by nature). Verify `caps: ... host_cached=0` in the log.
2. **FC27 `DM_VK_NANSCAN=2` + `DM_VK_NANSCAN_FS=b8e5d704c13cb6e0`**: identify whether the `256x1` NaN comes from an input texture or is generated by the shader.

## 5-old. Previous Gate (H2B-A2)

1. **FC27 `DM_VK_NANSCAN=1`**: Short pitch-edge capture on `v0.12` (or `v0.12-h2b-diag1`) to check whether FC27's stadium-edge flicker also correlates with `NaN`/`Inf` in HDR render targets.
2. **Stray Targeted SPIR-V Dump & Producer/Consumer Trace**: Dump `70df3514ec084ad4` and `9816b326580f2de4` via `DM_VK_SPV_DUMP=1` and trace `640x360` pass dependencies via `DM_VK_RT_LOG=640x360`.
