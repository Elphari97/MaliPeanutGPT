# Next Task — Milestone 4: Root-Cause Graphics Fixes

Wait for explicit user approval before modifying runtime C/C++ files.

## Goal

Isolate and fix the three remaining verified rendering defects on Xiaomi 15T Pro without skipping draws or breaking Adreno/Turnip compatibility:
1. Dashed/striped UI squares and missing menu text.
2. Striped/noisy player skin & missing limbs on Team Select models.
3. Black 3D pitch & players in Kick Off match.

## Proposed Milestone 4 Investigation & Fix Plan

1. **Audit `mali_bc_dec` Render Targets & Sparse Texture Decoding (`vka_draw.c`, `vka_tex.c`)**:
   - Inspect `bcrt_flush()` (`vka_draw.c:525`) and `upload_sparse_parts()` (`vka_tex.c:1372+`) when `im->mali_bc_dec == 1`, as well as `vka_tex.c:1876` (`copy_t2t` skipping `g_bc_sync` when `dst->mali_bc_dec`) — directly implicated in dashed/striped UI & dynamic skin/badge textures.
2. **Audit Kick Off Match Rendering Differences vs Locker Room (`vka_draw.c`, `vka_tex.c`, `vka_shader.c`)**:
   - Check why Locker Room 3D renders while Kick Off pitch/players are black (e.g., `vka_tex_gw_tbuf` / `vka_tbuf_image_view` format/layout, `depth` plane copy, `subgroup` 1-lane rewrites in match shaders, or `vka_mali_sync_ro` missing a render-to-buffer/compute dependency).
3. **Verify Incrementally on Xiaomi 15T Pro**:
   - Fix one verified root cause at a time, rebuild with `scripts/mali_build.ps1`, and verify with device screenshot + log.
