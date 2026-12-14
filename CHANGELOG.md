# Changelog — MaliPeanutGPT

## `0.22.0-community-preview.2` (`community-preview-2`) — Locked G5B Mali Baseline & `v0.2.1-1` Sync
- **Locked G5B Mali Vulkan Baseline**: Defaulted `DM_VK_MALI_HOST_CACHED=0`, `DM_VK_MALI_VIDX_MEMO=1`, `DM_VK_MALI_RP_BAR_NARROW=1`, `DM_VK_CHUNK_PASS=600`, `DM_VK_ENC_SPIN=20`, `DM_VK_MALI_SW_HASH_OPT=1`, and Phase F Bloom/binary-search invalidation on Mali staging (lowering CPU recording latency, cache flush overhead, and SoC thermals across *BOTW* and *FC 27*).
- **Peanuts Native `v0.2.1-1` Sync (`153 -> 198` Profiles)**: Added `+45` new release game profiles (with `zero_u8` FPSLocker support and native-Vulkan `no nvn shaders` packaging), null memory callback fault hook (*SSB Adventure*, *Mario Tennis Aces*), 64 KB `StandardAllocator` alignment (*13 Sentinels*, *Unicorn Overlord*), UTF-8 `InlineKeyboard` support (*MH Stories 2*), `nvnQueueResetMemoryUsageCounts` no-op, and `:pack` worker Scudo OOM step-down, while preserving existing MaliPeanutGPT UI, saves, and `DMSH_CHAIN` (`f36b2a1bcf19`).

## `0.22.0-community-preview.1` (`community-preview-1`) — Operation Guardian, Community Preview & Compliance
- **Operation Guardian**: Added **Mali Compatibility** (`Texel Buffer GPU Writeback`, `G-buffer Recovery`, `ClipDistance Emulation`), simplified `BCn Alias` & `ASTC Compression` to ON/OFF toggles, added data-driven **Recommended Game Profiles** (`RecommendedProfiles.java`), cleaned up Mali Driver UI (hiding Adreno/Turnip repos on Mali, adding PanVK links), and fixed the `Extra environment` vs UI toggle precedence bug (`Prefs.clearEnvKey()`).
- **Community Preview 1**: Applied official `MaliPeanutGPT` branding, rounded `48×48 dp` in-app logo, `MaliPeanutGPT-0.22.0-community-preview.1-dev` build identity, GitHub Issue Templates, and clean-installation guidance.
- **Operation Compliance & Chronicle**: Added `MaliPeanutGPT-CommunityPreview-1-source-08647d5c.tar.gz` (`community-preview-1-src-08647d5c`), updated `android/NOTICE.md`, fixed `wiki/` release links, removed 128 inherited upstream screenshots from `docs/images/`, and published full PASS/FAIL research chronicle.

## `0.21.1-icg19-clipemu` (`ic-g19-validated`) — Operation Infinity Castle Closure
- Implemented pure-C11 capability-gated SPIR-V `BuiltIn ClipDistance[0]` lowering (`vka_spvpatch.c`, `19/19` `spirv-val` PASS) behind `!V.clip_dist && DM_VK_MALI_CLIP_EMU=1` (default `0`).
- Passed Gates A–D on Xiaomi 15T Pro (`FC27` 57.74 FPS / 5.07 W, `BOTW` 24.51 FPS, `Stray` 29.65 FPS, `Demon Slayer 2` D3 256/256 PSOs, 0 flicker with `TBUF_GW=1` + `ZeroFG x2`).

## `0.12` (`h2a-writeback-validated`, `h2b-eclipse-validated`) — Operation Hyrule II & Eclipse
- **H2A**: Registered `vka_tex_writeback()` linear RT copy-backs in `g_gw` on Mali (`DM_VK_WB_MALI_SYNC=1`), fixing BOTW Link feet-sinking; finalized `ZeroFG` as sole user-facing FG engine.
- **H2B (Operation Eclipse)**: Defaulted `DM_VK_TBUF_GW=0` on Mali (`tbuf_gw_on()`), eliminating Stray & FC27 lighting flicker.

## `0.9`–`0.11` (`fidelity-*`) — Operation Fidelity (ZeroFG, FluidMotion, TSR, Fusion)
- Integrated `ZeroFG` (`vka_zerofg.cpp`) with 120 Hz pacing (`DM_VK_FG_GRID=1`), FluidMotion (`40/45/50→60`), spatial True Super Resolution (`FSR 1`, `SGSR 1`), and verified `Render → ZeroFG → SR → Present` fusion.

## `0.8` (`m10b-validated`, `m10c-validated`, `m10u-0111-validated`, `m11-*`) — Operation Hyrule & Legacy
- Integrated upstream Peanuts Native `v0.1.11-1` (`663e598b`, `153/153` profiles).
- **M11C / M11D**: Added `DM_VK_MALI_PASS_DUP_NULL` (BOTW G-buffer recovery) and defaulted `DM_VK_CLASSIC_RP=1` on Mali.
- **M10B / M10C**: Added capability-driven `vka_drv_info` policies (`Auto`, `Compatibility`, `Balanced`, `Performance`) and `Texture Output` UI.

## `0.7` (`m9u-0110-validated`, `m9b4-*`, `m9c-*`) — Upstream `0.1.10-1`, GPU BCn, Alias & ASTC
- Integrated Peanuts Native `v0.1.10-1`, GPU/CPU/Auto BCn decoding, ordered BCn Alias sync (`mali_bc_alias_ordered_locked`), and GPU compute ASTC 4x4 transcoding (`-248` to `-267 MB` BCn VRAM in FC27).

## `0.1`–`0.6` (`M1`–`M8B`) — FirstKickoff, FlowState & Performance Recovery
- **M1–M5E**: Proved zero-copy placed maps unsupported on stock Mali-G925 `r49p1`; fixed Copy Mode `vpool` sync, `vka_mali_sync_from_gpu()`, `vka_tbuf.c` lifetime, and `NaN-scan` format-alias filter, curing `0x250002c2` MMU faults.
- **M6–M8B**: Added `HOST_CACHED` staging, `DM_DIRTY_CHUNK=1`, `gw_row_opt`, `sw_cache`, `M6G` 60 FPS unlock, and `PowerMonitor` telemetry (~58–59 FPS, ~5.9 W in FC27).
