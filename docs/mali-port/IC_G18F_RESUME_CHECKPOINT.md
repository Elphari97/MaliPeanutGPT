# IC-G18F — Safe Shutdown & Resume Checkpoint

- **Status**: **PAUSED (SAFE SHUTDOWN CHECKPOINT)** — `2026-12-06 07:47 +0700`
- **Active Mission**: Operation Infinity Castle — **IC-G18F (Guest State Acquisition)**, Option 1 (isolated WSL2 `Ubuntu-24.04` Linux research build).
- **MaliPeanutGPT Repo**: branch `operation-hyrule-ii`, checkpoint `2d180a5a`. Production renderer untouched. No production APK built or installed. All 153 game profiles preserved.
- **IC-G19 Status**: **LOCKED** (remains locked until IC-G18F evidence is complete and formally approved).

---

## 1. Safe Shutdown Verification

- Active Ninja build (`task-360`) was stopped cleanly with `SIGINT` (`ninja: build stopped: interrupted by user.`).
- Zero `ninja`, `clang-19`, or `clang++-19` processes remain running in WSL2.
- All compiled object files, CMake configuration, Ninja dependency logs (`.ninja_log`, `.ninja_deps`), CPM caches, instrumentation changes, isolated Eden user directory, and original game packages are preserved untouched on drive `D:`.

---

## 2. Preserved Environment & Artifacts (Drive `D:`)

| Component | Path (Windows / WSL2) | Status |
|---|---|---|
| Isolated Eden research root | `D:\eden-ic-g18f` (`/mnt/d/eden-ic-g18f`) | Preserved |
| Pinned Eden source (`4ddefde5e1735304c7143d27d87f715709b88aa7`) | `/mnt/d/eden-ic-g18f/src` | 4 read-only instrumentation files modified |
| CPM dependency cache | `/mnt/d/eden-ic-g18f/src/.cache/cpm` | Complete, preserved |
| Kitware CMake `3.31.6` | `/mnt/d/eden-ic-g18f/tools/cmake/bin/cmake` | Installed, preserved |
| Ninja build directory | `/mnt/d/eden-ic-g18f/build` | Configured, `397` `.o` files preserved |
| Build log | `/mnt/d/eden-ic-g18f/build.log` | Stopped cleanly at `[443/2315]` |
| Isolated Eden user data & config | `/mnt/d/eden-ic-g18f/eden_user/{data,config}` | Keys symlinked; `238` firmware NCAs extracted |
| Game packages (read-only, untouched) | `D:\Download` (`/mnt/d/Download`) | Base XCI (`13,783,012,915` B) + Update v1.80 (`917504`) NSP (`5,695,400,729` B), SHA-256 verified |
| Keys & firmware archive (read-only, untouched) | `D:\Download\ProdKeys.-v22.5.0` | `prod.keys` (`14,612` B), `title.keys` (`1,292` B), `firmware.zip` (`340,773,992` B); **never expose key contents** |

### Preserved Read-Only Instrumentation in `/mnt/d/eden-ic-g18f/src`
1. `src/video_core/engines/maxwell_3d.h` — Per-channel `ic_channel_gen`, `ic_in_macro`, bounded 16-entry write-history rings `ic_hist_544` / `ic_hist_650` + totals, `TraceIcG18FDraw` declaration.
2. `src/video_core/engines/maxwell_3d.cpp` — Write/shadow-replay/reset provenance tracking for `0x544` (`SET_USER_CLIP_ENABLE`) and `0x650` (`SET_USER_CLIP_OP`) in `ConsumeSinkImpl` and `CallMethod`; bounded capture of 80-byte Maxwell SPH (`vs_sph[0x48]` = `clip_distances`) + up to `16384` B shader code (deduplicated `vs_*.bin`/`fs_*.bin`), `trace.jsonl` (`< 1.5 MiB` cap), `summary.json`, and `g_ic_g18f_capture_done` stop trigger (`>= 4` primary + `>= 2` secondary hits).
3. `src/video_core/engines/draw_manager.cpp` — Calls `maxwell3d.TraceIcG18FDraw(...)` in `ProcessDraw` and `ProcessDrawIndirect`.
4. `src/yuzu_cmd/yuzu.cpp` — Read-only `IC_G18F_UPDATE_NSP` mounting via `FileSys::ManualContentProvider::AddEntriesFromContainer` (no 5.3 GB duplicate copy) and `IC_G18F_TIMEOUT_SEC` / `g_ic_g18f_capture_done` clean exit in `SDL_AppIterate`.

---

## 3. Installed WSL2 Dependencies & Resolved Errors

### Installed in WSL2 `Ubuntu-24.04`
- Kitware CMake `3.31.6` (on `D:` at `/mnt/d/eden-ic-g18f/tools/cmake`)
- `clang-19`, `lld-19`, `clang-tools-19` (`/usr/bin/clang-scan-deps-19`)
- `libstdc++-14-dev` (provides C++23 `<print>`)
- FFmpeg dev libraries, `libssl-dev`, `vulkan-tools`, `nasm`, `ninja-build`
- Verified Lavapipe fallback: `llvmpipe` (Vulkan `1.4.318`, Mesa `25.2.8`, `shaderClipDistance=true`, `shaderCullDistance=true`, `8/8/8` limits).

