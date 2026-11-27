# M6D-V Addendum — External Research, Mali MMU Faults & Robustness

- **Base checkpoint**: `7637396` (`mali-port-dev`)
- **Target hardware / driver**: Xiaomi 15T Pro, `Mali-G925-Immortalis MC12`, driver `v1.r49p1-03bet0.4505ac1771886c7c25f13653ad4cdff7`, `driverID = 9` (`VK_DRIVER_ID_ARM_PROPRIETARY`), `driverVersion = 0xc401000`, conformance `1.3.8.0`, Vulkan `1.3.278` (stock system driver, non-rooted).
- **Experimental build**: `.mali-dev/artifacts/peanut-mali-gpt-0100C49025D3E000-m6d-v-robust-7637396-dirty-debug.apk` (SHA-256 `02718999E189E7F0E442F9C0A328F7DDCFD5D3F4242CB5B4568E09FC83A7678A`).

---

## 1. Verified External References

| Source | Revision / Identifier | Key Verified Finding | License / Reuse |
|---|---|---|---|
| ARM GPU Software Developer Errata Notice | `SDEN-3735689` v3.0 (2025-03-06) | Official affected/fixed driver tables & workarounds for `3779191`, `3781554`, `3785718`, `3786926`. | Arm Non-Confidential documentation |
| `Stane1983/gpu-aml` (`mali_kbase_csf_registers.h`) | Branch `android-14`, `20260225/bifrost/r49p1` | `CS_FAULT_EXCEPTION_TYPE_TRANSLATION_FAULT_L2 = 0xC2`, `..._L3 = 0xC3`. | GPL-2.0 (reference only) |
| `google-modules/gpu` (`mali_kbase_csf.c`, `mali_kbase_regmap_csf_macros.h`, `mali_kbase_mmu_faults_decoder.h`, `mali_kbase_mmu.c`) | Commit `c60221160c224b1516c34151663134df22d6123d` | `BASE_GPU_QUEUE_GROUP_ERROR_FATAL` forwards `.fatal_group.sideband = fault->addr` and `.fatal_group.status = fault->status`; `AS_FAULTSTATUS` exception `0xC2`/`0xC3` = L2/L3 translation faults; `SOURCE_ID` packed in upper bits. | GPL-2.0 (reference only) |
| `klark231/mhrise-recomp` (`runtime/src/nnsdk/nvn/vk.cpp`, `buffer.cpp`, `gpu_memory.cpp`) | Branch `main` | Enables `robustBufferAccess = VK_TRUE` by default on ARM Mali (`vendor 0x13B5`) to turn OOB buffer reads from `GROUP_ERROR_FATAL` page faults into `0` reads; tracks `nvnBuffer*` `(offset, size)` windows on pools. | **GPL-3.0** — **no code copied**; design lesson only |
| `The412Banner/Bannerlator#361` | Issue #361 (closed) | `Mali-G925 Immortalis`, driver `49.1.0`, Android 16 (`Xiaomi 2506BPN68G`): `GROUP_ERROR_FATAL` on `group(0)` (`mali-event-hand`) + `0.0 FPS` freeze in a specific 3D scene. | Public issue report |
| `alibaba/MNN#4498` | Issue #4498 (closed) | `Mali-G720-Immortalis`, OpenCL `Unhandled Page fault` across multi-turn inference with `thread_num=4` (mitigated by `thread_num=1` / disabling WS tuning). | Public issue report |
| Khronos Vulkan Guide (`robustness.html`) | `github.khronos.org/Vulkan-Site/guide/latest/robustness.html` | `robustBufferAccess` clamps OOB buffer reads (preventing fault termination on OOB descriptor reads), but does **not** protect freed resources, invalid descriptors, raw BDA/physical storage accesses, or sync hazards. | Khronos docs |

---

## 2. MMU Fault Decoding & Available Fault Address Information

### Observed MediaTek / Mali Logcat Format
From `.mali-dev/logs/m6df/logcat-20261127-115822.txt` (lines 28326–28340):
```text
W/mali    (12694): ==>[WARN] Received a GROUP_ERROR_FATAL error on group(0)
W/mali    (12694): ==>[WARN] sideband(0x60252a9000), status(0x270002c2)
I/utmali.gpt:game(12694): [MTK_SUPPRESS_DEVICE_LOST] broadcast_queues_reinitialize by vkWaitSemaphoresKHR
I/utmali.gpt:game(12694): [MTK_SUPPRESS_DEVICE_LOST] recreating vkqueue 0x765b4972d8, successfully
```

