# M11A — Operation Hyrule: Diagnostic Baseline Report

**Branch**: `m11-operation-hyrule` (branched cleanly from `m9c-dpp-validated` / `dbca7b24`)
**Device**: Xiaomi 15T Pro (`2506BPN68G`), Dimensity 9400+, ARM Mali-G925-Immortalis MC12 (`v1.r49p1-03bet0`), Stock Vulkan 1.3.278, `DM_VK_MALI_STAGING=1`
**Isolated Test App**: `dev.nxnative.peanutmali.m9b4.test` (`0.8-m9c-dpp-test`, `BD454A87...`, `153/153` profiles)

---

## 1. Recovered Diagnostic Evidence

### BOTW (`01007EF00011E000`, Update `1.6.0` / `v786432`)
- **Pulled Logs**:
  - [01007EF00011E000-20261203-102651.log](../../.mali-dev/m11-checks/baseline/01007EF00011E000-20261203-102651.log) (`179,989` B, `0.8-m9c-dpp-test`, `GPU BCn`, `Alias ON`)
  - [01007EF00011E000-20261203-093140.log](../../.mali-dev/m11-checks/baseline/01007EF00011E000-20261203-093140.log) (`160,924` B, `Auto BCn`, `Alias ON`)
  - [01007EF00011E000-20261202-224455.log](../../.mali-dev/m11-checks/baseline/01007EF00011E000-20261202-224455.log) (`151,212` B, `0.7-m9u-0110`)
- **Observed Telemetry (`102651.log`)**:
  - `19,420` shaders (`21,898` modules, `dmsh_vk.lib`), `460` prewarm keys (`0.2 s`), `0` missing game shaders (`5e1f7e5700000001` was from selftest).
  - Pace: `20.6 fps` (`GPU busy p50/p90 22.3/39.6 ms`, `recording start to GPU end 41.3/50.0 ms`), `placed pools 190 MiB, images 1334 MiB (681), scratch 96 MiB`.
  - Subgroups: device size `16`, stages `0x3f30` (`vertex NO`, `geometry NO`, `fragment YES`), `quad operations in all stages no`; vertex/tess/geometry run as **1-invocation subgroups**, compute subgroup shuffles via LDS (`DM_VK_SHUFFLE_LDS=1`).
  - Learned view formats (`5` pairs): `VkFormat 76` (`R16G16_SFLOAT`) -> `16` (`R8G8_UNORM`) at `200x112`, `160x90`, `180x101`, `144x81`, `128x72`.
  - Linear texture GPU writes: numerous `128x128` / `64x64` `format 0x25` (`R8G8B8A8_UNORM`) writes at `vka_draw.c:751` with copy-back queued.
  - `DM_VK_BC_PROF` was not enabled in these runs (`M9B bcprof` absent).

### Stray (`010075101EF84000`, Base `1.0.0` / `v0`)
- **Pulled Logs**:
  - [010075101EF84000-20261203-101553.log](../../.mali-dev/m11-checks/baseline/010075101EF84000-20261203-101553.log) (`264,222` B, `0.8-m9c-dpp-test`, `GPU BCn`, `Alias ON`)
  - [010075101EF84000-20261202-210235.log](../../.mali-dev/m11-checks/baseline/010075101EF84000-20261202-210235.log) (`1,140,929` B, `0.7-m9u-0110`, `0.75x`, `GPU BCn`)
- **Observed Telemetry (`210235.log`, `9,090` frames)**:
  - `30.1 fps` (interval 2, `GPU busy p50/p90 24.0/37.0 ms`, `replay recording 12.6–19.4 ms`, `1,162–1,359` draws, `72–80` passes, `0` missing game shaders).
  - `tbuf gw` (`vka_draw.c:1679`) reads light/culled buffers in place (`VKTB_PLACE`).
  - Note: `dm/games/010075101EF84000/README.md` records an upstream/Turnip observation in the opening thunderstorm alcove ("dark unlit surfaces appear mostly black until illuminated by lightning flashes; full daylight gameplay immediately following renders normally").

---

## 2. Confirmed Symptoms vs Unverified Hypotheses

### Confirmed (User + Profile + Logs)
- **BOTW**: Geometry visible, textures/materials missing or incorrect, incorrect lighting/visual effects, low FPS (`~20.6 fps` in `102651.log`).
- **Stray**: Incorrect lighting; `~30.1 fps` at `0.75x` in `210235.log`.
- **FC27**: Baseline preserved (`58.48 FPS` with `TEX_OUTPUT=1`, `0` ASTC `[RED]`s in `m9c-dpp-validated`).

