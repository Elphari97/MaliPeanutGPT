# M10C Implementation Report — Adaptive Backend Refinement & Texture Control

- **Date**: 2026-12-04
- **Branch**: `m10-operation-legacy`
- **Base Checkpoint**: `m10b-validated` (`610b2f40`, preserved intact)
- **Target Device**: Xiaomi 15T Pro (Dimensity 9400+, ARM Mali-G925 Immortalis MC12, ARM proprietary stock driver `r49p1`, Vulkan `1.3.278`, `drv_id=9(arm-prop)`)
- **APK**: `.mali-dev/artifacts/MaliPeanutGPT-0.8-m10c-texture-control-debug.apk` (`115,089,982` bytes, SHA-256 `D4A508A870E3FB445D0C82CF6AC1BAFC637F127C74F3A6C6E7B3FDD092994DFE`, `verify_apk.py` **PASS** `153/153` profiles, `153` seeds)

---

## 1. Substages Implemented

| Substage | Commit | Summary |
|---|---|---|
| **M10C-0** | `a6bebd40` | Full source audit of ASTC flags (`DM_VK_MALI_TEX_OUTPUT`), env precedence, `fb_obtain_conv()`, and upscalers; produced [M10C_IMPLEMENTATION_PLAN.md](M10C_IMPLEMENTATION_PLAN.md). |
| **M10C-1** | `f423f711` | Added per-game `Prefs.texOutput()` (`Prefs.java`), `Texture Output` UI selector (`Uncompressed (Default)` / `ASTC 4x4 (Experimental)`) directly below `BCn Alias` (`GameSettings.java`), and `DM_VK_MALI_TEX_OUTPUT` emission (`GameActivity.java`). |
| **M10C-2** | `cb487509` | Added `DM_VK_MALI_UI_REQ` / `DM_VK_MALI_OVR_SRC` precedence tracking (`GameActivity.java`) and `[mali-diag] effective:` logging (`vka_dev.c`) distinguishing requested vs effective Mali Policy, BCn decoder, BCn Alias, Texture Output, ASTC availability/activation, fallback status, and override source. |
| **M10C-3** | `b4fbc349` | Audited all `vkDestroyImageView` sites and fixed `fb_obtain_conv()` tombstone match (`used == 1`) & `g_cfbtomb` rehash accounting (`vka_draw.c`). |
| **M10C-4** | `cbd3248b` | Refined PanVK ASTC eligibility gating (`V.mali_staging || V.drv.is_arm_gpu` in `vka_tex.c` and `vka_dev.c`) and documented Operation Fidelity (SR/FG) & Operation 4W roadmap (`ROADMAP.md`, `DECISIONS.md` ADR-005). |

---

## 2. Regression Gates A–F Summary (Xiaomi 15T Pro)

| Gate | Scope | Log / Artifact | Result |
|---|---|---|---|
| **Gate A** | Per-game UI, env precedence, ASTC OFF/ON persistence, `ovr_src` | `141951`, `142549`, `143436`, `145031`, `150712`, `150835` | **PASS** — `[mali-diag] effective:` accurately reflects UI `bc_req/eff`, `alias_req/eff`, `tex_req/eff`, `astc_avail=1`, `astc_active`, and `ovr_src` (`none` / `extra_env`). |
| **Gate B** | FC27 2+ full matches stability | `142549.log`, `143436.log`, `145031.log` | **PASS** — 3 full matches (`19,006` / `29,594` / `41,868` frames), `59.03–59.51 FPS`, `0` crashes. |
| **Gate C** | Stray (~2 min smoke) | `010075101EF84000-20261204-150712.log` | **PASS** — `2,100+` presents (`frame 2099`), pace `29.3–30.5 fps` (CSV median `30.07 FPS`, `gpu_busy p50=26.30 ms`), clean exit (`[nxlaunch] stopped by the user`), `0` crashes. |
| **Gate D** | BOTW Great Plateau smoke | `01007EF00011E000-20261204-150835.log` | **PASS** — `1,528` frames, M11C `dup_diag` active (`on=1`, `passes=4468 slots=8936 dropped=8936 both_active=0`), clean exit (`[nxlaunch] stopped by the user`), `0` crashes. (Note: `40.8°C` / USB charging `chg=1` during smoke session). |
| **Gate E** | Conventional `VkFramebuffer` (`DM_VK_CONV_FB=1`) | `0100C49025D3E000-20261204-141951.log` | **PASS** — `conv_fb=1`, `frame 3570`, `59.9–60.1 fps`, `0` crashes, `0` `vkCreateFramebuffer(conv)` errors. See [M10C_FRAMEBUFFER_VALIDATION_REPORT.md](M10C_FRAMEBUFFER_VALIDATION_REPORT.md). |
| **Gate F** | FC27 ASTC A/B/C full-match benchmark | `142549` (A), `143436` (B), `145031` (C) | **PASS** — ASTC 4x4 reduces peak texture memory by **20.8%** (`1159.5` vs `1463.2 MB`, `saved=245.61MB`) and lowers avg power to `5.68 W` (`96.3 mJ/fr`) vs `6.02 W` (B) and `6.16 W` (A) at `59.03–59.51 FPS`. See [M10C_ASTC_BENCHMARK_REPORT.md](M10C_ASTC_BENCHMARK_REPORT.md). |

---

## 3. Protected Baseline & Remaining Notes

- Protected M10B APK `.mali-dev/artifacts/MaliPeanutGPT-0.8-m10b-adaptive-debug.apk` and tag `m10b-validated` (`610b2f40`) remain untouched.
- Stray and BOTW power CSVs recorded `charging=1` (`p_n=0`) due to USB connection; FC27 A/B/C power measurements were recorded unplugged (`charging=0`).
- Ready for `m10c-validated` tag.