### Verified Decoding against `mali_kbase`
1. **`sideband(...)` = `fault->addr` (Host GPU Virtual Address)**:
   - Confirmed in `mali_kbase_csf.c` (`kbase_csf_ctx_report_page_fault_for_active_groups`, lines 1701–1702, and `kbase_csf_ctx_handle_fault`, lines 1741–1742):
     `.fatal_group = { .sideband = fault->addr, .status = fault->status }`.
   - `0x60252a9000` is a 4 KiB-aligned **host GPU virtual address** inside Mali's address space, **not** an emulated Switch 2 guest virtual/physical address. (Under `DM_VK_MALI_STAGING=1`, host shadow `VkBuffer`s live in host GPU VA space allocated by the Mali driver.)
2. **`status(...)` = `fault->status` (`AS_FAULTSTATUS`)**:
   - **Exception code `[7:0]` (confirmed)**:
     - `0xC2` (`0x270002c2`) = `AS_FAULTSTATUS_EXCEPTION_TYPE_TRANSLATION_FAULT_2` (L2 page-table translation fault).
     - `0xC3` (`0x...2c3`, observed 14 times in `.mali-dev/logs/m6d/gateC_2match.log`) = `AS_FAULTSTATUS_EXCEPTION_TYPE_TRANSLATION_FAULT_3` (L3 page-table translation fault).
   - **Access type `[9:8]` (`0x2` in `0x...2c2` / `0x...2c3`, tentative)**:
     - Consistent with `AS_FAULTSTATUS_ACCESS_TYPE_READ` (`0x2`), while `0x3` is `WRITE`. Because the `r49p1` regmap header fetched did not expose the numeric enum values for `ACCESS_TYPE_*`, `READ` remains **tentative** until verified against an explicit `AS_FAULTSTATUS_ACCESS_TYPE` definition.
   - **Source ID `[31:16]` (`0x2700` in `0x270002c2`)**:
     - Maps to `FAULT_SOURCE_ID_*` (`CORE_TYPE`, `CORE_ID`, `UTLB_ID`, `CORE_INDEX` in `mali_kbase_mmu_faults_decoder.h`).
3. **Non-root Limitations**:
   - Without root access, `dmesg` / kernel `kbase` dumps (address space `ASx`, exact `VkDeviceMemory` / `VkBuffer` GPU VA base-to-size mapping, and faulting command stream index) are not accessible.
   - Because MediaTek's userspace `[MTK_SUPPRESS_DEVICE_LOST]` intercepts and recreates `vkQueue` when possible, `VK_ERROR_DEVICE_LOST` is suppressed and `VK_EXT_device_fault` (`g_fault_on`) is not triggered on recoverable queue faults.

---

## 3. Vulkan Robustness Audit (`dm/gfx/vk_android/vka_dev.c`)

Inspected `vka_dev.c` lines 200, 243–292, and `.mali-dev/logs/m6df/game-20261127-120255.log` line 115:

| Feature / Extension | Supported on Mali-G925 `r49p1` | Previously Enabled in `vkCreateDevice` | Pipeline Override | Notes |
|---|---|---|---|---|
| `VkPhysicalDeviceFeatures.robustBufferAccess` | **Yes** (Core Vulkan 1.0+) | **No** (`vka_dev.c:269` forced `VK_FALSE`) | None (`vka_pso.c`) | **Primary gap**: OOB descriptor reads are unguarded and can fault on Mali. |
| `VkPhysicalDeviceVulkan13Features.robustImageAccess` | Yes (Vulkan 1.3) | **No** (`vka_dev.c:269` forced `VK_FALSE`) | None | Left `VK_FALSE` for now to isolate `robustBufferAccess` first. |
| `VK_KHR_robustness2` / `VK_EXT_robustness2` (`robustBufferAccess2`, `robustImageAccess2`, `nullDescriptor`) | **No** (`null descriptors no` in log) | **No** | None | Not advertised by stock `r49p1`; must not be enabled. |
| `VK_EXT_pipeline_robustness` (`pipelineRobustness`) | Not queried | **No** | None | No per-pipeline robustness overrides exist. |
| `robustBufferAccessUpdateAfterBind` (`V.uab` interaction) | `update-after-bind yes` (`V.uab = 1`) | N/A (only `descriptorBindingSampledImageUpdateAfterBind` is enabled) | None | Sampled images only; storage/uniform descriptors use push descriptors (`push descriptors yes (32)`). |

