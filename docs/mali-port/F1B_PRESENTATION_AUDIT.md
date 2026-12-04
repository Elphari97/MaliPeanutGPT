# F1B — Existing Frame Generation & Presentation Pipeline Audit

- **Date**: `2026-12-04`
- **Branch**: `operation-fidelity-fg`
- **Audited Sources**: `dm/gfx/vk_android/vka_present.c`, `vka_framegen.c`, `vka_fg_pace.h`, `vka_fps.c`, `android/app/src/main/java/dev/nxnative/android/Lsfg.java`, `android/host/CMakeLists.txt`

---

## 1. Current Presentation Flow Diagram

```text
Guest Thread (NVN Present)
  |  vka_present_reserve() -> reserves ticket `tk` (bounds PQ in-flight)
  v
Replay Thread (vka_worker.c / mtl_present)
  |  vka_present_fill(tk, tex_t, period_s, crop)
  |    records it->fence = vka_fence_queued() (timeline value on V.tl)
  |    signals g_pcv
  v
Present Thread (`vk-present`, vka_present.c:present_main)
  |  dequeues pq_item `it`
  |  [if vka_rs_on()] locks vka_rs_mu
  |
  +--> vka_fg_frame(it.t.serial, crop, it.period, it.fence, format,
  |                 prev_acq_s, pq_wait_s + prev_gpu_ns, gen, &hold, &out_period)
  |      |
  |      +-- FG OFF: returns 0 (out_period=0, hold=0)
  |      +-- LSFG (or future ZeroFG):
  |            waits F.fr[k].fence, records blit/copy + FG compute + vka_barrier
  |            submits to V.q waiting on V.tl >= it.fence
  |            returns ng (e.g. 1 for x2), gen[0..ng-1] (vka_img*), hold, out_period
  |
  |  [if vka_rs_on()] unlocks vka_rs_mu
  |
  |  for g = 0 .. ng-1:
  |    present_one(&gi)  [gi.src = gen[g], gi.hold = hold, gi.fence = gen_pw ? it.fence : 0]
  |    vka_fps_note(shown, generated=1)
  |
  |  present_one(&it)    [it.hold = ng ? hold : game_period]
  |    1. vkAcquireNextImageKHR -> g_simg[idx]
  |    2. Scale/Present: crt_copy | sgsr_copy | fsr_copy | rot_copy | vkCmdBlitImage
  |    3. ovl_draw() (HUD overlay drawn on both real & generated frames)
  |    4. CPU prewait on V.tl >= it->fence (if pw) + vkQueueSubmit(wait g_fr[k].acq & V.tl, signal g_sdone[idx])
  |    5. VK_GOOGLE_display_timing: vkgrid_next_deadline (FG OFF) or g_last_desired + period (FG ON, >= g_refresh_ns)
  |    6. vkQueuePresentKHR -> Android SurfaceFlinger
  |    7. timing_poll() / refresh_poll()
  |  vka_fps_note(shown, generated=0)
```

---

## 2. Existing Frame Generation Entry Points, Env Vars & UI

- **Native Entry Points (`dm/gfx/vk_android/vka_framegen.c`, `vk_android.h`)**:
  - `vka_fg_frame(...)`: called once per real frame in `present_main` (`vka_present.c:1184`).
  - `nxhost_framegen_enabled()` (`vka_framegen.c:39`): lets window display policy query FG state.
  - `nxhost_framegen_set(on, multiplier, target_rate, flow_pct)` (`vka_framegen.c:41`): live updates from Java via `Native.frameGenSet`.
  - `nxhost_framegen_status(buf, n)` (`vka_framegen.c:49`): returns state (`0` off, `1` generating, `2` on/idle, `-1` unavailable) and reason string.
- **Environment Variables (`vka_framegen.c`, `vka_present.c`)**:
  - `DM_LSFG` (`0`/`1`), `DM_LSFG_MULT` (`2..4`), `DM_LSFG_TARGET` (`0` or fps), `DM_LSFG_FLOW` (`0` or `25..100`), `DM_LSFG_MIN_FPS` (`30`), `DM_LSFG_DLL`, `DM_LSFG_GEN_PREWAIT` (`1`), `DM_LSFG_DUMP` (`0`), `DM_VK_FG_REFRESH_CAP` (`1`), `DM_VK_FG_OWNFMT` (`1`).
- **UI (`Lsfg.java`, `SidePanel.java`, `MainActivity.java`)**:
  - Global `Prefs.of(c)` keys: `lsfg`, `lsfg_mult`, `lsfg_target`, `lsfg_flow`, plus `Lossless.dll` auto-discovery (`KNOWN` paths) or manual picker.
