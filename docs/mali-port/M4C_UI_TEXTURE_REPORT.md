# Milestone 4C Report: FC 27 UI, Font, Logo & Player Skin Recovery

**Date**: 2026-11-26  
**Branch**: `mali-port-dev` (on top of `ab7d231`)  
**Target**: Xiaomi 15T Pro (Dimensity 9400+, ARM Mali-G925-Immortalis MC12, Stock Vulkan 1.3.278 driver `v1.r49p1`, `DM_VK_MALI_STAGING=1`, `DM_VK_PSO_ASYNC=0`)  
**Verified APK**: `.mali-dev/artifacts/peanut-mali-gpt-0100C49025D3E000-m4c-fix2-ab7d231-dirty-debug.apk` (SHA-256 `3602652CADAA1FFFA61F1EBCD737038F4DBC9F74E7553045B5EE12C590DB9D34`)

## Symptoms Observed (Baseline `b55357d` / `ab7d231`)

1. **Missing / striped menu & pause-card text**: Main menu items, Team Selection labels, and button legends were missing or rendered as striped blocks (`1364x1364` `R8_UNORM` font atlas, NVN format `0x1`).
2. **Striped UI cards & club logos**: Team Selection UI panels and club crests (`0x9a` `B8G8R8A8_UNORM`, `0x44` `BC3_UNORM`) rendered with horizontal stripes/garbage.
3. **Corrupted player skin on Team Selection**: Atlanta United player's face and thighs showed bright green/red/yellow patches, Orlando City player's thighs were missing, and both players' hands were dark/speckled.

## Verified Root Causes

Diagnostics (`m4c-diag4`..`m4c-diag12`) isolated two independent missing synchronization paths in `copy_bt()` (`dm/gfx/vk_android/vka_exec.c`) under `DM_VK_MALI_STAGING=1`:

1. **Non-BCn `CopyBufferToTexture` (`to_tex=1`) skipped Mali shadow sync**:
   - The `1364x1364` `0x1` (`R8_UNORM`) font atlas and `0x9a` (`B8G8R8A8_UNORM`) UI/logo textures are uploaded via `copy_bt(to_tex=1)` in `dm/gfx/vk_android/vka_exec.c`.
   - `vka_addr()` resolves `c->src` to the Mali shadow `VkBuffer`, but the non-`mali_bc_dec` path never called `vka_mali_sync_ro(c->src, span)` before `vkCmdCopyBufferToImage` (or `bounce` `vkCmdCopyBuffer`). As a result, the GPU copied unsynced/stale shadow memory into the Vulkan images.

2. **CPU-decoded BCn `CopyBufferToTexture` (`im->mali_bc_dec=1`) missed GPU-written source buffers**:
   - On Team Selection, FC 27 renders/bakes player skin & detail textures into `0x2c` (`RG32UI`) images, copies them to guest buffers via `CopyTextureToBuffer` (`copy_bt`, `to_tex=0`), and immediately copies those buffers into `128x128` `0x49` (`BC4_UNORM`) and `512x512` `0x46` (`BC1_SRGB`) textures via `CopyBufferToTexture` (`copy_bt`, `to_tex=1`).
   - Because `im->mali_bc_dec` decodes BCn blocks on the CPU during command recording (`vka_cpu_read`), it read stale guest RAM before the prior GPU `CopyTextureToBuffer` had executed or synced back from the Mali shadow buffer.
   - Additionally, the `mali_bc_dec` branch previously called `vka_mali_sync_to_gpu(c->src, span)` unconditionally, which was unnecessary for CPU decode and risked overwriting GPU writes in the shadow buffer.

## Fixes Implemented (`dm/gfx/vk_android/vka_exec.c`)

- Added `flush_wait_cb()` to settle pending barriers, flush upload batches and encoder calls, submit the open command buffer, wait for GPU idle (`vka_queue_idle()`), and reopen `g_cb` cleanly.
- In `copy_bt()` (`im->mali_bc_dec` branch):
  - Removed the unconditional `vka_mali_sync_to_gpu(c->src, span)`.
  - When `V.mali_staging && vka_tex_gw_since(c->src, span, 0)`, call `flush_wait_cb()` followed by `vka_mali_sync_from_gpu(c->src, span)` before `vka_cpu_read()` + `vka_bc_decode()`.
- In `copy_bt()` (non-`mali_bc_dec` branch):
  - When `to_tex && V.mali_staging && !vka_tex_gw_since(c->src, span, 0)`, call `vka_mali_sync_ro(c->src, span)` before `vka_addr()` / `vkCmdCopyBufferToImage`.
- All changes are strictly gated on `V.mali_staging`; Adreno/Turnip (`V.mali_staging == 0`) behavior is unchanged.
- Removed all temporary `DM_VK_M4C_DUMP` diagnostic traces from `vka_exec.c`, `vka_draw.c`, and `vka_tex.c`.

## Verification

- **Device run (`m4c-fix2`, `0100C49025D3E000-20261126-182626.log`)**:
  - Main Menu and Team Selection / Select Kits UI text, fonts, club crests, kit previews, and buttons render cleanly.
  - Both 3D players (Atlanta United and Orlando City) render with clean faces, arms, hands, and thighs at 30 fps (`GPU 16.9 ms`).
- **Host tests**: `test_android_games.py` and `test_vk_android_abi.py` pass.