---

## 4. ARM Errata Applicability Matrix (`v1.r49p1-03bet0`)

| Erratum | Summary | Affected Versions | Fixed Version | Applies to `r49p1` / MaliPeanutGPT? |
|---|---|---|---|---|
| **3779191** | Read-only storage buffer accesses in inactive control flow are speculatively executed | `r29p0` onwards | **No shipping fix (Open)** | **YES — HIGH PRIORITY.** `vka_dev.c:269` had `robustBufferAccess = VK_FALSE`, and `ssbo_desc` binds tight `desc_range`. ARM's documented workaround is `robustBufferAccess` (or full-range backing). |
| **3781554** | Unreferenced vertex indices are speculatively shaded | All Arm GPUs | Partial fix in Immortalis-G925 (standard draws fixed; advanced geometry still affected) | **PARTIAL.** `geometry yes`, `tessellation yes` on G925 (`xfb` not advertised/used unless enabled). `robustBufferAccess` also mitigates indirect data loads in affected geometry draws. |
| **3785718** | Pipeline barriers not transitive when intermediate stage is `HOST` | `r41p0 - r49p0`, `r50p0 - r51p0` | **`r49p1`**, `r52p0` | **NO.** Fixed in `r49p1`; additionally MaliPeanutGPT's `HOST_BIT` barriers (`vka_mem.c:481`, `vka_readback.inc:263`) are `TRANSFER_BIT -> HOST_BIT` for CPU readback, not `COMPUTE -> HOST -> COMPUTE`. |
| **3786926** | `vkCmdBeginRendering()` state hashing / recycled `VkImageView` handles cause artifacts or `DEVICE_LOST` | `r49p1 - r49p2`, `r50p0 - r51p0` | `r49p3`, `r52p0` | **YES — SECONDARY WATCH.** `vka_draw.c:768` uses `vkCmdBeginRendering()`; `vka_tex.c:265,268` destroys `VkImageView`s in `img_destroy` (deferred via `vka_after`). Keep in reserve if `0x...2c3` persists with `robustBufferAccess=1`. |

---

## 5. GPU Memory Validity Audit

- **UBO & SSBO descriptor bounds** (`vka_draw.c:1053–1072` `ubo_desc`, `1321–1331` `ssbo_desc`):
  - Both resolve contiguous host shadow buffer spans via `vka_gpu_addr_run` and clamp to `V.ub_range` / `V.sb_range`.
  - When `size > 0`, `ssbo_desc` binds `desc_range = min(size, run)`. If a translated shader performs an out-of-bounds or speculative SSBO read (Erratum 3779191) beyond `desc_range` (or near the end of a shadow `VkBuffer`), `robustBufferAccess = VK_FALSE` leaves that read unguarded on Mali.
- **`VK_WHOLE_SIZE` usage**:
  - Used for `vkMapMemory` across full host allocations (valid) and `vka_draw.c:3170` (`ib_bind(MB.arena, 0, VK_WHOLE_SIZE, ...)` for `memu` compute-emulated mesh indirect draws, inactive on FC 27 because mesh shaders are absent).
- **Buffer Device Address (`V.bda = 1`)**:
  - Used for raw global memory chunk table (`vka_mem_chunks`, `vka_mem_sink` in `vka_mem.c:1071–1100`). **Caveat**: Vulkan `robustBufferAccess` does **not** clamp raw `PhysicalStorageBuffer` / BDA pointer dereferences.
- **Deferred destruction (`vka_after`)**:
  - `img_destroy` (`vka_tex.c:262–281`) is deferred via `vka_after(vka_fence_last() + 1, ...)` for retired images (immediate only on failed creation).
- **Validation limitations**:
  - Vulkan Validation Layers / GPU-Assisted Validation (GPU-AV) are not packaged in the debug APK and are impractical at full FC 27 match frame rates on-device.

---

## 6. Selected Minimal Experiment (`DM_VK_MALI_ROBUST_ACCESS=0/1`)

