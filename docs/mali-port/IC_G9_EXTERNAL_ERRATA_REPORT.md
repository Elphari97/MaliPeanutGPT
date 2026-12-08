# IC-G9 External Driver Errata Report — Demon Slayer (`0100AD80208A8000`)

- **Milestone**: Operation Infinity Castle — IC-G9 (External Driver Errata Investigation)
- **Current Diagnostic APK**: `0.17-icg8-diagnostic` (`dev.nxnative.peanutmali.m9b4.test`)
- **Device**: Xiaomi 15T Pro, Mali-G925 Immortalis MC12, Stock ARM `r49p1`, Vulkan `1.3.278`

---

## 1. Historical ENV Experiment Summary

- **Memory Pressure** (`TEX_OUTPUT=0` 2734 MiB -> `TEX_OUTPUT=1` 1538 MiB -> `+RAM Saver` 1469 MiB, `MemAvailable 2593 MiB`): All produced the identical `libGLES_mali.so+0x1f810f0` (`addr=0x18`) crash. Substantially weakened.
- **Concurrency / Compilation** (`CS_LANE=0`, `PSO_ASYNC=0`, `PREWARM=0`, `ENC=0`, `WORKER=0`): Crash persisted synchronously on `RHIThread` (`0x1019`).
- **Pipeline Cache** (`DM_VK_PCACHE=0` disk only, `DM_VK_PCACHE_NULL=1` `pc=0x0`): Crash persisted. Eliminated.
- **Shader Padding** (`DM_VK_VS_NOPAD=1`, `6692 -> 5576` B): Stripped 17 `dm_pad` outputs; crash persisted.
- **Pipeline Feedback** (`DM_VK_PSO_NO_FEEDBACK=1`, `pNext=0x0`): Crash persisted.

---

## 2. Completed `VS_NOPAD × PSO_NO_FEEDBACK` Matrix

| `DM_VK_VS_NOPAD` | `DM_VK_PSO_NO_FEEDBACK` | Result |
|---:|---:|---|
| 0 | 0 | Same crash (`libGLES_mali.so+0x1f810f0`) |
| 1 | 0 | Same crash (`172856.log`) |
| 1 | 1 | Same crash |
| 0 | 1 | Same crash (`173537.log`, L819–821, `pNext=0x0`) |

*(Note: earlier `DM_VK_VS_PSO_NO_FEEDBACK` run classified as **INVALID TEST** due to typo.)*

---

## 3. Confirmed Failing Pipeline Identity

- **Shader**: `206f0c6f284f21e1` (`6692` B, `VK_SHADER_STAGE_VERTEX_BIT`, `ns=1`, no FS)
- **Attachments**: `ncol=0`, `dfmt=129` / `sfmt=129` (`D24_UNORM_S8_UINT`), `samp=1`, `blend=0`, `rp` (classic RP, imageless FB), `sub=0`
- **State**: `topo=3` (triangle list), `vin=0` (`VK_DYNAMIC_STATE_VERTEX_INPUT_EXT`), `dyn=21`, `pc=0x0`, `pNext=0x0`
- **Call Chain**: `vka_gfx_pipeline()` -> `gfx_build()` -> `pstate_fill()` -> `full_pipeline()` -> `vkCreateGraphicsPipelines()`

---

## 4. Stock vs Faux123 Differential Evidence

- **Faux123 (`172400.log`)**: `PanVK` Vulkan `1.4.363`, GPL enabled, linked `VS 206f0c6f284f21e1` + `FS absent` in `0.8 ms`, reached frame `677` (`~29.4 FPS`, `GPU p50 22.3 ms`, `p90 23.6 ms`) with **byte-for-byte identical** `6692`-byte SPIR-V (`SHA-256 220901541DE62A6F0654088EAB99B76A969260AF5D2967F4B744083A9F8D83BF`).
- **Limitation**: Faux123 uses GPL (`gpl_link`), whereas stock `r49p1` lacks GPL and uses `full_pipeline()`.

---

## 5. External Project Findings

1. **Winlator Vortek (`leegao.github.io/winlator-internals/2025/06/02/Vortek2.html`)**:
   - **GPU/Driver**: ARM Mali (various).
   - **Finding**: Mali GPUs often lack/mishandle `ClipDistance`/`CullDistance` in SPIR-V; Vortek strips/emulates `ClipDistance`/`CullDistance`.
   - **Relevance to `206f0c6f284f21e1`**: Disassembly shows `gl_PerVertex` declares `gl_ClipDistance[8]` (written `0.0` in L184–199) and `gl_CullDistance[1]` (unwritten), **without** `OpCapability ClipDistance` / `OpCapability CullDistance` in the header.
