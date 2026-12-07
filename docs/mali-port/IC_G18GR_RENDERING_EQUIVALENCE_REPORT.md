# IC-G18G-R — Coupled Rendering Equivalence Report (`GEQUAL` PrePass → `EQUAL` 7-RT BasePass)

- **Date**: `2026-12-07`
- **Milestone**: `IC-G18G-R` Phase D (Rendering Equivalence & Coupled PrePass→BasePass Verification)
- **Device & Driver**: Xiaomi 15T Pro (`2506BPN68G`), `Mali-G925-Immortalis MC12`, ARM stock proprietary Vulkan `v1.r49p1-03bet0` (`maxColorAttachments = 8`, `shaderClipDistance = 0`).
- **Device Health**: Battery `57% → 57%`, temperature `36.0°C → 36.0°C`.
- **Reproducibility**: **`0 / 300` readback byte mismatches** across two independent runs (`device_run_r0` vs `device_run_r1`; 5 modes × 6 fixtures × 10 buffers: `d24`, `s8`, `atomic`, `rt0..rt6`).
- **Oracle**: Reused IC-G18V's independent exact-rational 4D Sutherland-Hodgman + Vulkan top-left CPU oracle (`dm/tools/diagnostics/ic_g18v_audit.py` via `.mali-dev/diagnostics/ic-g18gr/phase_d/verify_phase_d.py`).

---

## 1. Coupled Pipeline Fixture Design

Directly models Demon Slayer's UE5 rendering architecture identified in IC-G18F (`trace.jsonl` rows 1, 2, 6, 7, 9, 13):

1. **Pass 1 — Depth PrePass (`rp1`)**: `128×128`, `ncol = 0`, `D24_UNORM_S8_UINT` (`CLEAR D=0.0, S=0 → STORE`), `depthTestEnable = TRUE`, `depthWriteEnable = TRUE`, `depthCompareOp = VK_COMPARE_OP_GREATER_OR_EQUAL` (`GEQUAL`), `stencilTestEnable = FALSE`.
2. **Depth-Stencil Barrier**: `LATE_FRAGMENT_TESTS` write → `EARLY | LATE_FRAGMENT_TESTS` read/write on the **same `D24S8` image**.
3. **Pass 2 — BasePass G-Buffer (`rp2`)**: **7 Color Attachments (`rt0..rt6`, `R8G8B8A8_UNORM`)**, **same `D24S8` image (`LOAD → STORE`)**, `depthTestEnable = TRUE`, **`depthWriteEnable = FALSE`**, **`depthCompareOp = VK_COMPARE_OP_EQUAL`**, **`stencilTestEnable = TRUE`** (`ALWAYS`, `REPLACE 0x5A`, `writeMask = 0xFF`).
4. **Side-Effect Tracking**: 4-word SSBO (`pre_before`, `pre_after`, `base_before`, `base_after`) incremented via `atomicAdd` after prologue clip-discard (and around existing `KIL` `(int(gl_FragCoord.x) & 3) == 0` in `E_masked`).
5. **Position Preservation**: `invariant vec4 gl_Position` preserved untouched in both PrePass and BasePass VS.

---

## 2. Independent Verification Results on ARM Stock `r49p1` (`VERIFIED`)

| Mode | Fixture | Expected Pixels | D24 Cov Diff | D24 Max LSB vs Exact Rational | S8 (`0x5A`) Cov Diff | RT0..RT6 Cov / Color Diff | Atomics Got vs Expected | Classification |
|---|---|---:|---:|---:|---:|---|---|---|
| **`E_opaque`** (synth discard FS → 7-RT BasePass) | `pos_ctrl` | `4315` | **`0`** | `0` | **`0`** | **`0 / 0`** | `[4315,4315,4315,4315]` exact | **`PASS` (`VERIFIED`)** |
| **`E_opaque`** | `all_neg` | `0` | **`0`** | `0` | **`0`** | **`0 / 0`** | `[0,0,0,0]` exact | **`PASS` (`VERIFIED`)** |
| **`E_opaque`** | `mixed_w3` | `1290` | **`0`** | `2`* | **`0`** | **`0 / 0`** | `[1290,1290,1290,1290]` exact | **`PASS` (coverage/coupling/color/atomic exact; *see §3)** |
| **`E_opaque`** | `neg_zero` (`+0,+0,-0`) | `4315` | **`0`** | `2`* | **`0`** | **`0 / 0`** | `[4315,4315,4315,4315]` exact | **`PASS` (coverage/coupling/color/atomic exact; *see §3)** |
| **`E_opaque`** | `near_clip` (steep `w`/`z`) | `813` | **`0`** | `3`* | **`0`** | **`0 / 0`** | `[813,813,813,813]` exact | **`PASS` (coverage/coupling/color/atomic exact; *see §3)** |
| **`E_opaque`** | `nan_vert` (`NaN,1,1`) | `0` | `4315` | — | `4315` | `4315 / 0` | `[4315,4315,4315,4315]` vs `[0,0,0,0]` | **`FAIL` (known nonfinite limitation; see §4)** |
| **`E_masked`** (prologue discard + `KIL` → 7-RT BasePass + `KIL`) | `pos_ctrl` | `3236` | **`0`** | `0` | **`0`** | **`0 / 0`** | `[4315,3236,4315,3236]` exact | **`PASS` (`VERIFIED`)** |
| **`E_masked`** | `all_neg` | `0` | **`0`** | `0` | **`0`** | **`0 / 0`** | `[0,0,0,0]` exact | **`PASS` (`VERIFIED`)** |
| **`E_masked`** | `mixed_w3` | `969` | **`0`** | `2`* | **`0`** | **`0 / 0`** | `[1290,969,1290,969]` exact | **`PASS` (`VERIFIED`)** |
| **`E_masked`** | `neg_zero` | `3236` | **`0`** | `2`* | **`0`** | **`0 / 0`** | `[4315,3236,4315,3236]` exact | **`PASS` (`VERIFIED`)** |
| **`E_masked`** | `near_clip` | `611` | **`0`** | `3`* | **`0`** | **`0 / 0`** | `[813,611,813,611]` exact | **`PASS` (`VERIFIED`)** |
| **`E_masked`** | `nan_vert` | `0` | `3236` | — | `3236` | `3236 / 0` | `[4315,3236,4315,3236]` vs `[0,0,0,0]` | **`FAIL` (known nonfinite limitation; see §4)** |
| **`F_omit`** (negative control: clip omitted) | `all_neg` / `mixed_w3` / `near_clip` | `0 / 1290 / 813` | `4315 / 3025 / 3502` | `0 / 2 / 3` | `4315 / 3025 / 3502` | `4315 / 3025 / 3502` | `[4315,4315,4315,4315]` | **`FAIL` (expected negative control)** |
| **`Ea_early`** (negative control: `EarlyFragmentTests`) | `all_neg` / `mixed_w3` / `near_clip` | `0 / 1290 / 813` | `4315 / 3025 / 3502` | `0 / 2 / 3` | `4315 / 3025 / 3502` | `0 / 0 / 0` (RTs) | exact atomics, **corrupt D24+S8** | **`FAIL` (proves `EarlyFragmentTests` breaks D24+S8)** |

