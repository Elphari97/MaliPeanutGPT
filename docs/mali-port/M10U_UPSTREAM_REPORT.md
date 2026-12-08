# M10U — Upstream Synchronization Report (`v0.1.10-1` → `v0.1.11-1`)

**Date**: `2026-12-04`  
**Branch**: `m10u-upstream-0111` (branched from `m10a-research-complete` `9cee25ce`)  
**Merge Commit**: `f10d5cee`  
**Upstream Tag**: `v0.1.11-1` (`663e598b3c9381410eae6ba66be1afe7dbf587ce`, `https://github.com/igawa6/peanuts-native`)  
**Preserved M11D Baseline**: `d86836e4` (`m11-operation-hyrule-complete`, APK `MaliPeanutGPT-0.8-m11d-classicrp-debug.apk`, SHA-256 `E7AEE57C...`)  
**M10U APK**: `.mali-dev/artifacts/MaliPeanutGPT-0.8-m10u-0111-debug.apk` (`115,057,210` B, SHA-256 `718950EBEE31CD0CF001F1E78EC09CAB5231C40EE0CE522F6608A2D2E1F186BF`, `verify_apk.py PASS`: `153/153` profiles, `153` seeds)

---

## 1. Upstream Diff Audit (`v0.1.10-1` → `v0.1.11-1`)

- **Total Upstream Delta**: `181` files (`+5,245 / -1,130` lines).
- **Vulkan / Mali Backend Overlap**: **Zero** changes in `vka_dev.c`, `vka_draw.c`, `vka_exec.c`, `vka_mem.c`, `vka_tex.c`, `vka_pso.c`, `vka_shader.c`, `vka_bc_gpu.c`, `vka_astc_gpu.c`, `vka_framegen.c`, `Prefs.java`, or `GameActivity.java`. `dm/gfx/nvn/` (`DMSH_CHAIN` / `DMSH_VK_CHAIN`) is unchanged.
- **Key Upstream Changes Audited**:
  1. **Memory-Efficient Game Building**: `BuildService` / `BuildQueue` / `split.py` (`42ab9402`, `1246bd35`, `5ab92f9c`, `ad194c8c`, `edd7fb74`) — optional `shader_groups`, single-pass build checks, and targeted split recovery.
  2. **Shader Discovery**: `GameSettings.java` (`9a70c629`) moves `Pack.shaderUpdateAvailable` off the main thread (`OffMain`) to prevent ANRs on slow storage.
  3. **Crash Diagnostics**: `dm/host/crash.c`, `dm/host/main.c`, `dm/host/hle_thread.c`, `dm/tools/errors.tsv`, `dm/tools/log_digest.py` (`00308296`, `f5ec724e`, `5bd49483`, `6dbb3295`) — guest thread attribution, `SIGBUS` / driver abort classification, and `errors.tsv` bundled in `assets/digest/`.
  4. **Android 12 Compatibility**: `4ab17ce1` removes API 33-only calls in kit notes and variant merge.
  5. **CRT / Overlay**: `vka_present_crt.h` / `crt.frag` adds `LCD3x` and `Dot matrix` modes (`DM_VK_CRT=4/5`); `HudSettings.java` reorders `Style` before `Preset`.

### Conflict Resolution (3 Files)
- `README.md`: Preserved MaliPeanutGPT `README.md` (`--ours`).
- `docs/env_switches.tsv`: Accepted upstream `DM_VK_CRT` and `DM_VK_CRT_LINES` descriptions.
- `android/app/src/main/java/dev/peanuts/overlay/HudSettings.java`: Kept upstream `itemBoxes` + `Style`-before-`Preset` layout while preserving MaliPeanutGPT's `"Compact (Watt)"` (`"compact"`) preset.

---

## 2. Device Smoke Validation vs. M11D Baseline (Xiaomi 15T Pro)

| Title | M11D Baseline (`0.8-m11d-classicrp`) | M10U (`0.8-m10u-0111`, Short Smoke Runs) | Status |
|---|---|---|---|
| **EA SPORTS FC 27** (`0100C49025D3E000`) | `101622.log` (`218.66s`, `54.2–57.3 fps` kickoff, `59.9–60.0 fps` menu, `0` crashes) | `0100C49025D3E000-20261204-104031.log` (`5635` frames, `53.6–60.1 fps` late windows, `56.29 fps` CSV avg, `GPU p50/p90 13.3–14.0/15.1–16.0 ms`, `classic render passes (Mali default)`, `0` crashes) | **Smoke PASS** *(2-match full run deferred due to test time)* |
| **BOTW** (`01007EF00011E000`) | `101324.log` (`293.77s`, `59.5–59.8 fps`, `3/3` Tree Branch -> `+` clean, `0` crashes) | `01007EF00011E000-20261204-104249.log` (`1415` frames, `28.9–33.4 fps` outdoor, `M11C dup_diag: 2496 passes / 4992 dropped`, `classic render passes`, `0` crashes) | **Smoke PASS** |
| **Stray** (`010075101EF84000`) | `30.5–32.4 fps`, `0` color corruption | Not launched during M10U short smoke session | **Pending** (M11D baseline preserved) |

---

## 3. Impact on M10A Architecture Audit

- Re-verified against `v0.1.11-1` (`f10d5cee`): **no changes required** to `M10A_ARCHITECTURE_AUDIT.md`, `M10A_GPU_CAPABILITY_MATRIX.md`, `M10A_DRIVER_ERRATA.md`, or `M10A_IMPLEMENTATION_PLAN.md` because `v0.1.11-1` made zero changes to `vka_dev.c`, `vka_draw.c`, `vka_mem.c`, `vka_tex.c`, or `Prefs.java`.
- **Next**: Await explicit user approval to begin **M10B** on top of `m10u-0111-validated`.
