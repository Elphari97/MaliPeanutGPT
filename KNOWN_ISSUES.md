# Known Issues — MaliPeanutGPT Community Preview

1. **Non-G925 Mali GPUs Unverified**: Only Xiaomi 15T Pro (Dimensity 9400+, ARM Mali-G925 `r49p1`) has been tested. Older Bifrost/Valhall GPUs (`G57/G68/G78/G610/G710/G715/G720`) may have different driver limits or rendering behavior.
2. **ClipDistance Emulation (`DM_VK_MALI_CLIP_EMU=1`) Scope Limits**:
   - Bounded to static `ClipDistance[0]`, single-sample (`samples <= 1`), no Geometry/Tessellation shaders, no `CullDistance`, and no `EarlyFragmentTests`.
   - Nonfinite `NaN` smooth-varying `ClipDistance` values are not discarded on ARM Mali `r49p1`.
3. **Demon Slayer 2 (`0100AD80208A8000`)**:
   - Requires both `ClipDistance Emulation=ON` and `Texel Buffer GPU Writeback (TBUF_GW)=ON` (validated in Gate D3 with `ZeroFG x2`; `ASTC=1 + ZeroFG x2 + TBUF_GW=1` and `FG=OFF + TBUF_GW=1` are not yet separately validated).
4. **Zelda BOTW (`01007EF00011E000`)**:
   - Requires `Mali G-buffer Recovery=ON` (`DM_VK_MALI_PASS_DUP_NULL=1`) and `Classic render passes=ON`; native gameplay averages ~24–25 FPS without FG.
5. **148 Untested Catalog Titles**: Only 5 titles have been tested on this build; remaining catalog titles are unverified.