---

## 3. Coupled `EQUAL` Depth Precision Analysis (`*`)

- In `mixed_w3`, `neg_zero`, and `near_clip` (where vertex `z` varies across perspective `w`), Mali-G925's hardware FP32 depth interpolator differs from the infinite-precision rational `Fraction` oracle by `2–3` D24 LSBs (`~1.2×10⁻⁷`).
- Crucially, the **exact same `2–3` LSB delta appears identically in unclipped `F_omit` `neg_zero` (`lsb=2`) and `F_omit` `near_clip` (`lsb=3`)**, proving **zero additional depth drift from varying+discard lowering**.
- Most importantly for PrePass→BasePass coupling: **BasePass `VK_COMPARE_OP_EQUAL` matched `100.00%` of PrePass D24 pixels** across all 5 finite fixtures (`4315/4315`, `0/0`, `1290/1290`, `4315/4315`, `813/813` in `E_opaque`; `3236/3236`, `0/0`, `969/969`, `3236/3236`, `611/611` in `E_masked`) with **0 dropped or extra pixels across S8 and all 7 color attachments**!
- Note on `E_masked` `base_before`: because `fs_base_masked` contains `OpKill` without `EarlyFragmentTests`, Vulkan executes BasePass late-Z, so `base_before` runs on all non-clip-discarded fragments before the `EQUAL` depth test rejects the `KIL`-masked pixels (`base_after`, S8, and all 7 RTs receive only the `3236`/`969`/`611` surviving pixels). This is standard Vulkan semantics for any `KIL` shader.

---

## 4. Explicit Limitations (Honest Scope Boundaries)

We do **not** claim universal bit-exact equivalence across all Vulkan states from these synthetic fixtures. Verified limitations and exclusions:

1. **Nonfinite `NaN` ClipDistance (`VERIFIED` Hardware Limitation)**: Even when SPIR-V explicitly emits `OpFOrdGreaterThanEqual` + `OpLogicalNot` (`!(dm_clip0 >= 0.0)`), Mali-G925 `r49p1` rendered all `4315` pixels in `nan_vert` (`(NaN, 1, 1)`), indicating Mali's interpolator or compiler flushes/folds `NaN` in smooth varying discard without `SignedZeroInfNanPreserve`. For finite UE5 positions and finite `GlobalClippingPlane`, `dm_clip0` is always finite; if vertex `Position` is `NaN`, fixed-function frustum clipping already discards the triangle.
2. **Primitive-Level `CULL` (`BuiltIn CullDistance`)**: Excluded — fragment discard cannot reproduce all-vertex primitive culling for mixed-sign triangles (IC-G18V).
3. **`EarlyFragmentTests`**: Excluded — `Ea_early` confirms forced early tests corrupt D24 and S8 writes before discard executes.
4. **MSAA (`samples > 1`)**: Excluded until per-sample (`Sample` decoration) interpolation is separately verified.
5. **GS / TES Intermediate Stages & FS `ClipDistance` Reads**: Excluded in initial IC-G19 scope (and absent in 100% of Demon Slayer's shader corpus per Phase B).
6. **Synthetic vs Full Gameplay**: These results verify the exact coupled PrePass→BasePass mechanism on ARM stock `r49p1`; actual Demon Slayer gameplay correctness still requires on-device validation after IC-G19 is approved and implemented.