### Resolved Build & Environment Errors
1. **Update NSP initially locked**: Resolved after copy completed (`5,695,400,729` B, SHA-256 `A594059DA274A5A9543A197FECFB7652753659DD89E859E75177F313CB44DB5E`).
2. **CMake `3.28.3` < `3.31`**: Installed standalone CMake `3.31.6` on `D:`.
3. **Clang `18.1.3` / GCC `13.3.0` rejected by `CompilerChecks.cmake`**: Installed `clang-19` + `lld-19`.
4. **`Findzstd.cmake` failure**: Passed `-Dzstd_FORCE_BUNDLED=ON`.
5. **`CMAKE_CXX_COMPILER_CLANG_SCAN_DEPS-NOTFOUND` on `dynarmic`**: Installed `clang-tools-19` and configured `-DCMAKE_CXX_COMPILER_CLANG_SCAN_DEPS=/usr/bin/clang-scan-deps-19`.
6. **`fatal error: 'print' file not found` in `dynarmic` C++26**: Installed `libstdc++-14-dev`.

### Remaining Known Blockers / Watchpoints
- None currently blocking compilation; `ninja` was progressing smoothly past `sirit`, `nx_tzdb`, `host_shaders`, `audio_core`, and into `core`/`video_core` (`[443/2315]`, `397` `.o` objects built).
- Our 4 instrumented files (`maxwell_3d.cpp`, `draw_manager.cpp`, `yuzu.cpp`) have not been compiled yet; check for any compiler errors in those files once `ninja` reaches `video_core` and `yuzu_cmd`.
- Drive `C:` has limited free space (`~1.9 GB`); keep all builds, caches, and traces on `D:`.
- Actual firmware version inside `firmware.zip` must be verified from Eden's startup log (do not assume from directory name).

---

## 4. Exact Resume Instructions

### Step 1 — Resume Ninja compilation (incremental, no clean/reconfigure needed)
```bash
wsl -d Ubuntu-24.04 -- bash -lc "set -o pipefail; ninja -C /mnt/d/eden-ic-g18f/build -j6 eden-cli 2>&1 | tee -a /mnt/d/eden-ic-g18f/build.log | tail -n 40"
```
*(If any compile error appears in our 4 instrumented files, fix only those files in `/mnt/d/eden-ic-g18f/src` and re-run the same `ninja` command.)*

### Step 2 — Run bounded headless IC-G18F capture (`RendererNull` first)
```bash
wsl -d Ubuntu-24.04 -- bash -lc '
mkdir -p /mnt/d/eden-ic-g18f/trace
XDG_DATA_HOME=/mnt/d/eden-ic-g18f/eden_user/data \
XDG_CONFIG_HOME=/mnt/d/eden-ic-g18f/eden_user/config \
SDL_VIDEODRIVER=dummy \
IC_G18F_TRACE_DIR=/mnt/d/eden-ic-g18f/trace \
IC_G18F_UPDATE_NSP="/mnt/d/Download/Demon Slayer -Kimetsu no Yaiba- The Hinokami Chronicles 2 [0100AD80208A8800][v917504][Up v1.80].nsp" \
IC_G18F_TIMEOUT_SEC=180 \
/mnt/d/eden-ic-g18f/build/bin/eden-cli -n \
  "/mnt/d/Download/Demon Slayer -Kimetsu no Yaiba- The Hinokami Chronicles 2 [0100AD80208A8000][v1.00][US][Base].xci" \
  2>&1 | tee /mnt/d/eden-ic-g18f/run_null.log
'
```
- Verify in `run_null.log`:
  - Loaded firmware version string.
  - All 4 NSO Build IDs (`rtld=1C6DAA47...`, `main=DADF52C9...`, `subsdk0=7C1A58CA...`, `sdk=835C2297...`).
  - `trace/summary.json` and `trace/trace.jsonl` capture primary (`VS-only`, `D24S8`, `clip_mask != 0`) and secondary (`VS+FS`, `rt_active == 0`, `D24S8`, `clip_mask != 0`) draws.
- **Fallback if `-n` (Null) does not reach 3D draws**: Run without `-n` using `VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/lvp_icd.json` (Lavapipe). If interactive menu navigation is needed, pause and ask the Project Owner.

### Step 3 — Correlate & Finalize Deliverables
1. Correlate captured `vs_*.bin` / `fs_*.bin` (80-byte SPH + Maxwell code) against MaliPeanutGPT HLE key `206f0c6f284f21e1` (and secondary `7ae2d605ff360404` / `d64c6e2e7d9f058c` if reached) using `nvn_ctl_lens` / `keys_hash` (`dm/gfx/nvn/hle_nvn.c:1159`) and `206f0c6f284f21e1_v0_6692.spvasm`.
2. Decode effective Maxwell registers `0x544` (`enable_mask`, `plane0_enable`) and `0x650` (`plane0_op`), plus write/shadow-replay/reset provenance, class/subchannel, and channel generation.
3. Archive bounded trace (`< 2 MiB`) and manifests in gitignored `.mali-dev/diagnostics/ic-g18f/` (NO keys, NO game binaries).
4. Write `docs/mali-port/IC_G18F_GUEST_STATE_ACQUISITION_REPORT.md` (including the already-completed NSO count resolution and millisecond-exact `.ash` provenance proof).
5. Update `STATE.md`, `ROADMAP.md`, `DECISIONS.md`, and `IC_TEST_MATRIX.md`, then create a dedicated non-destructive Git checkpoint commit.
