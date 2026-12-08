# IC-F Diagnostic Report — Vulkan API Breadcrumb Instrumentation (`0100AD80208A8000`)

- **Milestone**: Operation Infinity Castle — IC-F (Lock Dissection)
- **Diagnostic Version**: `0.13-icf-diagnostic` (`dev.nxnative.peanutmali.m9b4.test`, `153/153` profiles)
- **Target Title**: Demon Slayer -Kimetsu no Yaiba- The Hinokami Chronicles 2 (`0100AD80208A8000`, UE 5.3.2, `1.80` / `v917504`)

---

## 1. Instrumentation Design (`vka_crumb.h`, `vka_crumb.c`)

- **Opt-In Gate**: Controlled by `DM_VK_BREADCRUMB=1` (registered in `vka_ctl.c` and `docs/env_switches.tsv`). Disabled by default with a single `__builtin_expect(g_vka_crumb_on, 0)` check.
- **Preallocated, Lock-Free Recording**:
  - 64 preallocated per-thread slots (`g_threads[64]`), each tracking its `in_flight` record and a 16-entry per-thread ring buffer.
  - 64-entry global cross-thread ring buffer (`g_global[64]`) with atomic monotonic sequence numbers (`seq0`/`seq1` torn-write guard).
  - Useful whether the `SIGSEGV` occurs on a guest/host thread or an internal Mali driver thread.
- **Covered Vulkan APIs**:
  - `vkCreateComputePipelines`, `vkCreateGraphicsPipelines`, `vkCreateShaderModule`, `vkCreateImageView`
  - `vkUpdateDescriptorSets`, `vkCmdPushDescriptorSetKHR`, `vkCmdBindDescriptorSets`
  - `vkCmdDispatch`, `vkQueueSubmit`
  - `vkDestroyPipeline`, `vkDestroyImageView`, `vkResetDescriptorPool`, `vkDestroyShaderModule`
- **Context Tagged**: `vka_crumb_tag()` / `vka_crumb_untag()` in `vka_pso.c` (`cs_build`) and `vka_shader.c` (`vka_shader_img_module`) record `shader_hash`, `umask`, `smask`, and `fmask`.
- **Async-Signal-Safe Crash Dumper**: `vka_crumb_dump()` is registered via `crash_set_vk_dump()` in `dm/host/crash.c` and writes directly to `fd 2` (`write()`) without `malloc`, `fprintf`, or locks.

---

## 2. Controlled Reproduction Instructions (IC-F Gate)

Run Demon Slayer (`0100AD80208A8000`) with the IC-D inline configuration plus the new diagnostic switch:

```text
DM_VK_MALI_STAGING=1
DM_VK_MALI_TEX_OUTPUT=1
DM_VK_CS_LANE=0
DM_VK_PSO_ASYNC=0
DM_VK_PREWARM=0
DM_VK_ENC=0
DM_VK_WORKER=0
DM_VK_BREADCRUMB=1
```

- **Primary Objective**: Identify any unmatched `INFLIGHT` `ENTER` record (exact Vulkan API, thread ID, shader hash, retyping masks, and handles) or, if none, the exact recent cross-thread call sequence preceding `libGLES_mali.so+0x1f810f0`.

---

## 3. IC-F Result (`0100AD80208A8000-20261205-170141.log`)

- **Captured In-Flight API**: `INFLIGHT seq=193061 tid=15783 ENTER vkCreateGraphicsPipelines h0=0x7486490530 p=1,1` (`count=1, stageCount=1`), immediately preceded by `vkCreateShaderModule` (`codeSize=6692`, `res=0`, `h0=0x75561c8f80`).
- **Next Phase**: See [IC_G1_GRAPHICS_PIPELINE_REPORT.md](IC_G1_GRAPHICS_PIPELINE_REPORT.md).
