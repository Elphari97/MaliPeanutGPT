# M11D-0 — Cross-Game Compatibility Baseline & BOTW Trigger Record

**Date**: `2026-12-03`  
**Checkpoint**: `m11c-gbuf-validated` (`1e1aee2e`, branch `m11-operation-hyrule`)  
**APK**: `MaliPeanutGPT-0.8-m11c-gbuf-debug.apk` (`dev.nxnative.peanutmali.m9b4.test`, `153/153` profiles)  
**Device**: Xiaomi 15T Pro (`2506BPN68G`), Dimensity 9400+, ARM Mali-G925-Immortalis MC12 (`v1.r49p1-03bet0`), Stock Vulkan `1.3.278`, `DM_VK_MALI_STAGING=1`

---

## 1. Cross-Game Baseline Matrix (M11D-0)

| Title | Title ID & Version | Engine / SDK | Current Status on `0.8-m11c-gbuf` | Duplicate Attachments (`M11C dup_diag`) | Open Issues / Bottlenecks |
|---|---|---|---|---|---|
| **Demon Slayer -Kimetsu no Yaiba- The Hinokami Chronicles 2** | `0100AD80208A8000` (`Demon Slayer 2 full DLC.nup`, 26 GB; profile targets `1.80` / `v917504`) | Unreal Engine 5.3.2, SDK `16.2.3` | **Crashed at frame ~558 (`143.25 s`, `20.3 fps`)** (`221938.log`): `CRASH sig=11 addr=0x18` in `libGLES_mali.so+0x1f810f0` under severe memory pressure (`images 2080 MiB`, `1990 MiB` GPU-written un-evictable, `MemAvailable 1099 MiB`) | `passes=0 slots=0` (`PASS_DUP_NULL=1`) | **OOM / VRAM pressure** (`M9B bcprof`: `454.67 MB -> 2460.02 MB` uncompressed BCn, `DM_VK_MALI_TEX_OUTPUT=0`; `0x45` = `928.1 MB`) |
| **The Legend of Zelda: Breath of the Wild** | `01007EF00011E000` (`1.6.0` / `v786432`) | Nintendo AGL, SDK `1.8.2` | **Partially Restored** (`213803.log`, `6,917+` frames, `18.7–30.0 fps`, `0` crashes, `0` new `[RED]`) | `passes=49788 slots=99576 dropped=99576 both_active=0 neither=10796 split=0` | Localized **cyan & red/yellow overexposure** triggered after picking up first Tree Branch (see §3) |
| **Stray** | `010075101EF84000` (`1.0.0` / `v0`) | Unreal Engine 4 | **Verified on `0.8-m11c-gbuf`** (`222047.log`, `30.5–32.4 fps`, no color corruption, `0` crashes) | `passes=0 slots=0` (`PASS_DUP_NULL=1`) | Light/brightness flickering ("nháy sáng"); 1-lane subgroup LDS shuffle (`DM_VK_SHUFFLE_LDS=1`) |
| **EA SPORTS FC 27** | `0100C49025D3E000` (Frostbite `2025.1.2`) | Frostbite, SDK `22.2.0` | **Validated Kick Off** (`214549.log`, `7,710+` frames, `59.9–60.0 fps`, `GPU p50 11.1–11.7 ms`, `0` crashes) | `passes=0 slots=0` (zero dup attachments) | Pre-existing Career-mode black background flicker (deferred to separate session); 2x full-match gate pending before promoting `PASS_DUP_NULL=1` |

---

## 2. Demon Slayer (`0100AD80208A8000`) M11D-0 Findings (`221938.log`)

- **Boot & Progress**: Packed cleanly and booted to frame `558` (`143.25 s`, `20.3 fps`).
- **Duplicate Attachments**: `M11C dup_diag: passes=0 slots=0` — Demon Slayer does not share BOTW's duplicate G-buffer attachment pattern.
- **Crash Signature**: `CRASH sig=11 addr=0x18 pc=0x73742160f0 (libGLES_mali.so+0x1f810f0)` when `images` reached `2080 MiB` (`1990 MiB` GPU-written un-evictable), `placed pools 583 MiB`, `application pool 3.21 GiB`, and `MemAvailable` dropped to `1099 MiB`.
- **Primary Bottleneck**: Uncompressed BCn memory footprint (`M9B bcprof`: `454.67 MB -> 2460.02 MB`, with `0x45` alone at `928.1 MB` under `DM_VK_MALI_TEX_OUTPUT=0`). Deferred to memory/ASTC follow-up (`M9C`/OOM handling); not a G-buffer correctness bug.

---

## 3. Reproducible BOTW Trigger Recorded for M11D-1

- **Deterministic Trigger (reproduced twice)**:
  - BOTW rendering remains **normal** during initial Shrine of Resurrection exit and outdoor Great Plateau traversal **until Link picks up the first Tree Branch** near the start of the game.
  - Immediately after picking up the Tree Branch, localized **cyan** and **red/yellow** overexposure appears.
- **Three-Phase Differential Diagnosis Plan (for M11D-1, after M11D-0)**:
  1. **Phase 1 — Before picking up Tree Branch**: Clean outdoor baseline (`DM_VK_NANSCAN=1` + `M11C dup_diag`).
  2. **Phase 2 — During item acquisition animation / UI**: Capture newly activated shaders, render passes, RT formats, and NaN/Inf scan hits (`DM_VK_NANSCAN=2` if targeted FS needed).
  3. **Phase 3 — After picking up Tree Branch (equipped/held)**: Isolate whether corruption stems from item acquisition, weapon equipping, UI/effect rendering, HDR/bloom RTs, `LOAD_OP_LOAD` non-BCn RT coherence, `vk_sampler_plain`, or `slin`.
