# Current Status

- **Branch**: `mali-port-dev`
- **Base Checkpoints**:
  - `b55357d` — clean Milestone 4A + 4B (shader/UBO/TBUF/NARROW fixes)
  - `ab7d231` — WIP M4C.3 `bc_alias_sync` + diag traces
- **Current Working State**: **Milestone 4C Complete (uncommitted on top of `ab7d231`, ready for checkpoint commit)**:
  - Fixed `copy_bt()` in `dm/gfx/vk_android/vka_exec.c`:
    1. Added `vka_mali_sync_ro(c->src, span)` for non-BCn `CopyBufferToTexture` (`to_tex=1`) when `!vka_tex_gw_since(c->src, span, 0)` (fixes `1364x1364` `0x1` font atlas and `0x9a` UI/logo textures).
    2. Added `flush_wait_cb()` + `vka_mali_sync_from_gpu(c->src, span)` for `mali_bc_dec` `CopyBufferToTexture` when `vka_tex_gw_since(c->src, span, 0)` is true (fixes GPU-baked `0x2c` -> `copy_t2b` -> `0x46`/`0x49` player skin/face/thighs/hands).
    3. Removed unconditional `vka_mali_sync_to_gpu` from `mali_bc_dec` `copy_bt` and removed all temporary `DM_VK_M4C_DUMP` traces.
  - Verified on Xiaomi 15T Pro (`m4c-fix2` APK, `DM_VK_MALI_STAGING=1`, `DM_VK_PSO_ASYNC=0`): Main Menu, Team Selection, Select Kits UI/fonts/logos and 3D player models/skin render cleanly at 30 fps.
- **Report**: [M4C_UI_TEXTURE_REPORT.md](M4C_UI_TEXTURE_REPORT.md)
