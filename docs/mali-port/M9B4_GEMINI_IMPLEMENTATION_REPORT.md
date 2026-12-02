# M9B-4 — Implementation Report (Gemini Native Implementation)

## 1. Checkpoint Lineage

- **Base**: `m9u-0110-validated` (`d1f6faef3386e65599b509e492e75ec7d32efcd7`, upstream Peanuts Native `v0.1.10-1` / `ee7947e0`)
- **Development Branch**: `m9b4-gemini-rework`
- **Codex Archive Preserved**: `m9b4-operation-alias` (`46f12d32`, tag `archive-m9b4-codex-rc2`), doc branch `archive/m9b4-codex-docs` (`0ccad869`), local bundle & backup at `.mali-dev/backups/m9b4-codex-archive-20261202/`
- **Commits on `m9b4-gemini-rework`**:
  1. `1ae92fdb` — `mali(m9b-4): add pure-C BC alias geometry helpers and host tests`
  2. `433db0e5` — `mali(m9b-4): implement ordered GPU/CPU/Auto BCn alias sync`
  3. `12c39f94` — `mali(m9b-4): add DM_VK_BC_ALIAS_TEST production-path selftest suite`
  4. `043ed9b5` — `mali(m9b-4): fix selftest BC3 stack overflow and materialize alias dst`
  5. `6dd3cf29` — `mali(m9b-4): prevent same_shape from aliasing distinct Mali BCn formats`

## 2. Modified & Added Files

| File | Change Summary |
|---|---|
| `dm/gfx/vk_android/vka_bc_alias.h` | Pure-C helpers: `vka_bc_alias_mip_dim`, `vka_bc_alias_clip`, `vka_bc_alias_px_to_blk`, `vka_bc_alias_queue_add` |
| `dm/gfx/tests/t_vk_bc_alias.c` | Host unit tests for clipping, edge blocks, mip tails, non-block-aligned expansion, `>8` rect escalation, `4488x4488` tiling |
| `dm/gfx/tests/Makefile` | Added `t_vk_bc_alias` target |
| `dm/gfx/vk_android/vka_bc_dec.h` / `.cpp` | Added `vka_bc_decode_alias(..., int dst_snorm)` with `BC1_RGB` `A=255` and `SNORM` `A=127` normalization |
| `dm/gfx/vk_android/vka.h` | Added `int pool` to `vka_tex_bc_sync_reads_pending` / `flush_reads`, `vka_rp_bc_alias_readback`, `vka_tex_bc_prof_dump`, `vka_tex_bc_alias_stats` |
| `dm/gfx/vk_android/vka_exec.c` | Added `vka_rp_bc_alias_readback(cb)` with unconditional `TRANSFER_WRITE -> HOST_READ` barrier, `vka_up_flush()`, bounded `vka_hang_ns()` fence wait, and CB re-begin/switch |
| `dm/gfx/vk_android/vka_draw.c` | Passed `pool = (V.mali_staging && VKA_ENV("DM_VK_MALI_BC_ALIAS", 0))` to `bc_sync_reads()` |
| `dm/gfx/vk_android/vka_tex.c` | Added `mali_bc_alias_ordered_locked()`, `g_bc_alias` atomic counters (`M9B-4 alias profile`), dynamic `g_bc_sync` growth (`>64`), zero-shared `img_own`, WAW overlap barriers, `nvn_bc_unorm_key()` guard in `same_shape()`, and `bc_alias_match` `!src->mali_bc_dec` guard |
| `dm/gfx/vk_android/vka_ctl.c` & `docs/env_switches.tsv` | Registered `DM_VK_MALI_BC_ALIAS` (live, default `0`) and `DM_VK_BC_ALIAS_TEST` (restart, default `0`) |
| `dm/gfx/vk_android/vka_selftest.c` | Added `mali_bc_alias_selftest()` gated by `DM_VK_BC_ALIAS_TEST=1` |

## 3. Root-Cause Bugs Found & Fixed During Testing

1. **Pre-Gemini Failure Analysis (`selftest-20261202-195401.log`)**:
   Captured before modifying the device. The user ran *Graphics self-test* without `DM_VK_BC_ALIAS_TEST=1` and with `DM_VK_PSO_ASYNC=2` in `env.txt`. That ran upstream `nxhost_vk_selftest(600)`, failing on `!placed`, skipped frame-0 draws under async PSO, and `int_rt FS_COMPAT uint->R32_SINT` (`returned 3: FAIL`), unrelated to M9B-4 alias sync.
2. **Selftest BC3 FORTIFY Stack Overflow (`043ed9b5`)**:
   `st_alias_make_block` passed `out + 8` recursively into a 16-byte `memset` for `NVN_FORMAT_RGBA_DXT5`; fixed via local `cblk[16]` + `memcpy(..., 8)`. Also materialized lazy `dst` images via an initial draw before `OP_COPY_T2T` in Subtests 1–4.
3. **Genuine Mali Texture-Cache Aliasing Bug Caught by `bc7_32x32` (`6dd3cf29`)**:
   In `selftest-20261202-215326.log`, `bc7_32x32` reused the lingering `bc3_32x32` (`0x44`) `mali_bc_dec` image on `alias_mem` because `same_shape()` only checked `a->f.vk == f->vk`, and both `BC3` and `BC7` map to `VK_FORMAT_R8G8B8A8_UNORM`. Added `nvn_bc_unorm_key()` check in `same_shape()`.
4. **Test-Device Save Folder Ownership Fix**:
   Cleaned stuck `shell`-owned `m9b4-test-saves/0100C49025D3E000.{new,work,pend2,lock}` leftover from an earlier session by promoting the complete `u0_a556`-owned `0100C49025D3E000.new` directory cleanly.

## 4. APK Build

- **Artifact**: `.mali-dev/artifacts/MaliPeanutGPT-0.7-m9b4-gemini-rc1-debug.apk`
- **Size**: `129,021,005` bytes
- **SHA-256**: `49028D6D2C16C97EA9662AC4C9DA93720B7F4CC814EBA3991E632DF744AAD4DF`
- **Package / Identity**: `dev.nxnative.peanutmali.m9b4.test`, `versionName=0.7-m9b4-gemini-rc1`, `Generic host: True`
- **`verify_apk.py`**: `PASS` (`Profiles: 153/153`, `Seeds: 153`)