### Ranked Root-Cause Hypotheses (Code-Supported, Pending Runtime Verification)

1. **HIGH — `bcrt_flush()` (`vka_draw.c:622-640`) never updates `im->img` on Mali (`mali_bc_dec == 1`)**
   - *Evidence*: BOTW uses `agl`'s BC4 block encoder (`8e2cc2671cae6020`, `93aa5e22a8202409`) to render terrain/material BC4 textures via `RGBA16UI` shadow targets (`bcrt_attach` -> `bcrt_flush`). On non-Mali (`!im->mali_bc_dec`), `bcrt_flush()` calls `vkCmdCopyImage(sh->img -> im->img)`. On Mali (`im->mali_bc_dec == 1`), `bcrt_flush()` copies `sh->img` into the guest-mapped shadow buffer `vka_addr(im->mem + off)` via `vkCmdCopyImageToBuffer` and calls `vka_img_written(im)` (`gpu_owned = 1`), **never decoding `sh->img` into `im->img`** (and ignoring block-linear swizzling in guest memory). Subsequent shaders sampling `im->img` read stale/zero texels.
2. **HIGH — `BindTexturesDeferred` (`vka_draw.c:128-133`) & Mali staging / shadow synchronization**
   - *Evidence*: BOTW binds almost all world/material textures via `nvnCommandBufferBindTexturesDeferred` (`b->defer && b->src`). On Mali (`!V.placed`), `vka_cpu_read_gpu(b->src, ...)` / `plat_mem_read(b->src, ...)` reads handles from guest memory; if handles or texture backing storage were written by GPU or modified without `vka_mali_sync_to_gpu` / `auth_reconcile`, textures resolve to `0` (unbound) or stale descriptors.
3. **MEDIUM-HIGH — Subgroup 1-lane / missing `quad operations in all stages` (`vka_spvpatch.c`, `vka_pso.c`)**
   - *Evidence*: Both BOTW and Stray logs show Mali-G925 has `stages 0x3f30 (geometry NO, vertex NO)`, `quad operations in all stages no`, forcing vertex/tess/geometry to 1-invocation subgroups and compute shuffles to LDS. Lighting/culling/compute shaders relying on subgroup/quad semantics or 64-lane assumptions may produce wrong lighting/visibility in BOTW and/or Stray.
4. **MEDIUM — `format 0x25` linear texture GPU writes (`vka_draw.c:751`) / `tbuf gw` (`vka_draw.c:1679`) / view-format or swizzle mismatches (`vka_tex.c`)**
   - *Evidence*: BOTW logs dozens of `linear texture ... format 0x25: GPU write at frame 542 (vka_draw.c:751), a copy-back already queued`; Stray logs `tbuf gw` in-place reads on compute-written light buffers and `VkFormat 77` nearest-filter fallback.
5. **MEDIUM — Stray UE4 lighting: upstream alcove behavior vs Mali-specific defect**
   - *Evidence*: `dm/games/010075101EF84000/README.md` documents dark unlit surfaces in the opening thunderstorm alcove even on Turnip/Qualcomm. Must isolate whether Mali has an additional lighting/HDR/post-process defect beyond that scene.

---

## 3. Relevant Source Files & Functions
- `dm/gfx/vk_android/vka_draw.c`: `bcrt_attach()` (`L533`), `bcrt_flush()` (`L607`), `rp_begin()` (`L715`), `OP_BIND_TEX` deferred handles (`L125`), `tbuf gw` (`L1679`).
- `dm/gfx/vk_android/vka_tex.c`: `vka_tex_get()`, `vka_tex_id_view()`, `upload_()`, `bc_sync_flush_locked()`, `vka_mali_sync_to_gpu` / `auth_reconcile`.
- `dm/gfx/vk_android/vka_exec.c`: `copy_t2t()`, `copy_bt()`, `copy_tb()`, `vka_gbar_*`.
- `dm/gfx/vk_android/vka_spvpatch.c` & `vka_pso.c`: subgroup patching, 1-lane fallback, LDS shuffle, precision/NaN.
- `dm/gfx/vk_android/vka_tbuf.c`: `VKTB_PLACE` / `VKTB_GPU` on Mali shadow buffers.

---

