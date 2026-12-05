# Operation Fidelity — True Super Resolution Research & Architecture (`TSR-A`)

- **Date**: `2026-12-05`
- **Branch**: `operation-fidelity-superresolution` (branched from `fidelity-fluidmotion-checkpoint` `1e2e216a`)
- **Target Device**: Xiaomi 15T Pro (MediaTek Dimensity 9400+, ARM Mali-G925-Immortalis MC12, proprietary stock Vulkan `1.3.278` `r49p1`, MediaTek NPU 890, no root)
- **Primary Test Title**: EA SPORTS FC 27 (`0100C49025D3E000`, Frostbite, Native 1x `1280x720`)
- **Gate A Verdict**: **PASS — Track A (FSR 1 EASU + RCAS primary, SGSR 1 single-pass optional) selected; Track B blocked on missing game MV/depth/jitter; Track C (LiteRT + NeuroPilot NPU 890 `QuickSRNet`) documented as future standalone PoC.**

---

## 1. Current Peanut Native Rendering & Presentation Audit

### 1.1 Internal Resolution Scaling (`DM_RES_SCALE`, `vka_resscale.inc`)
- **Mechanism**: `DM_RES_SCALE` (`0.5`, `0.75`, `1.0`) scales eligible GPU render targets (`1` level, `1` layer, `1` sample, non-POT-square) at their first target use, updating viewports, scissors, clears, texture copies, and `vka_rs_rect()` crop rectangles.
- **Mali-G925 Behavior (verified M8B-0B3)**:
  - `14.0–14.2 / 19` render passes scale cleanly (`67.7%` pixel area at `0.75x` = `960x540`; `44.7%` pixel area at `0.5x` = `640x360`).
  - The final window texture presented to `vka_present.c` retains storage extent `1280x720`, with active crop `[cx, cy, cw, ch]` = `960x540` (`0.75x`) or `640x360` (`0.5x`).
- **UI Baking Limitation (Explicit)**:
  - In FC27 (and Switch NVN replay generally), 2D HUD, scoreboard, radar, and player indicators are rendered into the same guest color target before `vka_present.c` receives the window texture. They cannot be separated at the presentation layer without game-specific render-pass hooks.

### 1.2 Presentation & Existing Upscaling Infrastructure (`vka_present.c`)
- **Swapchain & Formats**: `g_swap_fmt` (`R8G8B8A8_UNORM` / `B8G8R8A8_UNORM`), `g_simg[idx]` with attachment views (`g_sview[idx]`).
- **Existing Spatial Paths in `vka_present.c`**:
  - **Bilinear Blit**: `vkCmdBlitImage(..., VK_FILTER_LINEAR)` (`DM_VK_PRESENT_NEAREST=0`).
  - **AMD FidelityFX FSR 1** (`DM_VK_FSR=1`, `DM_VK_FSR_SHARP`, `dm/gfx/vk_android/fsr/fsr_easu.frag` + `fsr_rcas.frag`, MIT): 2-pass fragment pipeline (EASU → `g_fsr.mid[k]` `RGBA8` → RCAS into swapchain, or single-pass `easu_sc` when sharpness `< 0` and unrotated).
  - **Snapdragon GSR 1** (`DM_VK_PRESENT_SGSR=1`, `dm/gfx/vk_android/sgsr/sgsr_present.frag`, BSD-3-Clause): 1-pass fragment shader (1 bilinear + 4 edge gathers, built-in directional sharpening, zero intermediate image).
