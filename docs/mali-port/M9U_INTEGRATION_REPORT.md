# M9U Integration Report — Peanuts Native `v0.1.10-1`

- **Date**: `2026-12-02`
- **Branch**: `m9u-upstream-0110` (from `m9b-3` / `6856276c`)
- **Integrated Upstream**: `v0.1.10-1` (`ee7947e0`, previously `v0.1.9-1` / `21d82420`)
- **APK**: `MaliPeanutGPT-0.7-m9u-0110-debug.apk` (`114,900,981` bytes, SHA-256 `E7C120F90786B647EE928F767E3A90249743A3E917113B7BD934297979A2AE04`, `verify_apk.py PASS`: `153/153` profiles, `153` seeds, `libnxhost.so`, `9/9` native packer libraries)

---

## 1. Major Upstream Improvements Integrated
- **153-Title Catalog**: Expanded from `87` to `153` supported titles (`peanuts/release-titles.txt`, `dm/games/`, `.profile.bin` + `.seed`).
- **Vulkan & Replay Optimizations**: `vka_ub_defer.h` deferred UBO coalescing & memoization, `gwf` 64-KiB chunk bloom filter for `g_gw`, single-pass `make_images`, single-pass `DM_VK_PUSH_DELTA`, `zrt_attach`, `vka_imgdecl.h` declared shader image views, `vka_sparse_plain.h`, `vka_present_sgsr.h` (`DM_VK_PRESENT_SGSR`), `vka_guest.c` / `vka_gl.c`, Transform Feedback barrier scoping, dirty-rect BC alias sync (`bc_sync_flush_locked`).
- **Host / HLE / Packer**: `NspDirect` stage 2 (uncompressed NSP/XCI launch without `.nup` copy), `PN_LOCK_SPIN` (**off by default**), native-wait thread pausing, `libdmsh_spvn.so` (native SPIR-V post-passes, `DMSH_VK_CHAIN` `c1eff1d2d8c1` -> `67daf7a35f16`, `DMSH_VK_ABI` `288a138fa7d1`), `libdmsh_rwspin.so`, `libunoodle.so`, mod kits & cheat hardening (`mistel`).

---

## 2. Conflict Resolution Summary
- Used `v0.1.9-1` (`21d82420`) as the 3-way base for `git merge-file`, resolving `181` unmodified-by-Mali files directly to `v0.1.10-1` (`176` updated + `5` upstream-deleted) and leaving only `11` genuine content-conflict files:
  - `vka_tex.c`: Preserved `V.mali_staging`, `gw_add_locked` `nvn_sparse_run` physical-range tracking, `g_gw_epoch`, `gw_content_slice()`, `vka_tex_gw_reconcile_done`/`vka_mali_auth_reconcile`, M9B-3 `upload_()` / `upload_sparse_parts()` GPU BCn, and added `if (dst->mali_bc_dec) { mali_bc_alias_sync_locked(cb, src, dst); continue; }` inside upstream's new `bc_sync_flush_locked()`.
  - `vka_draw.c`: Preserved `MALI_SW_CACHE` (updated `UB.seq` -> `UB.q.seq`), `MALI_PUSH_DELTA` (`|| V.mali_staging` in upstream's single-pass fast path), `MALI_TBDR_OPT` (`STORE_OP_DONT_CARE`), `MALI_RS_COMPUTE` (`rs_fs_storage_ok` + `vka_tex_rs_storage_keep`), `bcrt_flush` Mali shadow copy-back, `vka_nan_on()` float-format filter, and `M6E` indirect `vka_tex_gw_sync_cpu_to_gpu_src` alongside upstream's `vka_ub_defer.h`, `zrt_attach`, `vka_imgdecl.h`, and `bc_sync_reads`.
  - `vka_exec.c`: Preserved `MALI_BAR_OPT` (`mali_xfer_barrier`), `copy_bt` GPU BCn (`M9B-3`), and merged upstream `vka_img_written_rect` + `if (!n) break;` in `OP_UPDATE_UB`.
  - `vka.h`, `vka_ctl.c`, `vka_dev.c`, `vka_tbuf.c`, `build.gradle`, `CMakeLists.txt`, `docs/env_switches.tsv`, `README.md`: Semantic union preserving all Mali/BCn and upstream symbols/switches.
  - `vka_bc_gpu.c`: Untouched; M9B-3 global `VkMemoryBarrier(COMPUTE_SHADER_BIT -> TRANSFER_BIT | HOST_BIT)` preserved.
  - `GameActivity.java`: Preserved `Experimental Mali Support` / `Continue` notice.

---

## 3. FC27 Verification on Xiaomi 15T Pro (`1.0x`, `Balanced`, `60 FPS`, unplugged)

### Smoke Tests (`0.7-m9u-0110`, `DM_VK_BC_PROF=1`, `0` visual glitches, `0` new `[RED]`)
- `CPU` (`mode=0`): `39,884` CPU calls (`4,537.7 ms`), `0` GPU calls, `game` `52.96 FPS`.
- `GPU` (`mode=1`): `0` CPU calls, `40,235` GPU calls (`6,583` batches, `0` fallbacks, `478.1 ms` `gpu_rec`, `s16=0 s33=0`), `game` `54.56 FPS`.
- `Auto` (`mode=2`): `33,245` CPU calls (`800.0 ms`) + `3,759` GPU calls (`272.2 ms` `gpu_rec`), `game` `55.68 FPS`.

### Full-Match Comparison (`GPU` mode, `593.1s`, `33,299` frames, start `38.1°C -> 42.7°C` peak)

| Metric | `M8B Final` (`560s`, CPU BCn) | `M9B-3` (`GPU` short run) | `M9U` (`0.7-m9u-0110`, `GPU`, `593.1s`) |
|---|---|---|---|
| **Gameplay Avg FPS (`>=45`)** | `58.72` (`43.5` 1% low) | — | **`58.95`** (**`46.84`** gameplay 1% low) |
| **All-Session Avg FPS (`game`)** | `56.54` | `55.14` (`9.36` 1% low) | **`56.02`** (`10.41` 1% low) |
| **Frame Time `p99` (`game`)** | — | `42.42 ms` | **`32.53 ms`** |
| **Hitches `>40/50/66/100ms`** | — | `46/22/10/8` (`3,599` fr) | **`136/83/44/33`** (`33,299` fr = `4.08` `>40ms`/1k fr) |
| **GPU Busy `p50 / p95`** | `12.31 / 15.26 ms` | — | **`11.95`** / `15.91 ms` |
| **CPU Recording** | — | — | `15.41 ms/frame` |
| **BCn Processing** | CPU (~`4.5s`) | `37,243` GPU (`487.9 ms` `gpu_rec`, `0` fb) | **`39,288` GPU (`362.6 ms` `gpu_rec`, `s16=0 s33=0`, `0` fb)** |
| **Gameplay Power / Energy** | `5.95 W` / `101.3 mJ/fr` | — | **`5.93 W`** / **`100.6 mJ/fr`** (`5.81 W` sess, `8.28 W` pk) |
| **Memory (`BCn cur / peak`)** | — | `1,363.2 / 1,367.0 MB` | `1,411.6 / 1,456.9 MB` (`temp_peak 14.06 MB`) |
| **Crashes / New `[RED]`** | `0` / `0` | `0` / `0` | **`0` / `0`** |

- **`PN_LOCK_SPIN` Audit**: Verified off by default (`0` unless `PN_LOCK_SPIN` env var is set); left disabled to avoid extra CPU power/thermals on Mali.
