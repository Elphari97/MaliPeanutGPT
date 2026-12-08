# H2B Final Report — Operation Eclipse (`TBUF_GW=0` on Mali)

- **Milestone**: Operation Hyrule II — H2B (Operation Eclipse: Lighting Correctness & Flicker Elimination)
- **Branch / Tag**: `operation-hyrule-ii` / `h2b-eclipse-validated`
- **Target Device**: Xiaomi 15T Pro (Dimensity 9400+, ARM Mali-G925-Immortalis MC12, stock Vulkan `1.3.278` `v1.r49p1-03bet0`)
- **Visual Validation**: **Stray (`010075101EF84000`)** and **EA SPORTS FC 27 (`0100C49025D3E000`)** — lighting flicker **completely eliminated** with `DM_VK_TBUF_GW=0` (user-confirmed; further A/B/A testing declined).

---

## 1. Root Cause & Fix (`dm/gfx/vk_android/vka_draw.c`)

- **Mechanism**:
  - When `DM_VK_TBUF_GW=1` (upstream default), `tbuf_img_ask()` / `tbuf_img_gpu()` / `vka_tex_gw_tbuf()` route read-only texel buffers (`tbuf`) that overlap pending GPU storage-texel-buffer writes through a GPU-side read-in-place / GPU-copy path (`vka_tbuf_img_choice`).
  - When `DM_VK_TBUF_GW=0`, `tbuf` reads fall back to the CPU-copy path (`vka_tex.c` row-based 2D image / CPU copy), avoiding GPU-side read-in-place hazards.
- **Likely Mali Stock-Driver Limitation (Hypothesis)**:
  - On Mali-G925's stock driver (`V.driver_id == VK_DRIVER_ID_ARM_PROPRIETARY || V.mali_staging`), concurrent Vertex/Compute and Fragment slots or `tbuf` read-in-place / `g_gw` pending-write tracking (`161307.log:787`: `tbuf gw: frame 619 shader 9816b326580f2de4 binding 3: ... holds stores of work that is not done: read in place`) can observe stale/unsynchronized texel-buffer contents during lighting/exposure passes.
- **Production Change (`vka_draw.c`)**:
  - Added `tbuf_gw_on()` helper: defaults `DM_VK_TBUF_GW` to **`0`** on Mali (`V.driver_id == VK_DRIVER_ID_ARM_PROPRIETARY || V.mali_staging`) while preserving `1` on non-Mali GPUs (Adreno/Turnip) and preserving explicit `DM_VK_TBUF_GW=0/1` overrides.
  - Removed temporary H2B `DM_VK_SPV_DUMP` hashes from `vka_shader.c`.

---

## 2. Negative Experiments (Ruled Out)

- `DM_VK_BAR_SCOPED=0` (`113007.log`): flicker persisted.
- `DM_VK_MALI_READBACK_OPT=0` (`113131.log`): flicker persisted.
- `DM_VK_MALI_TEX_OUTPUT=0` + `DM_VK_MALI_BC_ALIAS=0` (`120531.log`): flicker persisted.
- `DM_VK_MALI_SW_CACHE=0`, `DM_VK_PUSH_DELTA=0`, `DM_VK_MALI_GW_ROW_OPT=0`, `DM_VK_MALI_GW_ROW_OPT2=0`, `DM_VK_MALI_PREP_OPT=0`, `DM_VK_MALI_UPLOAD_OPT=0`, `DM_VK_MALI_ARCH_OPT=0` (`120813.log`): flicker persisted.
- `DM_VK_MALI_HOST_CACHED=0` (`121222.log`): flicker persisted.
- `DM_VK_MALI_PASS_DUP_NULL=1`: flicker persisted (preserved for BOTW M11C/M11D).
- `DM_VK_ONE_LANE_BASE=0` (`161307.log`): `SHUFFLE_LDS` is `0` on Mali and incompatible with `single_lane` (`vka_shader.c:71-72`); deprioritized.

---

## 3. Remaining Uncertainties & Deferred Checks

- Exact low-level Mali `libGLES_mali.so` hazard inside `tbuf` read-in-place is not redesigned in H2B.
- BOTW regression and full FC27/Stray performance/power benchmarks on `0.12-h2b-eclipse` are tracked separately.