- **Identified Gaps for Operation Fidelity TSR**:
  1. **No `1.0x` Bypass Policy**: On a `1248p` phone display, `dw > cw` (`2218 > 1280`) is true even at `DM_RES_SCALE=1.0`, so `fsr_wanted()` / `sgsr_wanted()` would still run spatial upscaling at `1.0x` unless explicitly gated to `cw < 1280` / `res_scale < 1.0`.
  2. **No SR Telemetry / Profiling**: `vka_present.c` lacks `sr_gpu_ms`, `sr_cpu_ms`, input/output dimensions, algorithm, sharpness, intermediate memory, and pass-count diagnostics.
  3. **Hidden / Fragmented UI**: `GameUpscaler.rows` is hidden behind `Tester settings` for games with Resolution Presets (`simpleRes`) and has no dedicated `Super Resolution` section with `Resolution Scale` (`0.5x / 0.75x / 1.0x`) + `Super Resolution` + `Sharpening Strength` in both Per-Game Settings and Quick Settings (`SidePanel`), nor `GameActivity.java` / `SidePanel.java` separation from FG.

### 1.3 Temporal Inputs Availability (`vka_dlss.c`, `vka_fsr3.c`, `gsr2/`)
- `vka_dlss.c`, `vka_fsr3.c` (FSR 3.1), and `gsr2/` (SGSR 2) exist in the repo **exclusively** for titles using **NVN2's DLSS API** (`dlss_standin` games), which explicitly pass per-frame **motion vectors, depth buffer, and sub-pixel jitter**.
- **FC27 (`0100C49025D3E000`)** does **not** use NVN2 DLSS and does **not** expose motion vectors, depth, or jitter to `vka_present.c`.
- **ZeroFG Optical Flow != Game Motion Vectors**: ZeroFG computes coarse `1/4`-res block/homography flow between already-tonemapped post-HUD `RGBA8` frames for frame interpolation; it lacks sub-pixel geometric accuracy, depth disocclusion, and camera jitter metadata, making it unsuitable for temporal super-resolution accumulation (would cause severe HUD/grass smearing and ghosting).

---

## 2. Three-Track Evaluation & Feasibility Matrix

