# Known Issues — MaliPeanutGPT Community Preview 1

Community compatibility reports and bug reports will directly guide future development (including **Operation Hyrule III** for BOTW performance, **Operation Legacy M10D** for broader Mali GPU support, and **Operation Synergy**).

1. **Non-G925 Mali GPUs Unverified**:
   Only Xiaomi 15T Pro (MediaTek Dimensity 9400+, ARM Immortalis-G925 MC12, stock Vulkan `r49p1`) has been physically tested. Older Bifrost and Valhall Mali GPUs (`G57`, `G68`, `G78`, `G610`, `G710`, `G715`, `G720`) are unverified and may have different driver limits or rendering behavior.
2. **Third-Party Custom Drivers (PanVK) Unverified**:
   Custom drivers (`FristOneRR-Panvk-Driver`, `panvk-kbase-android-g925-release`) are optional third-party projects. Stock-driver validation does not guarantee custom-driver stability.
3. **ClipDistance Emulation (`DM_VK_MALI_CLIP_EMU=1`) Scope Limits**:
   - Bounded to static `ClipDistance[0]`, single-sample (`samples <= 1`), no Geometry/Tessellation shaders, no `CullDistance`, and no `EarlyFragmentTests`.
   - Nonfinite `NaN` smooth-varying `ClipDistance` values are not discarded on ARM Mali `r49p1`.
4. **Demon Slayer: The Hinokami Chronicles 2 (`0100AD80208A8000`)**:
   - Requires both `ClipDistance Emulation=ON` and `Texel Buffer GPU Writeback (TBUF_GW)=ON`.
   - Validated in Gate D3 with `ZeroFG x2` (`~27.6` native → `~60.2` presented FPS); other combinations such as `FG=OFF + TBUF_GW=ON` or `ASTC=ON + ZeroFG x2 + TBUF_GW=ON` are not yet separately validated for flicker.
5. **The Legend of Zelda: Breath of the Wild (`01007EF00011E000`)**:
   - Requires `G-buffer Recovery=ON` (`DM_VK_MALI_PASS_DUP_NULL=1`) and `Classic render passes=ON`.
   - Native gameplay averages ~24.51 FPS without Frame Generation; further performance optimization is planned for Operation Hyrule III.
6. **Hogwarts Legacy (`0100F7E00C70E000`)**:
   - Use **Dynamic Rendering** (`Classic render passes=OFF`). Historical builds exhibited a `SIGSEGV` in `libGLES_mali.so` with `Classic render passes=ON`.
7. **Clean Installation & Shader Rebuild Required**:
   - Upgrading from older experimental builds requires uninstalling the old APK (after backing up saves), installing Community Preview 1, and rebuilding shaders from scratch.
8. **148 Untested Catalog Titles**:
   - Only 5 of 153 catalog titles have been tested on this build; the remaining 148 titles are unverified.