Because `robustBufferAccess` was confirmed disabled (`VK_FALSE`) in `vka_dev.c:269`, an isolated Mali-only startup switch was implemented:
- **Code**: `dm/gfx/vk_android/vka_dev.c` (lines 269–276, 327) and `docs/env_switches.tsv` (line 599).
- **Behavior**:
  - `DM_VK_MALI_ROBUST_ACCESS=0` (default): `f2.features.robustBufferAccess = VK_FALSE` (exact baseline).
  - `DM_VK_MALI_ROBUST_ACCESS=1` on `pdr0.driverID == VK_DRIVER_ID_ARM_PROPRIETARY` (`9`): enables `f2.features.robustBufferAccess = VK_TRUE` if advertised by the driver, and logs `Mali robustBufferAccess enabled (DM_VK_MALI_ROBUST_ACCESS=1)`.
  - Adreno / Turnip (`driverID != 9`) are completely untouched.

### Controlled 4-Way Matrix (Boot + Short Targeted Gameplay, `HOST_CACHED=0`)

| Case | `READBACK_OPT` | `ROBUST_ACCESS` | `GROUP_ERROR_FATAL` (`2c2` / `2c3`) | Queue Recovery | Max Frame / Longframes / GPU Avg (longframes) | Visual / Status |
|---|---|---|---|---|---|---|
| A | `0` | `0` | `0` (logcat clean) | None needed | `2743` frames (`561.04 s`), `634` longframes, whole max `475.8 ms`, GPU avg `21.9 ms` (max `97.9 ms`) | Normal; **PASS** (`expA_0_0.log`) |
| B | `0` | `1` | `0` (logcat clean) | None needed | `2832` frames (`415.33 s`), `741` longframes, whole max `572.5 ms`, GPU avg `21.4 ms` (max `97.3 ms`) | Identical to A; **PASS** (`expB_0_1.log`) |
| C | `1` | `0` | `0` (logcat clean) | None needed | `4705` frames (`430.92 s`), `435` longframes, whole max `341.3 ms`, GPU avg `28.3 ms` (max `109.5 ms`) | Identical to A; **PASS** (`expC_1_0.log`) |
| D | `1` | `1` | `0` (logcat clean) | None needed | `3741` frames (`385.66 s`), `525` longframes, whole max `984.4 ms` (frame 3370: guest CPU threads `0x100a`/`0x100c`, GPU `20.1 ms`), GPU avg `29.3 ms` (max `92.9 ms`) | One CPU scene-load FPS drop; visuals normal; **PASS** (`expD_1_1.log`) |

### Results & Remaining Uncertainty

1. **Overhead & Visuals**: Enabling `DM_VK_MALI_ROBUST_ACCESS=1` (`VkPhysicalDeviceFeatures.robustBufferAccess = VK_TRUE` on Mali `driverID = 9`) produced **no visible rendering differences** and **negligible GPU-time overhead** (`21.4 ms` vs `21.9 ms` at `OPT=0`; `29.3 ms` vs `28.3 ms` at `OPT=1` across longframes). The single `984.4 ms` hitch in Case D (frame 3370) had GPU time `20.1 ms` and was caused by guest CPU thread activity (`0x100a`/`0x100c`).
2. **Remaining Uncertainty**: Short runs (2,700–4,700 frames) did not reach the late-match frame region (~frame 24,660 in Match 2) where `0x...2c3` previously occurred in M6D-R. A reduction or absence of faults in short runs does **not** prove all underlying memory-validity issues are resolved — in particular, `robustBufferAccess` does not clamp raw `PhysicalStorageBuffer` / BDA accesses (`V.bda = 1`) or protect against Erratum 3786926 (`vkCmdBeginRendering()` / `VkImageView` handle reuse).

---

## 7. Recommended M6D-V Gameplay Configuration

For the upcoming M6D-V extended 2-match Gate A verification, use **Case D**:
```ini
DM_VK_MALI_STAGING=1
DM_VK_MALI_HOST_CACHED=0
DM_VK_MALI_READBACK_OPT=1
DM_VK_MALI_OPT_SCOPE=0
DM_VK_MALI_ROBUST_ACCESS=1
DM_VK_MALI_FAULT_TRACE=1
```
Keep `DM_VK_MALI_READBACK_OPT=0` and `DM_VK_MALI_ROBUST_ACCESS=0` as the compiled defaults until full 2-match M6D-V verification completes. Device `env.txt` has been cleaned and the app force-stopped.