- **HUD & FPS Accounting (`vka_fps.c`)**:
  - `vka_fps_note(shown, generated)` already separates real game frames (`generated=0`) from generated frames (`generated=1`) and publishes `[base_fps, out_fps, frame_time_ms, fg_state, fg_mult, gpu_ms]` via `nxhost_fps()`.

---

## 3. Why Existing LSFG Fails on Mali-G925 Stock (`r49p1`)

In `vka_framegen.c:80-93`, `device_ok()` checks:
```c
const char *miss = !f12.shaderFloat16 ? "shaderFloat16"
                 : !f2.features.shaderStorageImageExtendedFormats ? "shaderStorageImageExtendedFormats"
                 : !f2.features.shaderStorageImageWriteWithoutFormat ? "shaderStorageImageWriteWithoutFormat"
                 : !V.null_desc ? "null descriptors (robustness2)" : NULL;
```
- **Verified Root Cause**: Mali-G925 `r49p1` reports `null_desc=0` (`VK_EXT_robustness2` `nullDescriptor` unsupported), causing `device_ok()` to immediately mark LSFG unavailable (`F.state = -1`).
- **Classification**: **Implementation convenience / descriptor-management limitation** in the LSFG C port (passing `VK_NULL_HANDLE` for unbound slots instead of a 1x1 zeroed dummy `c->blank` image). Additionally, LSFG requires a user-supplied Windows `Lossless.dll` (`DM_LSFG_DLL`), which is an external usability barrier.
- **Preservation Decision**: Keep existing LSFG (`vka_framegen.c`, `lsfg/`, `Lsfg.java`) intact as an independent upstream option.

---

## 4. Interaction with Upscalers, Display Refresh & Pacing

- **Resolution Scaling (`DM_RES_SCALE`)**: `vka_fg_frame()` receives the scaled window texture (`im->rsc`) and extracts the scaled crop (`vka_rs_rect`), generating at the scaled picture size.
- **Presentation Upscalers (`present_one`)**: `crt_copy` / `sgsr_copy` / `fsr_copy` / `rot_copy` / `vkCmdBlitImage` run *inside* `present_one()` on `it->src` (for generated frames) and `it->t` (for real frames). Thus FG currently sits **before** presentation upscaling (consistent with `DM_RES_SCALE` reduced-res rendering -> FG -> presentation upscale).
- **Display Timing & Pacing (`vka_fg_pace.h`, `vka_present.c:1106-1143`)**:
  - `vka_fg_pace_step()` deblocks `vkAcquireNextImageKHR` backpressure and caps `ng` against `vka_refresh_ns()`.
  - When `g_fg_on`, `present_one()` enforces `period >= g_refresh_ns` so generated and real frames never land on the same vsync.
  - Note: For a 30 FPS game on a 60 Hz panel (`rns ≈ 16.67 ms`), `n = 33.3 / 16.67 = 2.0` -> `fit = 1` (`x2` fits!). On a 120 Hz panel, `fit = 3` (capped by `mult=2` -> `x2`).

---

## 5. Safest ZeroFG Insertion Point

1. **Insertion Point**: Inside `vka_fg_frame()` (`dm/gfx/vk_android/vka_framegen.c`) via a modular backend router (`OFF` / `LSFG` / `ZeroFG`), backed by a self-contained C++17 bridge (`dm/gfx/vk_android/vka_zerofg.cpp` + `third_party/zerofg` or `dm/third_party/zerofg`).
2. **Why this is the safest point**:
   - **Zero impact when OFF**: returns `0` immediately; native `vkgrid_next_deadline` and native presentation remain 100% untouched.
   - **Reuses proven infrastructure**: `vka_rs_mu` crop handling, `vka_fg_pace_step()` closed-loop pacing, `vka_fps_note(shown, 1)` separate real/gen counters, `DM_LSFG_GEN_PREWAIT`, `vka_img *out[]` lifetime, and `present_one()` swapchain/overlay/display-timing path.
   - **Matches ZeroFG's exact contract**: `vka_fg_frame()` receives real frame `B` (`current`) while holding `A` (`previous`) from the prior call, records `ZeroFG::Interpolate(cb, ctx, A, B, 0.5f, out[0])` on `V.q` waiting on `V.tl >= it.fence`, and hands `out[0]` (`B - 0.5`) to `present_one()` immediately before `B`.