| Track | Candidate | License | Required Inputs | Mali-G925 Stock Driver Compatibility | Feasibility for FC27 TSR |
|---|---|---|---|---|---|
| **A (Spatial GPU)** | **AMD FSR 1 (EASU + RCAS)** | **MIT** | Color only | **Full** (`VK 1.3.278`, fragment shader, `g_sview`) | **HIGH — Primary Selected** |
| **A (Spatial GPU)** | **Qualcomm SGSR 1** | **BSD-3-Clause** | Color only | **Full** (standard GLSL `textureGather`, no QCOM-only ext) | **HIGH — Secondary Optional** |
| **A (Spatial GPU)** | NVIDIA NIS | MIT | Color only | Full (compute/fragment) | Medium (redundant vs FSR 1 / SGSR 1) |
| **B (Temporal GPU)** | AMD FSR 3.1 (`Snowapril/fsr3-android`, BananaNative PR #151, `vka_fsr3.c`) | MIT | Color + **MV + Depth + Jitter** | Compute shaders run (`wave-free`), but missing inputs | **LOW / Blocked** for FC27 (no MV/depth/jitter) |
| **B (Temporal GPU)** | Arm ASR (`accuracy-super-resolution-generic-library`) | MIT | Color + **MV + Depth + Jitter** | Full on Mali, but missing inputs | **LOW / Blocked** for FC27 |
| **B (Temporal GPU)** | Qualcomm SGSR 2 (`gsr2/`) | BSD-3-Clause | Color + **MV + Depth + Jitter** | Full, but missing inputs | **LOW / Blocked** for FC27 |
| **C (Neural NPU)** | BananaNative PR #675 (FSR 4.1.1 INT8 Qualcomm HTP) | Mixed / QNN | MV + Depth + Jitter + QNN HTP | **Incompatible** (Qualcomm Hexagon HTP != MediaTek NPU 890) | **INFEASIBLE** |
| **C (Neural NPU)** | Arm Neural Graphics SDK (`neural-graphics-sdk-for-game-engines`) | MIT (code) / Arm AI Model Community License v1.0 | MV + Depth + Jitter + Vulkan ML / VGF | Stock `r49p1` `1.3.278` lacks `VK_ARM_tensors` / `VK_ARM_data_graph` | **INFEASIBLE** on stock driver |
| **C (Neural NPU)** | **MediaTek NeuroPilot + Google LiteRT (`CompiledModel`) + `QuickSRNet`** | Apache-2.0 (LiteRT) / BSD/Apache (QuickSRNet) / MediaTek NeuroPilot | Color only (single-image INT8/FP16) | Dimensity 9400+ NPU 890 supported via LiteRT NeuroPilot + `AHardwareBuffer` (`VK_ANDROID_external_memory_android_hardware_buffer` present) | **EXPERIMENTAL (Future PoC)** — deferred beyond GPU TSR baseline |

---

## 3. Track C Deep Dive — MediaTek NPU 890 Feasibility (Dimensity 9400+)

1. **Runtime Access Without Root**: Google **LiteRT** (`CompiledModel` API with `kLiteRtHwAcceleratorNpu` + MediaTek NeuroPilot Accelerator) officially supports Dimensity 9400 series NPUs from normal Android applications without root or kernel changes, supporting both AOT and on-device JIT compilation and INT8/FP16 inference.
2. **Zero-Copy Interop**: Mali-G925 stock driver exposes `VK_ANDROID_external_memory_android_hardware_buffer` (`AHB ext: 1`, verified in Milestone 2), allowing a `VkImage` to be backed by an `AHardwareBuffer` and bound directly to LiteRT `TensorBuffer` without CPU readback.
3. **Why Deferred to a Separate PoC**:
   - Adding LiteRT + NeuroPilot runtime libraries, model conversion/quantization (`QuickSRNet` INT8/FP16), and Vulkan↔NPU `AHardwareBuffer` fence synchronization introduces significant APK/build/runtime complexity and potential NPU+memory-bus power overhead.
   - Per TSR-A rules, we must **not** delay the validated GPU Super Resolution baseline or destabilize FluidMotion for experimental NPU work. An isolated standalone CLI/Android PoC benchmarking `QuickSRNet` INT8 NPU latency + total battery power (`charging=0`) vs `FSR 1` GPU is the recommended future Track C validation step.

---

## 4. Selected Architecture for TSR-B..TSR-F

- **Primary Pipeline**: **AMD FidelityFX FSR 1 (EASU + RCAS)** (`DM_VK_FSR=1`), with **Qualcomm SGSR 1** (`DM_VK_PRESENT_SGSR=1`) as an optional single-pass alternative, and **OFF** (conventional bilinear blit) as the default.
- **Native `1.0x` Bypass**: When `DM_RES_SCALE` is `1.0` (or unset) and the active game crop matches native `1280x720` (no internal downscale), Super Resolution bypasses reconstruction by default (`DM_VK_SR_NATIVE=0`) so native `1.0x` incurs zero SR GPU/memory overhead.
- **TSR-D Diagnostics**: Add `VkQueryPool` GPU timestamps (`sr_gpu_ms`), CPU record time (`sr_cpu_ms`), input/output extents, active algorithm (`OFF` / `FSR 1` / `SGSR 1`), sharpening strength, intermediate VRAM bytes, pass/draw count, and periodic `[mali-diag] sr:` logging + `nxhost_sr_stats` JNI/HUD integration.
- **TSR-E Unified UI**: Add a dedicated **Super Resolution** section in both `GameSettings.java` and `SidePanel.java`:
  - **Resolution Scale**: `0.5x` / `0.75x` / `1.0x` (persisted per game via existing `ResScale`)
  - **Super Resolution**: `OFF` (default) / `FSR 1 (EASU+RCAS)` / `SGSR 1 (Fast 1-Pass)`
  - **Sharpening Strength**: Slider `0–100%` (mapped to `DM_VK_FSR_SHARP` stops for FSR 1)
  - Completely independent of **Frame Generation** (`OFF / LSFG / ZeroFG`), **BCn Decoder**, **BCn Alias**, and **ASTC 4x4**.
