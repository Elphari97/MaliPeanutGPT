# IC-A Baseline Report — Demon Slayer (`0100AD80208A8000`) Crash & Memory Audit

- **Milestone**: Operation Infinity Castle — IC-A
- **Target Title**: Demon Slayer -Kimetsu no Yaiba- The Hinokami Chronicles 2 (`0100AD80208A8000`, UE 5.3.2, `1.80` / `v917504`)
- **Primary Log**: `.mali-dev/logs/0100AD80208A8000-20261205-112045.log` (1,169 lines) & `.digest.txt`
- **Baseline APK**: `0.12-h2b-eclipse` (`dev.nxnative.peanutmali.m9b4.test`, `153/153` profiles)

---

## 1. Crash Evidence (Confirmed Identical to Historical M11D Crash)

- **Crash**: `CRASH sig=11 addr=0x18 pc=0x73742160f0 (libGLES_mali.so+0x1f810f0) lr=0x73742160cc (libGLES_mali.so+0x1f810cc)` (`SEGV_MAPERR`, read of `0x18` = NULL-struct field dereference).
- **Last Recorded State Before Crash (`112045.log:735-736`)**:
  - `memory: placed pools 595 MiB, images 2075 MiB (2403), sparse tile blocks 0 MiB, scratch 64 MiB (4 blocks): 2734 MiB`
  - `compute lane: 2 threads beside the graphics gate (DM_VK_CS_LANE)`
- **Effective Config (`112045.log:177`)**:
  - `bc_req=1 bc_eff=1 alias_req=1 alias_eff=1 tex_req=0 tex_eff=0 astc_avail=1 astc_active=0 classic_rp=1 conv_fb=0`

---

## 2. Memory Accounting (`112045.log:728-730`)

- **Image Cache Limit**: Started at `2798 MiB` (`MemAvailable 3305 MiB`), dropped to `2087 MiB` (`MemAvailable 2307 MiB`), and crashed when `images` reached `2075 MiB`.
- **Uncompressed BCn Bloat (`M9B bcprof`)**:
  - `gpu_calls=9596`, `uniq=2313`, `in=443.08MB` → `out=2412.22MB` (`mem_cur=1941.8MB`, `mem_peak=1941.8MB`).
  - Top formats: `0x45` (`920.0 MB`), `0x4e` (`549.6 MB`), `0x4d` (`337.4 MB`), `0x49` (`259.4 MB`).
  - `ASTC 4x4` was **OFF** (`astc_active=0`).

---

## 3. Ranked Hypotheses

1. **H1 (P0) — Uncompressed BCn VRAM Exhaustion**: `1,941.8 MB` of GPU-decoded RGBA8 images (`2,075 MiB` total images) exhausts Mali driver/device memory, causing an unchecked NULL-pointer allocation return (`addr=0x18`) inside `libGLES_mali.so`.
2. **H2 (P1) — Non-Evictable GPU-Written Image Lifetime**: GPU-decoded BCn images are marked GPU-written and cannot be evicted by `vka_texlimit.h` when `MemAvailable` drops.

---

## 4. ONE Targeted Next Experiment (Zero Rebuild)

- Test **`DM_VK_MALI_TEX_OUTPUT=1`** (ASTC 4x4) on Demon Slayer (`0100AD80208A8000`) using the installed `0.12-h2b-eclipse` APK to measure whether ~4x BCn VRAM compression (`~1941 MB -> ~485 MB`) prevents the `libGLES_mali.so+0x1f810f0` crash.
