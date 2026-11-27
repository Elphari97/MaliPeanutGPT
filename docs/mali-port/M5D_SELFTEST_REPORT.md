# Milestone 5D — Deterministic Selftest Report

Date: `2026-11-27`  
Branch: `mali-port-dev`

## 1. Selftest Extensions (`dm/gfx/vk_android/vka_selftest.c`)

Added `mali_mem_lifetime_selftest(uint8_t *cmd, uint8_t *base)` to `nxhost_vk_selftest()`, preserving all existing draw/dispatch/streamed-mip/M4B integer-RT checks:

1. **CPU write -> GPU read (`selftest: m5d cpu->gpu`)**: Writes `0xA1B2C300 ^ i` to `src`, clears `dst` to 0, executes `OP_COPY_B2B` (256 B), waits on fence, verifies exact 64-word match in `dst`.
2. **GPU write -> CPU read (`selftest: m5d gpu->cpu`)**: Executes `OP_CLEAR_BUF` (`0xDEADBEEF`, 256 B) on `dst`, waits on fence, verifies exact 64-word match in guest RAM `dst`.
3. **GPU write -> newer CPU write (`selftest: m5d gpu->newer-cpu`)**: Executes `OP_CLEAR_BUF` (`0x11111111`) on `src`, waits on fence, overwrites `src` on CPU with `0x22222222`, runs a new submission (`mtl_sub_begin` -> `OP_COPY_B2B` `src -> dst` -> `mtl_wait`), verifies both `src` and `dst` retain `0x22222222`.
4. **Partial overlapping writes (`selftest: m5d partial-overlap`)**: Initializes `part[0..512)` to `0xCCCCCCCC`, records `OP_CLEAR_BUF` (`0x33333333`) on `[0..256)`, writes `0x44444444` on CPU to `[256..512)` in the same submission, copies `[0..512)` to `dst` via `OP_COPY_B2B`, waits, and verifies `[0..256) == 0x33333333` and `[256..512) == 0x44444444`.
5. **Repeated pool allocation/destruction, remapping & cross-segment copy (`selftest: m5d pool-reuse-cross-seg`)**: Loops 4 iterations of `mtl_pool_add` / `mtl_pool_need` on two separate 64 KiB pools (`pa`, `pb`), fills `pb[0..256)` with `0x66000000 | iter`, copies `pa[0..256)` to `pb[256..512)` cross-segment, waits for GPU completion, verifies exact byte patterns, and calls `mtl_pool_del` on both pools.

## 2. Build & Host Test Results

- `python -m unittest discover -s dm/tools/tests -p "test_vk_android_abi.py" -v`: **12 tests ran, 6 passed, 6 skipped** (`no C compiler`, `SPIRV-Tools not installed`).
- `python -m unittest discover -s dm/tools/tests -p "test_android_games.py" -v`: **3 tests ran, 3 passed**.
- NDK CMake build (`cmake --build android/app/.cxx/Debug/1y481o5y/arm64-v8a --target nxhost_0100C49025D3E000`): **passed** (`libnxhost_0100C49025D3E000.so` linked).
- Debug APK build (`.\scripts\mali_build.ps1 -Tag m5d-verified`): **passed** (`peanut-mali-gpt-0100C49025D3E000-m5d-verified-5dcfa78-dirty-debug.apk`, SHA-256: `0E99968DE69ADB22B6C3C8B4C49A23D48E819600C8F923EBA2B8E8AC32652C37`).
- **On-device execution (`NXHOST_VK_SELFTEST=1` on Xiaomi 15T Pro, log `0100C49025D3E000-20261127-084756.log`)**:
  - `selftest: m5d cpu->gpu: PASS`
  - `selftest: m5d gpu->cpu: PASS`
  - `selftest: m5d gpu->newer-cpu: PASS`
  - `selftest: m5d partial-overlap: PASS`
  - `selftest: m5d pool-reuse-cross-seg: PASS`
  - `selftest (NXHOST_VK_SELFTEST) ended: passed` (0 crashes, 0 `GROUP_ERROR_FATAL`).