## 4. Proposed Diagnostic Instrumentation & Required Manual Tests
- **No speculative fixes yet.** First establish clean, comparable baseline captures on `m11-operation-hyrule` (`0.8-m9c-dpp-test` / `m9c-dpp-validated`, `DM_VK_MALI_STAGING=1`, `DM_VK_MALI_BC_DECODE=1`, `DM_VK_MALI_BC_ALIAS=0`, `DM_VK_MALI_TEX_OUTPUT=0`, `DM_VK_BC_PROF=1`):
  1. **BOTW (`01007EF00011E000`, v1.6.0)**: Boot into Great Plateau / outdoor scene, capture screenshot + full log (`DM_VK_BC_PROF=1`, `DM_VK_NANSCAN=0` first, then optional targeted `bcrt` / `unbound` counter if needed).
  2. **Stray (`010075101EF84000`, v0)**: Boot past opening alcove into lit/daylight area, capture screenshots of both alcove and lit area + full log (`DM_VK_BC_PROF=1`).
- **Smallest Next Engineering Task (after baseline captures)**:
  - Verify whether `bcrt_attach` / `bcrt_flush` hits in BOTW (add a 1-line `VLOG` counter or inspect `block-compressed render target` log lines) and test decoding `sh->img` -> `im->img` in `bcrt_flush()` (`M11B`).

---

## 5. Live M11A-DIAG Runtime Validation Results (`0.8-m11a-diag`)

- **Build**: `MaliPeanutGPT-0.8-m11a-diag-debug.apk` (`dev.nxnative.peanutmali.m9b4.test`, `M11A-DIAG`, `dbca7b24e9ba` + `M11A bcrt_diag`)
- **Env**: `DM_VK_MALI_STAGING=1`, `DM_VK_MALI_BC_DECODE=1`, `DM_VK_MALI_BC_ALIAS=0`, `DM_VK_MALI_TEX_OUTPUT=0`, `DM_VK_BC_PROF=1`

### BOTW (`01007EF00011E000-20261203-203829.log`, Shrine of Resurrection, 1,327 frames)
- **Visual**: Geometry, depth, blue fog, blue particles, and HUD render; Link and Shrine walls/ceiling appear as pitch-black silhouettes (with small orange speckles on Link), `22.3–23.9 fps` (`GPU busy p50/p90 22.5/35.2 ms`).
- **Confirmed `bcrt_flush()` defect (`M11A bcrt_diag`)**:
  - `att=4 fl_mali=4 fl_nomali=0 addr_ok=0 addr_fail=4 skip=0`
  - `4` `32x32` `0x49` (BC4) textures drawn through `8x8` / `1x1` `0x2c` shadows (`serial 259`, etc.).
  - `vka_addr((uintptr_t)R.bc[k].im->mem + off, sz, ...)` failed on **4/4** calls (`addr_fail=4`), and `bcrt_flush()` never decodes `sh->img` into `im->img` when `im->mali_bc_dec == 1`.
- **BCn decode telemetry (`M9B bcprof`, `prep=1200`)**: `gpu_calls=9424 (batches=637) uniq=636 rep=8788 in=185.26MB out=1413.50MB` (`0x42`, `0x46`, `0x48`, `0x49`, `0x4b`), `0` texture/descriptor `[RED]` errors.
- **Note**: Because `bcrt_flush()` only fired 4 times (`32x32` BC4), M11B should fix `bcrt_flush()` -> `im->img` decoding first and re-verify whether those 4 BC4 targets restore lighting/textures or if a second issue (`BindTexturesDeferred` `tid=0` / `vka_bc_gpu` / `rt_dup_slot`) also contributes.

### Stray (`010075101EF84000-20261203-203915.log`, Opening Alcove + Daylight Tunnel, ~7,921 frames)
- **Visual**: Both the opening alcove and daylight tunnel render with full geometry, cats, moss, pipes, and textures at `30.1 fps` (`GPU busy p50/p90 30.1/33.9 ms`), but the user observed **light/brightness flickering ("nháy sáng")**.
- **Telemetry**: `0` `bcrt` hits (independent from BOTW's `bcrt_flush()` bug), `0` `[RED]` errors, `M9B bcprof`: `gpu_calls=1763 uniq=361` (all `0x4b` BC7). Compute shaders (`bf47ef05eff5949d`, `7b018364e03ebbb8`, etc.) hit 1-invocation subgroup fallback (`DM_VK_SHUFFLE_LDS=1`).
