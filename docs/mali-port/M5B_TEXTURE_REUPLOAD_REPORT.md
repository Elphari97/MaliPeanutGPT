# M5B.4 — Redundant Texture Re-upload Investigation Report

- **M5B.4 Commit**: `3466ae6` (`mali-port(m5b.4): sync all retired GPU writes before texture re-uploads in prepare`)
- **Target**: `vka_tex_prepare()` in `dm/gfx/vk_android/vka_tex.c`

## 1. Findings from Kick Off Log (`183744.log`)

- Log reported `textures re-uploaded after a GPU write into their storage: 512 (uploads that applied pending GPU writes: 92)`.
- Sample entries:
  - `texture serial 4345 16384x34 format 0x2e` (`copy 0x410d12a000+0x29a00`)
  - `texture serial 4693 16384x14 format 0x2e` (`copy 0x4115a08200+0x1b600`)
  - `texture serial 8249 64x1 format 0x1`, `serial 8253 32x1 format 0x1`
- These are Frostbite `NVN_TEXTURE_TARGET_BUFFER` (`tbuf`) / buffer-backed textures whose backing guest memory is legitimately updated by GPU `CopyBufferToBuffer` commands (`GW_COPY`) each frame, so re-upload after GPU write completion is required for correctness.
- `g_bc_sync` (`bcrt_flush`) already unrefs and clears `g_nbc_sync = 0` per `vka_tex_prepare()` pass, so it does not duplicate alias copies.

## 2. Synchronization Ordering Fix Applied (`3466ae6`)

- **Defect Found**: Inside `vka_tex_prepare()`, `vka_mali_sync_from_gpu(w->lo, w->hi - w->lo)` was previously called *inside* the same per-write loop as `upload_tracked(im, &t, cb)`. When two retired `g_gw` entries (`w0`, `w1`) wrote to different parts of the same texture `im` in one submission:
  - `i=0` synced only `w0`, then uploaded `im` (before `w1` was synced back from shadow!) and updated `im->gw_seen = g_gwseq - 1`.
  - `i=1` then synced `w1`, but skipped re-uploading `im` because `im->gw_seen >= w1->seq`.
- **Fix**: Split `vka_mali_sync_from_gpu` into a pre-pass over all retired `g_gw` entries (`w->fence && w->fence <= done`) **before** any `upload_tracked` / `upload_fill` reads `im->mem`, ensuring all completed GPU writes are in guest RAM before the single deduplicated upload per texture.
