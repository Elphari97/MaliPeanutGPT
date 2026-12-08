# IC-G4 Nichirin Blade Report — `DM_VK_PCACHE=0` Audit & SPIRV-Tools Recovery

- **Milestone**: Operation Infinity Castle — IC-G4 (Nichirin Blade)
- **Evidence Log**: `0100AD80208A8000-20261205-171420.log` (`0.14-icg2-diagnostic`, `DM_VK_PCACHE=0`)
- **Crashing Call**: `vkCreateGraphicsPipelines` (`seq=195837`, `tid=25234`, shader `206f0c6f284f21e1`, `6692` B, `pc=0x7595336160`)

---

## 1. `DM_VK_PCACHE=0` Semantics Audit (`vka_pso.c:205-225`)

- `DM_VK_PCACHE=0` sets `g_pc_path[0] = 0`, which disables **disk persistence only** (`pipeline cache (none: DM_VK_PCACHE=0): 0 bytes read`).
- `pc_open_once()` still creates an empty in-memory `VkPipelineCache` (`g_pc`), and `full_pipeline()` (`vka_pso.c:666`) passes `g_pc` (`0x7595336160`) to `vkCreateGraphicsPipelines`.
- Therefore, **the in-memory `VkPipelineCache` hypothesis is NOT yet eliminated**.

---

## 2. SPIRV-Tools Recovery (Windows NDK)

Located official `SPIRV-Tools` binaries in Android NDK `28.2.13676358`:
- `<USER_HOME>\AppData\Local\Android\Sdk\ndk\28.2.13676358\shader-tools\windows-x86_64\spirv-val.exe`
- `<USER_HOME>\AppData\Local\Android\Sdk\ndk\28.2.13676358\shader-tools\windows-x86_64\spirv-dis.exe`

---

## 3. ONE Targeted Diagnostic Proposal (Awaiting Approval Before Building)

Add two opt-in diagnostic hooks (gated behind `DM_VK_BREADCRUMB=1` / `DM_VK_PCACHE_NULL=1`, zero effect when off):
1. **`DM_VK_PCACHE_NULL=1`**: Pass `VK_NULL_HANDLE` instead of `g_pc` in `full_pipeline()` (`vka_pso.c:666`).
2. **Bounded SPIR-V Capture**: When `DM_VK_BREADCRUMB=1` and `s->key == 0x206f0c6f284f21e1`, write the exact runtime `6692`-byte SPIR-V to `$DM_TEMP/206f0c6f284f21e1.spv` right before `vkCreateShaderModule` (outside the signal handler).

**Expected Result**:
- Distinguishes an **in-memory `VkPipelineCache` defect** (`DM_VK_PCACHE_NULL=1` passes) from a **Mali compiler / SPIR-V defect** (`DM_VK_PCACHE_NULL=1` still crashes), while providing the exact `206f0c6f284f21e1.spv` for `spirv-val.exe --target-env vulkan1.3` and `spirv-dis.exe`.
