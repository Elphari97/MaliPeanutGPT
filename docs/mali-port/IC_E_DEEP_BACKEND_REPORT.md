# IC-E Deep Backend Investigation Report — Demon Slayer (`0100AD80208A8000`)

- **Milestone**: Operation Infinity Castle — IC-E
- **Target Title**: Demon Slayer -Kimetsu no Yaiba- The Hinokami Chronicles 2 (`0100AD80208A8000`, UE 5.3.2, `1.80` / `v917504`)
- **Validated Baseline**: `0.12-h2b-eclipse` (`h2b-eclipse-validated`, `a8969569`, `153/153` profiles)
- **Device**: Xiaomi 15T Pro (Dimensity 9400+, ARM Mali-G925 Immortalis MC12, Stock Vulkan `1.3.278`, `v1.r49p1-03bet0`)

---

## 1. Updated Historical Experiment Matrix

All ENV-based isolation experiments (RAM Saver + ASTC ON, `DM_VK_CS_LANE=0`, `DM_VK_PSO_ASYNC=0` + `DM_VK_PREWARM=0`, and IC-D full inline `DM_VK_CS_LANE=0 DM_VK_PSO_ASYNC=0 DM_VK_PREWARM=0 DM_VK_ENC=0 DM_VK_WORKER=0`) reproduced the **exact same crash**:
- `CRASH sig=11 addr=0x18 pc=0x73742160f0 (libGLES_mali.so+0x1f810f0) lr=0x73742160cc (libGLES_mali.so+0x1f810cc)`

See [IC_TEST_MATRIX.md](IC_TEST_MATRIX.md) for the full table.

---

## 2. Verified Crash Thread & Call Chain (IC-D)

In **IC-D** (`0100AD80208A8000-20261205-164601.log`, inline execution with `enc=0`, `worker=0`, `prewarm=0`, `cs_lane=0`, `pso_async=0`):
- **Crash Thread**: Guest thread `0x1019` (`RHIThread`), last guest SVC `0x1c`, guest call site `sdk+0xe33db0`.
- **Significance**: Because `WORKER=0` and `ENC=0` run Vulkan translation inline on `RHIThread`, this substantially downgrades `vk-cslane`, `vk-worker`, `vk-encoder`, and `pso_async` application-side concurrency as primary suspects (without conclusively eliminating all concurrency effects), and points to a synchronous call on `RHIThread`'s inline NVN-to-Vulkan path.

---

## 3. Exact Crashing Vulkan API & Suspect Shaders

- Existing logs do not bracket individual `vkCreateComputePipelines` / `vkCreateImageView` / `vkCmdDispatch` / `vkQueueSubmit` calls, so the exact Vulkan API inside `libGLES_mali.so+0x1f810f0` cannot be proven from logs alone without a breadcrumb.
- **Suspect Sequence**: In IC-D, the crash occurs immediately after integer image retyping (`vka_shader_img_module()` in `vka_shader.c:851`) and compute pipeline activity (`cs_build()` in `vka_pso.c:2548`) involving `be25b30a86739558` (alongside earlier `9fa4662912a9c257`, `78871d252d56dd51`, `e6d89c8bdb79bc30`, `a783e2be192653e1`).

---

## 4. Cross-Thread Submission & Warnings Audit

- **`submission commit on another thread than the first`** (`vka_exec.c:871-876`): Emitted by `sub_commit()` when `tp` changes threads. With `DM_VK_WORKER=0`, guest threads (`RHIThread`) call `sub_commit()` directly; this is a diagnostic warning for `g_post`/`g_carry` thread affinity, not a Vulkan spec violation by itself.
- **ASTC `VkFormat 157` -> `VkFormat 37` views & `NVN 0x41 -> 0x41` draw fallback**: Handled fallback paths; the crash predates ASTC (`112045.log`, `221938.log`), so ASTC-specific warnings are not the root cause.

---

## 5. Ranked Root-Cause Hypotheses

1. **H1 (P0) — `vkCreateComputePipelines` Driver Crash on Integer-Retyped Compute Shader (`be25b30a86739558` / `78871d252d56dd51`)**: `vka_spv_img_retype` produces SPIR-V or pipeline state that triggers a NULL-struct dereference (`addr=0x18`) in `libGLES_mali.so+0x1f810f0`.
2. **H2 (P1) — Invalid / Incompatible `VkImageView` or Descriptor State**: `null_desc=0` + integer-retyped storage image/texture binding or stale `VkImageView` handle.
3. **H3 (P2) — Driver-Internal Compiler / Allocation Failure** inside `libGLES_mali.so`.

---

## 6. ONE Minimal Diagnostic Patch Proposal (Zero Production Risk)

Add a lock-free, allocation-free **per-thread Vulkan call breadcrumb ring buffer** (`_Thread_local`, 16 entries) in `dm/gfx/vk_android/`:
- Records `(seq, tid, api_id, enter/exit, shader_hash, umask, smask, VkResult)` around:
  - `vkCreateComputePipelines` (`cs_build`)
  - `vkCreateGraphicsPipelines`
  - `vkCreateImageView`
  - `vkCmdPushDescriptorSetKHR` / `vkUpdateDescriptorSets`
  - `vkCmdDispatch`
  - `vkQueueSubmit`
- On `SIGSEGV`, the crash handler dumps the crashing thread's last 16 breadcrumbs (and `api_id` currently in-flight with `enter` but no `exit`).
- **Expected Result**: Pinpoints the exact Vulkan API, shader hash, and resource/mask state inside `libGLES_mali.so+0x1f810f0` in a single run.