2. **Bionic Vulkan Wrapper (`github.com/leegao/bionic-vulkan-wrapper/issues/50`)**:
   - **GPU/Driver**: ARM Mali (`< r48p0` / `< r55p0`).
   - **Finding**: Extended dynamic state (`VK_EXT_extended_dynamic_state` / dynamic vertex input / `vkCmdBindVertexBuffers2`) causes crashes/erratic behavior on pre-`r55p0` Mali drivers.
   - **Relevance**: Stock driver is `r49p1` (`< r55p0`), and `pstate_fill()` uses `21` dynamic states including `VK_DYNAMIC_STATE_VERTEX_INPUT_EXT` (`V.vin_dyn=1`).
3. **BananaNative (`git.eden-emu.dev/moceure/BananaNative/pulls/653`)**:
   - **Finding**: `LARECOMP_MALI_TRANSIENT_TRIM=1` for Mali transient buffer memory management (not a dynamic-state pipeline crash).
4. **ARM Community (`community.arm.com/.../51705`)**:
   - **GPU/Driver**: Mali-G57 (`vkCreateGraphicsPipelines` crash with tessellation). Recommends `VK_LAYER_KHRONOS_validation` and stage/interface isolation.

---

## 6. Applicable vs Non-Applicable Workarounds

- **Applicable (Existing ENV, Zero Rebuild)**: `DM_VK_VIN_DYN=0` (`vka_dev.c:519`) disables `VK_EXT_vertex_input_dynamic_state` (`VK_DYNAMIC_STATE_VERTEX_INPUT_EXT`), putting vertex input into `P->vi` (`dyn` `21 -> 20`). Directly tests pre-`r55p0` Mali dynamic vertex input errata.
- **Not Yet Tested (Code Change)**: Stripping `gl_ClipDistance[8]` / `gl_CullDistance[1]` when unused/missing capabilities.
- **Non-Applicable / Already Eliminated**: `DM_VK_PCACHE_NULL=1`, `DM_VK_VS_NOPAD=1`, `DM_VK_PSO_NO_FEEDBACK=1`, `LARECOMP_MALI_TRANSIENT_TRIM`.

---

## 7. Device Capabilities & Limits (Obtained vs Missing)

- **Obtained**: `vka_dev.c:303,338` enables all features returned by `vkGetPhysicalDeviceFeatures2`.
- **Missing Evidence**: Exact numeric values of `shaderClipDistance`, `shaderCullDistance`, `maxClipDistances`, `maxCullDistances`, `maxCombinedClipAndCullDistances`, and `maxVertexOutputComponents` on stock `r49p1` vs Faux123 are not logged in existing runs.
- **Validation (`DM_VK_VALIDATE=1`)**: Supported in `vka_dev.c:145-149`, requires `libVkLayer_khronos_validation.so` on device/APK.

---

## 8. Ranked Remaining Hypotheses

1. **H1 (P0) — Mali `r49p1` (`< r55p0`) Dynamic Vertex Input (`VK_DYNAMIC_STATE_VERTEX_INPUT_EXT`) Bug in `ns=1` Pipeline**: Directly aligns with `bionic-vulkan-wrapper` #50 and is testable immediately via `DM_VK_VIN_DYN=0`.
2. **H2 (P1) — `gl_PerVertex` `ClipDistance[8]`/`CullDistance[1]` Declaration Without `OpCapability ClipDistance`/`CullDistance` (or `>8` Combined Limit)**: Aligns with Vortek Mali errata.
3. **H3 (P2) — Other `ns=1` Dynamic State (`EDS1/EDS2`) or `D24S8` Classic Render Pass Defect in `r49p1`**.

---

## 9. ONE Smallest Safe Next Experiment (Zero Rebuild)

- **Test `DM_VK_VIN_DYN=0`** on `0.17-icg8-diagnostic` (with `DM_VK_MALI_STAGING=1`, `DM_VK_MALI_TEX_OUTPUT=1`, `DM_VK_BREADCRUMB=1`, and all failed overrides `PCACHE_NULL`/`VS_NOPAD`/`PSO_NO_FEEDBACK` removed or `0`).
- **Why**: Zero rebuild, zero code changes, directly tests `H1` (`VK_EXT_vertex_input_dynamic_state` on `r49p1`).

---

## 10. Missing Evidence & Limitations

- Numeric `VkPhysicalDeviceLimits` (`maxVertexOutputComponents`, `maxClipDistances`, `maxCullDistances`, `maxCombinedClipAndCullDistances`) and `shaderClipDistance`/`shaderCullDistance` feature flags are not yet logged.
- `VK_LAYER_KHRONOS_validation` is not packaged in `0.17-icg8-diagnostic`.
