# M10A — Memory Efficiency & Pressure Architecture (M10A-4)

**Date**: `2026-12-04`  
**Scope**: Audit of unified Android memory, VRAM/image budgets, Copy Mode staging cost, BCn/ASTC footprint, and 6 GB / 8 GB / 12 GB device viability.

---

## 1. Current MaliPeanutGPT Memory Mechanisms (Verified in Source)

1. **Image Cache Budget & PSI Policy (`vka_texlimit.h`, `vka_tex.c:2814-2869`)**:
   - Uses `MemTotal`, `MemAvailable`, `/proc/pressure/memory` (`some avg10`: `hold=10%`, `ease=3%`, `shrink=25%`), and `VK_EXT_memory_budget` (when present; **absent on Mali-G925 `r49p1`**).
   - **Critical Gap (`vka_texlimit.h:17`)**: `VKTL_GPU_FRAMES = 120` keeps GPU-written (`gpu_owned`) images un-evictable unless PSI `shrink` triggers, and `VKTL_FLOOR = 512 MiB` is fixed regardless of whether the device has 6 GB or 16 GB RAM.
2. **Low-RAM Profile Keys (`vka_lowram.h`)**:
   - `VKLR_MEM_TOTAL_MAX = 12 GiB` applies `low_ram_place_part_mb`, `low_ram_img_cache_max_mb`, and `low_ram_app_pool_mb`, but does **not** differentiate between `6 GB`, `8 GB`, and `12 GB` tiers.
3. **File-Backed Pools (`vka_fileback.h`, `vka_mem.c`)**:
   - Moves CPU-only / rarely-read anonymous pools to `MAP_SHARED` unlinked sparse files (`O_TMPFILE`) so the kernel drops clean pages instead of compressing into zram (`DM_MEM_FILEBACK_RAM_GB` default `9` GB).
4. **Copy Mode Staging (`vka_mem.c`)**:
   - On Mali stock drivers, every placed pool allocates a persistent shadow `VkBuffer` + `VkDeviceMemory` (`HOST_CACHED` in `M6G`, `HOST_COHERENT` in `FlowState`) **in addition to** the guest anonymous `mmap` pool, effectively doubling guest pool RSS when pools are active.
5. **Uncompressed BCn Inflation (Demon Slayer Reference)**:
   - In `M11D_CROSS_GAME_BASELINE.md`, **Demon Slayer (`0100AD80208A8000`, UE 5.3.2)** crashed at `frame 558` (`SIGSEGV addr=0x18` in `libGLES_mali.so+0x1f810f0`) while reporting `images 2080 MiB` (`1990 MiB` GPU-written un-evictable), `MemAvailable 1099 MiB`, and `M9B bcprof`: **`454.67 MB -> 2460.02 MB`** uncompressed BCn under `DM_VK_MALI_TEX_OUTPUT=0`.
   - **Note**: Memory pressure / OOM is **suspected, not conclusively proven** as the sole cause of the `libGLES_mali.so` SIGSEGV; dedicated memory-pressure telemetry and ASTC A/B testing are required.

---

## 2. Device RAM Tier Analysis (Unified Memory)

| Device RAM | Realistic OS + Driver Overhead | Available to Process (before `lmkd`) | Copy Mode Shadow + Image Cache Viability |
|---|---|---|---|
| **6 GB** | ~2.2–2.8 GB | ~2.8–3.4 GB | **High OOM risk** on UE4/UE5 & heavy Switch 2 titles without ASTC (`M9C`), `MADV_PAGEOUT`, and tighter `VKTL_FLOOR` (256 MiB). |
| **8 GB** | ~2.5–3.2 GB | ~4.2–5.0 GB | **Viable for medium titles** (FC27, BOTW, Stray) with `DM_VK_MALI_TEX_OUTPUT=1` (ASTC 4x4 saved `-358 MiB` RSS in FC27 M9C-D+) and `DM_MEM_FILEBACK`. |
| **12 GB+** | ~3.0–3.8 GB | ~7.5–8.5 GB | **Baseline verified** (`Xiaomi 15T Pro`, 11.0 GiB reported). Heavy titles (Demon Slayer) still hit `2+ GiB` image bloat without ASTC. |

---

## 3. Recommended Memory Efficiency Candidates (M10C / Post-M10B)

1. **ASTC 4x4 / 6x6 / 8x8 Expansion (`M9C-E+`)**:
   - Currently `71.2%` of FC27 BCn textures are excluded from ASTC because they live in sparse pools (`M9C-D+`). Extending ASTC transcoding safely + validating `TEX_OUTPUT=1` on Demon Slayer is the single highest-leverage VRAM/RSS reduction (`4x`–`8x` vs `RGBA8`).
2. **RAM-Tiered `vka_texlimit.h` & `vka_lowram.h`**:
   - Scale `VKTL_FLOOR` (`256 MiB` on `<= 6 GB`, `384 MiB` on `<= 8 GB`, `512 MiB` on `> 8 GB`) and lower `VKTL_GPU_FRAMES` / `DM_MEM_FILEBACK_RAM_GB` when `MemTotal <= 8 GiB`.
3. **`MADV_PAGEOUT` Reclaim for Cold Guest Textures (`BOTWRecompAndroid` `dec8130`)**:
   - Call `madvise(..., MADV_PAGEOUT)` on guest RAM backing uploaded/GPU-resident dense textures on `<= 8 GB` devices to move cold pages to zram/swap without zeroing contents.
4. **Memory-Pressure Telemetry**:
   - Log `MemAvailable`, `VmRSS`, `images`, `gpu_owned_images`, `placed_shadow`, and `scratch` on `VRED` / pre-crash periodic ticks (`DM_VK_MEMLOG`) so future crashes (like Demon Slayer) have conclusive OOM/fragmentation attribution.
