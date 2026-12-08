# M11 — Operation Hyrule Closeout Report

Date: `2026-12-04`  
Branch: `m11-operation-hyrule`  
Final M11 Tags: `m11d-classic-rp-validated`, `m11-operation-hyrule-complete`  
Preserved Verified APK: `.mali-dev/artifacts/MaliPeanutGPT-0.8-m11d-classicrp-debug.apk`  
APK SHA-256: `E7AEE57C1D9983B1D7514B8128A2EFF599E11B46DBCFF7EAE1271777B43AA1A5`  
Target Device: Xiaomi 15T Pro (`2506BPN68G`, Dimensity 9400+, ARM Mali-G925-Immortalis MC12, Stock Vulkan `1.3.278` `v1.r49p1-03bet0`)

## 1. Executive Summary

**Operation Hyrule (M11)** is closed within its current scope. Shared Mali rendering correctness fixes restored 3D rendering in **The Legend of Zelda: Breath of the Wild (`01007EF00011E000`)**, resolved non-deterministic post-menu NaN/overexposure and black flicker, confirmed **Stray (`010075101EF84000`)** clean color rendering, and preserved **EA SPORTS FC 27 (`0100C49025D3E000`)** on the stock Mali-G925 driver.

## 2. Checkpoints & Delivered Fixes

| Checkpoint | Scope | Key Change | Verification |
|---|---|---|---|
| `m11b-bcrt-validated` | M11B | Fixed `bcrt_attach()` / `bcrt_flush()` (`vka_draw.c`, `vka_tex.c`) so Mali-decoded BCn render targets use `im->img` and clear `addr_fail` (`4 -> 0`) | BOTW & FC27 short regression ([M11B_BCRT_REPORT.md](M11B_BCRT_REPORT.md)) |
| `m11r-research-complete` | M11R | Audited `BOTWRecompAndroid`, `TOTKDroid`, `xendroid-mali` | [M11R_RESEARCH_REPORT.md](M11R_RESEARCH_REPORT.md) |
| `m11c-gbuf-validated` | M11C | Added `DM_VK_MALI_PASS_DUP_NULL=0/1` (default `0`) duplicate color-attachment deduplication (`vka_draw.c`) + `M11C dup_diag` | BOTW Shrine/Great Plateau 3D restored (`99,576/99,576` dropped, `0` crashes); FC27 Kick Off clean ([M11C_GBUFFER_REPORT.md](M11C_GBUFFER_REPORT.md)) |
| `m11d-classic-rp-validated` | M11D | Cross-game baseline + defaulted `vka_classic_rp()` to `1` on Mali (`V.driver_id == VK_DRIVER_ID_ARM_PROPRIETARY \|\| V.mali_staging`) while preserving `DM_VK_CLASSIC_RP=0/1` overrides and Adreno/Turnip (`def=0`) | BOTW Tree Branch -> `+` -> back-out `3/3` clean (`101324.log`); FC27 Kick Off clean (`101622.log`, `classic render passes (Mali default)`, `59.9–60.0 fps` menu / `54.2–57.3 fps` kickoff, `0` crashes) ([M11D_BOTW_REPORT.md](M11D_BOTW_REPORT.md)) |

## 3. Known & Unresolved Issues (Deferred)

1. **BOTW terrain / idle foot-clipping anomaly (Known Issue)**: Link's feet appear submerged when standing still on green terrain surfaces (stone surfaces do not exhibit this behavior; refers to terrain, NOT cuttable 3D grass). Root cause unknown; out of M11 scope and deferred.
2. **Demon Slayer (`0100AD80208A8000`, UE 5.3.2 `1.80`) crash (Unresolved — Deferred to Memory Milestone)**: Crashed at `frame 558` (`143.25 s`, `20.3 fps`) with `CRASH sig=11 addr=0x18 pc=0x73742160f0 (libGLES_mali.so+0x1f810f0)` while reporting `images 2080 MiB` (`1990 MiB` GPU-written un-evictable), `MemAvailable 1099 MiB`, and `M9B bcprof` `454.67 MB -> 2460.02 MB` uncompressed ([M11D_CROSS_GAME_BASELINE.md](M11D_CROSS_GAME_BASELINE.md)). Memory pressure / OOM is **suspected, not conclusively proven**, and requires dedicated memory-budget investigation in a future memory milestone.
3. **Extended FC27 Classic RP vs Dynamic Rendering Regression (Required Follow-up)**: Current FC27 verification on `0.8-m11d-classicrp` is a Kick Off quick regression (`101622.log`, `218.66 s`, `59.9–60.0 fps` menu / `54.2–57.3 fps` kickoff, `0` crashes, `0` dup hits). Extended full-match A/B regression comparing `DM_VK_CLASSIC_RP=1` (Mali default) vs `DM_VK_CLASSIC_RP=0` for performance, power (`W`), thermal trajectory, and long-session stability remains required before final release sign-off.
4. **LSFG Restoration & ZeroFG Investigation**: Moved to **Operation Fidelity** (post-M10).
5. **Pending Upstream Hotfixes**: Upstream Peanuts Native `v0.1.10-1` (`ee7947e0`, `153/153` profiles) was integrated in M9U (`m9u-0110-validated`); no separate upstream remote is configured in local git (`origin` points to `Elphari97/peanuts-native-mali`). Any future upstream hotfixes will be audited and integrated as an independent checkpoint.
6. **Preserved Overrides**: `DM_VK_CLASSIC_RP=0/1` and `DM_VK_MALI_PASS_DUP_NULL=0/1` (default `0`) remain intact and reversible.
