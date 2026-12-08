# MaliPeanutGPT — Development Chronicle (PASS & FAIL Scientific History)

> *"At the end of the day, the goal is to enjoy playing games, not to compete over which emulator is better."*

## 1. Origins: One Goal on a Stock Mali Phone
MaliPeanutGPT began with a non-IT developer (a neonatal doctor in Vietnam, **Elphari97**) trying to play **EA SPORTS FC 27** (`0100C49025D3E000`) on a **Xiaomi 15T Pro** (MediaTek Dimensity 9400+, **ARM Immortalis-G925 MC12**, stock Vulkan `1.3.278` `v1.r49p1-03bet0`) without root or custom drivers.

## 2. Timeline of Breakthroughs & Setbacks

### 2.1 Capability Probe & Copy-Mode Foundation (`M1`–`M5E`)
- **M1 (`3d42b0e`, FAIL/SUPERSEDED)**: Initial FC27 run showed only the 2D radar/HUD, black pitch/players, and fatal Mali MMU faults (`GROUP_ERROR_FATAL status(0x250002c2)`).
- **M2 (`milestone2-probe`, FAIL — Decision Gate)**: Probed `vkMapMemory2` (placed maps unavailable), opaque FD export (`-8`), `VK_EXT_external_memory_host` (absent), and `AHardwareBuffer` (allocates own gralloc buffer). **Lesson**: Zero-copy aliasing is unsupported on stock Mali `r49p1`; Copy Mode (`DM_VK_MALI_STAGING=1`) is mandatory.
- **M3 (`73a77b1`, PARTIAL/SUPERSEDED)**: Resolved NVN virtual pools (`vpool`) in `mali_sync_dir()` and wired `vka_mali_sync_from_gpu()`, eliminating `0x250002c2` across 1,608+ frames and restoring 3D rooms, while isolating remaining UI/skin/pitch bugs.
- **M4B/M4C (`07c9fa6`, PASS UI/Skin)**: Fixed integer RT wrapping and software BCn shadow sync (`mali_bc_dec`), restoring menu text, logos, player skin, faces, and knees, while exposing a `4918.1 ms` load stall.
- **M5B–M5E (`ec54222`, `142a753`, `ee86deb`, PASS)**: Replaced hash RO cache with sorted disjoint intervals (`bytes_to_gpu` `-5.65x`, VB `-10x`), fixed `vka_tbuf.c` `retire_view/img` `+1` lifetime, passed `5/5` deterministic `mali_mem_lifetime_selftest`, and reached a `19.3-min` (`28,826+` frames, 0-crash) FC27 baseline.

### 2.2 Performance, Power & Upstream Sync (`M6`–`M8B`, `M9U`, `M10U`)
- **M6–M8B (`M6G`, `M8B-0B3`, `M8B-1c/d/e`, `M8B-final`)**: Enabled `HOST_CACHED` staging (`gw_sync -90.4%`), `DM_DIRTY_CHUNK=1` (`nvn_dirty.c`), row-scoped GPU writeback (`gw_row_opt`), `sw_cache` descriptor caching (`-23.3%` stage writes), barrier dedup (`34→12/frame`), `PowerMonitor` 1 Hz telemetry, and native 60 FPS unlock — bringing FC27 to **~58.99 FPS** at **5.93 W**.
- **M9U & M10U (`d1f6faef`, `02ddf6f9`)**: Synchronized Peanuts Native `v0.1.10-1` and `v0.1.11-1` (`663e598b`), restoring all **153/153** profiles, Generic Host, and native packer.

### 2.3 Texture Pipeline (`M9B`, `M9C`)
- Integrated `bc_decoder` (`MPL-2.0`), GPU compute BCn decode (`CPU/GPU/Auto`), ordered BCn Alias sync (`mali_bc_alias_ordered_locked`, fixing `inline_reg[64]` stack-init bug), and GPU compute ASTC 4×4 transcoding (`20/20` & `21/21` selftests PASS; `-248.48 MB` BCn VRAM in FC27 `670.4s` full match).

### 2.4 Operation Hyrule (`M11`, `H2A`), Eclipse (`H2B`) & Legacy (`M10`)
- **M11C (`PASS`)**: Deduplicated BOTW's identical G-buffer color slots (`DM_VK_MALI_PASS_DUP_NULL=1`, `99,576/99,576` dropped), restoring character/terrain textures.
- **M11D (`PASS`)**: Defaulted `DM_VK_CLASSIC_RP=1` on Mali, curing BOTW `+` menu non-deterministic NaN/cyan/black flicker under Dynamic Rendering.
- **H2A (`PASS`)**: Registered `vka_tex_writeback()` linear RT copy-backs in `g_gw`, fixing Link's feet sinking into grass.
- **H2B — Operation Eclipse (`PASS`)**: Defaulted `DM_VK_TBUF_GW=0` on Mali, eliminating Stray & FC27 lighting flicker.
- **M10A–M10C (`PASS`)**: Replaced marketing-name heuristics with `vka_drv_info` capability policies (`Auto/Compat/Bal/Perf`).

