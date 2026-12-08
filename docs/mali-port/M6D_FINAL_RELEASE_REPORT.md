# M6D Final Release Report — `MaliPeanutGPT-v0.2-FlowState.apk` Preparation

- **Verified Source Commit**: `2404689bbef8ffbbe84b1c64884243838132b746` (`2404689`), tag `mali-m6d-verified`
- **Verified Candidate APK**: [peanut-mali-gpt-0100C49025D3E000-m6d-v-clean-2404689-debug.apk](../../.mali-dev/artifacts/peanut-mali-gpt-0100C49025D3E000-m6d-v-clean-2404689-debug.apk)
- **Candidate SHA-256**: `CF47F2E92B29B5B2DAAD2DE61831A3FEAE6305AB93F430FB0DD5750E40FF8199`
- **Preserved v0.1 Baseline**: `<REPO_ROOT>-Releases\MaliPeanutGPT-v0.1-FirstKickoff.apk` (SHA-256: `85980D29B69C64EF55407A12CF1CA4CB77E40BA188BE4A6F4E6C11C368FF646A`, `mali-m5d-verified` `ee86deb`) — untouched.
- **Release Export Status**: **READY FOR APPROVAL** (compiled defaults unchanged; standalone `MaliPeanutGPT-v0.2-FlowState.apk` **not yet exported**).

---

## 1. Verification Summary

| Gate | Config (`OPT`, `ROBUST`, `FAULT_TRACE`) | Frames / Matches | Faults (`2c2`/`2c3`/DevLost) | Readback | Verdict |
|---|---|---|---|---|---|
| Selftests (`2404689`) | `(1,1,1)` & `(0,1,1)` | `600` frames each | `0` | N/A | **PASS** |
| Gate A (Case D) | `(1, 1, 1)` | `32,511` (`2` matches + menu) | `0` | `0.752 MB/f` | **PASS** |
| Gate B (Matched Ctrl) | `(0, 1, 1)` | `37,618` (`2` matches + menu) | `0` | `9.664 MB/f` | **PASS** |
| Gate C (Production) | `(1, 1, 0)` | `43,204` (`2` matches + menu) | `0` | `0.692 MB/f` | **PASS** |

- **Demonstrated Stability vs. Root Cause**: The 3-gate matrix (`113,333` total frames) demonstrates clean extended stability and `-92.2%` to `-92.8%` readback reduction vs. matched `OPT=0` control (`-22.3%` to `-24.8%` `Rec-to-GPU-end p90`, `-62.8%` to `-64.8%` longframes/1k), without claiming ARM Erratum 3779191 was definitively the sole root cause of earlier `0x...2c3` events.

---

## 2. Proposed Production Defaults for `MaliPeanutGPT-v0.2-FlowState.apk`

An APK that requires external `env.txt` flags is **not** a standalone optimized release. To ship `MaliPeanutGPT-v0.2-FlowState.apk` as a standalone APK on Mali without `env.txt` while preserving Adreno/Turnip behavior:

| Flag | Proposed Standalone Default (Mali `driverID == 9`) | Adreno / Turnip (`driverID != 9`) | Where to Change (upon approval) |
|---|---|---|---|
| `DM_VK_MALI_STAGING` | `1` (or auto when `!V.placed && !V.fd_alias && driverID == 9`) | Unchanged (`0` / `V.placed` / `V.fd_alias`) | `dm/gfx/vk_android/vka_dev.c` (`V.mali_staging`) + `vka_readiness.c` / launcher |
| `DM_VK_MALI_HOST_CACHED` | `0` (`HOST_COHERENT`) | Unchanged | Already `0` (`dm/gfx/vk_android/vka_mem.c`) |
| `DM_VK_MALI_READBACK_OPT` | `1` (gated on `V.mali_staging`) | Unchanged (inactive when `!V.mali_staging`) | `dm/gfx/vk_android/vka_tex.c` & `vka_draw.c` (`VKA_ENV("DM_VK_MALI_READBACK_OPT", 1)`) |
| `DM_VK_MALI_OPT_SCOPE` | `0` | Unchanged | Already `0` |
| `DM_VK_MALI_ROBUST_ACCESS` | `1` (when `pdr0.driverID == VK_DRIVER_ID_ARM_PROPRIETARY`) | Unchanged (`VK_FALSE`) | `dm/gfx/vk_android/vka_dev.c` (default `1` when `driverID == 9`) |
| `DM_VK_MALI_FAULT_TRACE` | `0` | Unchanged | Already `0` |

### Next Step (Awaiting User Approval)
1. Approve flipping the compiled Mali-only defaults above.
2. Build and validate the resulting standalone `MaliPeanutGPT-v0.2-FlowState.apk` (with no `env.txt` on device) via selftest + quick smoke test before exporting to `<REPO_ROOT>-Releases\MaliPeanutGPT-v0.2-FlowState.apk`.
