# M9B-4 — Implementation Comparison: Gemini (`m9b4-gemini-rework`) vs Codex (`m9b4-operation-alias`)

| Dimension | Codex (`46f12d32`, `archive-m9b4-codex-rc2`) | Gemini (`6dd3cf29`, `m9b4-gemini-rework`) |
|---|---|---|
| **Unsupported Image Shapes / Errors** | Calls `abort()` on unsupported cases in `vka_tex.c` | Never `abort()`s: logs `VRED_ONCE`, counts `g_bc_alias.failures` + `fallback[]`, leaves `dst->gpu_owned` unset |
| **Block Geometry** | `vka_bc_alias_boxes` hardcoded `4x4` block assumptions | Pure-C `vka_bc_alias.h` parameterized by `(bw, bh)` + host unit tests (`t_vk_bc_alias.c`) |
| **Texture Cache Aliasing (`same_shape`)** | Not guarded — `BC3` (`0x44`) and `BC7` (`0x4D`) could alias each other over shared guest RAM | Guarded via `nvn_bc_unorm_key()` in `same_shape()`, catching & fixing the real `bc7_32x32` bug |
| **CPU Fallback Readback** | `vka_rp_bc_alias_readback(cb)` with `TRANSFER_WRITE -> HOST_READ` barrier & `vka_bc_decode_alias()` | Preserved same explicit `HOST_READ` barrier + bounded `vka_hang_ns()` fence wait + batched `vcap_hbuf` |
| **GPU Batching & WAW Ordering** | Per-region `vkCmdCopyImageToBuffer` + barrier + dispatch + `vkCmdCopyBufferToImage` | Batched all GPU `CopyImageToBuffer` -> 1 global `TRANSFER -> COMPUTE` barrier -> dispatches -> `CopyBufferToImage` with WAW overlap barriers |
| **Zero-Shared `dst` Safety** | Assumed `dst` owned memory | Explicitly calls `img_own(dst, cb)` when `dst->m.z` before alias copy |
| **Production Self-Test Coverage** | `13x7` 3-mip 2-layer + `4488x4488` (cross-CB only, no pixel coords/RGBA on fail) | Added `bc3_32x32`, `bc7_32x32` (caught `same_shape` bug), same-CB `OP_DRAW` edge-block sampling, overlapping WAW + `>8` escalation, `(px,py)`/RGBA diagnostics |
| **Device Self-Test Status** | GPU/CPU/Auto/Legacy passed Codex's cross-CB suite | GPU/CPU/Auto **7/7 PASS** (`failures=0`); Legacy OFF ran intra-CB test and directly demonstrated the old out-of-order stale-read bug |
| **FC27 Regression (`Alias ON`)** | Only Alias OFF captured (`55.75 FPS`, `5.75 W`) | Both Alias OFF (`57.56 FPS`, `5.78 W`) and Alias ON (`57.85 FPS`, `5.79 W`) captured unplugged with `0` regressions |