### 2.5 Operation Fidelity (`ZeroFG`, FluidMotion, TSR, Fusion)
- Integrated `ZeroFG` (`vka_zerofg.cpp`, `Fixed x2` `4.30 W` vs Native 60 `5.46 W`, `DM_VK_FG_GRID=1` 120 Hz pacing), FluidMotion (`40/45/50→60`), True Super Resolution (`FSR 1`, `SGSR 1`, `1.0x` bypass), and unified `Render → ZeroFG → SR → Present`, retiring LSFG from the UI.

### 2.6 Operation Infinity Castle (`IC-A`–`IC-G19`)
- **The Boss Battle**: Demon Slayer 2 (`0100AD80208A8000`) crashed at `libGLES_mali.so+0x1f810f0` (`addr=0x18`) because ARM stock `r49p1` (`shaderClipDistance=0`) crashes on `OpStore` to `BuiltIn ClipDistance`.
- **Failed Hypotheses (`IC-A`–`IC-G15`)**: Disabling ASTC, RAM Saver, `CS_LANE`, `PSO_ASYNC`, `PREWARM`, `PCACHE_NULL`, `VS_NOPAD`, `PSO_NO_FEEDBACK`, `VIN_DYN`, and `NOCLIP` all failed to prevent the crash; the first `IC-G15` VS prototype failed `OpEntryPoint` validation due to SPIR-V 1.3→1.6 upgrade.
- **Breakthrough (`IC-G18V`, `IC-G18G-R`, `IC-G19`)**: Independent exact-rational CPU oracle proved `PanVK`/`Faux123` lower Clip/Cull to FS discard; `IC-G18G-R` scanned `128,449` DS2 shaders and proved `M1/M2/M3a/S1` crash while lowered `M4/S3` compile cleanly. `vka_spvpatch.c` (`!V.clip_dist && DM_VK_MALI_CLIP_EMU=1`) passed Gates A–D3 (`DS2` `256/256` PSOs, `0` flicker with `TBUF_GW=1` + `ZeroFG x2`).

### 2.7 Operation Guardian, Community Preview & Compliance (`0.22.0`)
- Added **Mali Compatibility** UI, simplified ON/OFF toggles, **Recommended Game Profiles**, and PanVK driver links; caught and fixed the `Extra environment` precedence bug during Hogwarts Legacy reverse validation (`Prefs.clearEnvKey()`).
- Published `0.22.0-community-preview.1`, executed Operation Compliance Phases I & II (`community-preview-1-src-08647d5c`, `android/NOTICE.md`, screenshot cleanup), and consolidated this Chronicle.

---

## 3. What Failed and Why Those Failures Mattered
1. **Zero-Copy Memory (`M2`)**: Proved hardware/driver absence of `map_memory_placed` / `external_memory_host`, preventing wasted effort and focusing architecture on `HOST_CACHED` Copy Mode.
2. **9 Driver/Pipeline Workarounds for DS2 (`IC-A`–`IC-G8`)**: Eliminated pipeline-cache, padding, feedback, and vertex-input hypotheses, isolating the exact `BuiltIn ClipDistance` compiler fault.
3. **Unconditional `NOCLIP` (`IC-G10/G11B`)**: Proved the 9th store carried live runtime `ClipDistance[0]`, forcing a true semantic lowering instead of unsafe stripping.
4. **Assuming `PanVK`/`Faux123` Were Hardware-Clip References (`IC-G18V`)**: Oracle testing proved they also lower to FS discard, establishing exact late-Z boundary conditions.
5. **Global `TBUF_GW=0` on Demon Slayer 2 (`Gate D1/D2`)**: Showed that while Stray/FC27 need `TBUF_GW=0`, UE5.3.2 DS2 needs `TBUF_GW=1` per-game to eliminate flicker.
6. **Stale `Extra environment` Precedence (`HL Reverse`)**: Exposed silent UI-to-ENV desync, leading to `Prefs.clearEnvKey()`.

---

## 4. Roles & Attribution
- **Project Owner (`Elphari97`)**: Direction, device testing, logs, UI/UX decisions, and final acceptance.
- **Upstream Developers**: `igawa6` (Peanuts Native), `moceure` (Banana Native), `seedds` (nxnative), and all upstream/third-party authors (`ZeroFG`, `bc_decoder`, etc.).
- **AI-Assisted Engineering**: **ChatGPT** (planning, architecture, analysis), **OpenAI Codex** (implementation, shader research, debugging, regression analysis), and **Google Antigravity / Gemini** (implementation, optimization, debugging, testing, integration).
- **Community Testers**: Feedback and device reports guiding future milestones.
