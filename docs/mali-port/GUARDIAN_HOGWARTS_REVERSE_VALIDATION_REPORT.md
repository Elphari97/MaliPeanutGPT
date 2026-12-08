# Guardian — Hogwarts Legacy Reverse Validation Report

- **Date**: `2026-12-07`
- **Investigation Mode**: Read-only (no source, APK, cache, or device setting modifications)
- **Title**: Hogwarts Legacy (`0100F7E00C70E000`)
- **Build**: `0.22.0-guardian` (`commit cdc9963ffab1+dirty`, `Mali-G925-Immortalis MC12`, `v1.r49p1-03bet0`)
- **Verdict**: **`GUARDIAN SETTINGS BUG`** *(UI toggle and effective backend settings disagreed due to stale `DM_VK_CLASSIC_RP=0` in `Extra environment` overriding the UI toggle; NOT a `RECOMMENDATION OVERRIDE BUG`, NOT a `BACKEND FALLBACK`, and NOT `HISTORICAL REGRESSION RESOLVED`.)*

---

## 1. Runtime Log & Persisted State Evidence

Inspected `.mali-dev/diagnostics/guardian/hl_reverse/launcher.xml` and logs `0100F7E00C70E000-20261207-152249.log` (`624` lines) & `0100F7E00C70E000-20261207-152413.log`:

| Layer | Observed Value | Source |
|---|---|---|
| **Persisted UI Pref** | `vk_classic_rp@0100F7E00C70E000 = 'false'` *(and when toggled ON, `settingsEnv` emits `DM_VK_CLASSIC_RP=1`)* | `launcher.xml` |
| **Persisted `Extra environment`** | `DM_VK_CLASSIC_RP=0`, `DM_VK_TBUF_GW=1`, `DM_VK_TBUF_COPY=0`, `DM_VK_DISPATCH_ORDER=0`, `DM_VK_UBWC_RAWVIEW=1` | `launcher.xml` (`env@0100F7E00C70E000`) |
| **Launcher-Resolved ENV** | `[nxlaunch] env DM_VK_CLASSIC_RP=0` + `[nxlaunch] [adv] DM_VK_CLASSIC_RP=0 (Extra environment)` | `152249.log`, `152413.log` |
| **Effective Backend State** | `[dm] [vk] [mali-diag] effective: bc_req=1 bc_eff=1 alias_req=1 alias_eff=1 tex_req=1 tex_eff=1 astc_avail=1 astc_active=1 astc_fb=none classic_rp=0 conv_fb=0` | `152249.log`, `152413.log` |
| **Actual Vulkan Rendering Path** | **Dynamic Rendering (`classic_rp=0`)** — Classic Render Pass was NOT active | `152249.log`, `152413.log` |
| **Other States** | `TBUF_GW=1` (`tbuf gw:` active), `clip-emu effective=0`, `dup_null=0`, `BCn=GPU(1)`, `Alias=ON(1)`, `ASTC=ON(1)` | `152249.log`, `152413.log` |
| **Result** | Clean boot/exit (`[nxlaunch] stopped by the user`), `0` crashes | `152249.log`, `152413.log` |

---

## 2. Historical HL-R1 Comparison

- **Historical Failing Builds** (`HL_R1_HOGWARTS_REGRESSION_PROMPT.md`):
  - `0.8` (`642f3740023c`, M11C): PASS (`1,133` frames over `222.39s`).
  - `0.9` (`9b31d26739b1`, FM-B), `0.11` (`19b80a045f32`), `0.20` (`a8969569c047`): FAIL with `SIGSEGV (11)`, fault address `0x10`, `PC=libGLES_mali.so+0x92ca30`, `LR=libGLES_mali.so+0x92ca0c`, host-side replay thread waiting for command encoder around record 16.
- **Why Current Guardian Build Did Not Crash**:
  - Because `Extra environment` (`env@0100F7E00C70E000`) carried `DM_VK_CLASSIC_RP=0` from prior testing, `GameActivity.dedupEnv()` resolved `DM_VK_CLASSIC_RP=0`, so the backend ran **Dynamic Rendering (`classic_rp=0`)** — the exact workaround that avoids the historical Classic Render Pass crash!
  - Therefore, the historical `classic_rp=1` crash has **NOT** been tested or disproven on `0.22.0-guardian` yet.

---

## 3. Controlled Reverse Validation Matrix (For Project Owner)

*(Note: To genuinely test **B** and **D** with `classic_rp=1`, `DM_VK_CLASSIC_RP=0` in `Extra environment` must either be cleared manually or fixed via approved code migration first.)*

| Test | Pre-Condition / Action | Expected `classic_rp` | Required Verification |
|---|---|---|---|
| **A** | `Classic render passes = OFF` + `Keep My Current Settings` (with `DM_VK_CLASSIC_RP=0` or explicit `OFF`) | `classic_rp=0` (Dynamic Rendering) | Log shows `classic_rp=0`; clean boot & gameplay |
| **B** | `Classic render passes = ON` (no stale `DM_VK_CLASSIC_RP=0` in `Extra environment`) + `Keep My Current Settings` | `classic_rp=1` (Classic RP) | Log shows `classic_rp=1`; verify whether historical `SIGSEGV (0x10)` reproduces |
| **C** | Start from `Classic render passes = ON`, open `Recommended Settings` → `Use Recommended Settings` | `classic_rp=0` (Dynamic Rendering) | Confirm UI flips to OFF and log shows `classic_rp=0` |
| **D** | After **C**, manually toggle `Classic render passes = ON` and full-restart game | `classic_rp=1` (Classic RP) | Confirm log shows `classic_rp=1` and test stability |

---

## 4. Recommendation Assessment

- **Do NOT remove** Hogwarts Legacy's `Classic Render Pass: OFF (Dynamic Rendering)` recommendation (`0100F7E00C70E000`), because `classic_rp=1` was never actually exercised in `152249.log` / `152413.log`.
- Await Project Owner approval to resolve the `Extra environment` vs UI toggle conflict before running Tests **B** and **D**.
