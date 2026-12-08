# M10A — Community Device Testing Framework (M10A-6)

**Date**: `2026-12-04`  
**Purpose**: Standardize capability collection, log capture, and reproducible validation across community testers with older Mali GPUs (G52, G57, G68, G77, G78, G610/G710, G615/G715, G720) without collecting personal data.

---

## 1. Automated Device Diagnostic Header (Log Output)

In M10B, `vka_dev.c` and `vka_readiness.c` should emit a single structured `[mali-diag]` block at startup (no PII, no device serials, no MAC/IPs):
- **Hardware & OS**: SoC / `gpu.name`, `vendorID`, `deviceID`, `MemTotal` / `MemAvailable` (MiB), Android SDK level.
- **Driver**: `driverID`, `driverName`, `driverInfo` (`rXXpY` parsed), `driverVersion`, `vk.api` version, `custom` vs `system`.
- **Policy & Overrides**: Selected backend policy (`Compatibility`/`Balanced`/`Performance`), active `DM_VK_*` overrides.
- **Key Capabilities**: `placed`, `fd_alias`, `host_ptr`, `mali_staging`, `host_cached`, `classic_rp`, `imageless`, `dynamicRendering`, `timelineSem`, `push_desc`, `null_desc`, `bda`, `uab`, `mem_budget`, `astc_4x4/6x6/8x8`, `shaderFloat16`, `subgroup_size/stages`.
- **Enabled Errata Workarounds**: List of active `MALI-ERR-*` IDs.
- **Summary Telemetry**: `FPS` (avg / 1% low), frame pacing (`p50`/`p95`), peak `VmRSS` / `images` MiB, `[RED]` count, and crash digest (`sig`, `pc` offset in `libGLES_mali.so` / `libnxhost.so`).

---

## 2. Device Validation Levels

A device/driver pair must be graded strictly by the highest level verified with logs + screenshots:

| Level | Name | Criteria |
|---|---|---|
| **L0** | **Untested** | No verified device log or capability report submitted. |
| **L1** | **Launches** | App initializes Vulkan device, compiles/loads shaders, passes boot without immediate crash. |
| **L2** | **Reaches Menu** | Title screen / main menu renders legibly and accepts input. *(Never label L2 as "Supported".)* |
| **L3** | **Reaches Gameplay** | Enters 3D gameplay without crashing for >= 60 seconds. |
| **L4** | **Rendering Correct** | No missing geometry, black silhouettes, NaN/HDR corruption, or broken UI/textures. |
| **L5** | **Playable** | L4 + sustained playable frame rate (`>= 30 FPS` or game target) for >= 5 minutes. |
| **L6** | **Stable Extended Gameplay** | L5 + >= 15–20 minutes continuous gameplay with `0` crashes, `0` OOM, and controlled thermals. |

---

## 3. Reproducible Community Test Protocol

1. **Phase 1 (Capability Probe)**: Launch app -> run Readiness Check -> export capability report (`[mali-diag]`).
2. **Phase 2 (Smoke Test — 3 min)**: Run lightweight title or **FC27 Kick Off** (or **BOTW Great Plateau** if testing TBDR/HDR) with default **Auto** policy.
3. **Phase 3 (Extended Test — 10+ min)**: Record full log + screenshots/clip + battery/temp notes. Submit via `dm/tools/issue_digest.py`-compatible log bundle.
