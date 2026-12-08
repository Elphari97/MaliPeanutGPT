# IC-B ASTC Crash Report — Persistent `libGLES_mali.so+0x1f810f0` SIGSEGV

- **Milestone**: Operation Infinity Castle — IC-B
- **Target Title**: Demon Slayer -Kimetsu no Yaiba- The Hinokami Chronicles 2 (`0100AD80208A8000`, UE 5.3.2, `1.80` / `v917504`)
- **Validated Baseline**: `0.12-h2b-eclipse` (`h2b-eclipse-validated`, `a8969569`, `153/153` profiles)
- **Primary Evidence**:
  - `0100AD80208A8000-20261203-221938.log` (ASTC OFF, `BC_ALIAS=0`)
  - `0100AD80208A8000-20261205-112045.log` (ASTC OFF, `BC_ALIAS=1`)
  - `0100AD80208A8000-20261205-163457.log` (ASTC ON, `BC_ALIAS=1`, user-confirmed)

---

## 1. Key Finding: Simple VRAM Exhaustion Is Weakened

Enabling `DM_VK_MALI_TEX_OUTPUT=1` (ASTC 4x4) in `163457.log` reduced sampled image memory by **~60%**:
- **ASTC OFF (`112045.log`)**: `images 2075 MiB`, total graphics `2734 MiB`, `BCn mem_cur=1941.8 MB`.
- **ASTC ON (`163457.log`)**: `images 835 MiB`, total graphics `1538 MiB`, `BCn mem_cur=741.8 MB`, `MemAvailable 1995 MiB`.

Despite ~1.2 GiB lower resident graphics memory and ~2 GiB `MemAvailable`, **the exact same crash occurred**:
`CRASH sig=11 addr=0x18 pc=0x73742160f0 (libGLES_mali.so+0x1f810f0) lr=0x73742160cc (libGLES_mali.so+0x1f810cc)` on a non-guest host thread.

---

## 2. Cross-Run Correlation: Compute Lane & Integer Image Retyping

Across both `112045.log` and `163457.log`, the crash occurs immediately after `DM_VK_CS_LANE` (`vka_pso.c:2439-2492`) is active:
- **`112045.log`**:
  - L736: `[dm] [vk] compute lane: 2 threads beside the graphics gate (DM_VK_CS_LANE)`
  - L737: `CRASH sig=11 addr=0x18 pc=0x73742160f0 (libGLES_mali.so+0x1f810f0)`
- **`163457.log`**:
  - L710: `compute lane: 2 threads beside the graphics gate (DM_VK_CS_LANE)`
  - L711: compute shader `78871d252d56dd51` integer image/texture retyping
  - L712: background pipeline concurrency reduced from 3 to 1
  - L713: `CRASH sig=11 addr=0x18 pc=0x73742160f0 (libGLES_mali.so+0x1f810f0)`

In `vka_pso.c:2444-2492`, `DM_VK_CS_LANE=2` spawns 2 `vk-cslane` threads that compile compute pipelines (`cs_build`) **outside** the graphics gate (`vka_psogate.h`), running concurrently with graphics pipeline compilation inside `libGLES_mali.so`.

---

## 3. Updated Root-Cause Hypotheses

1. **H1 (P0) — Concurrent Driver Pipeline/Shader Compilation Race in `libGLES_mali.so` (`DM_VK_CS_LANE=2`)**: `vk-cslane` threads compiling compute pipelines (including integer-retyped variants like `78871d252d56dd51`) concurrently with graphics pipeline builds or driver state updates trigger a NULL-struct dereference (`addr=0x18`) in `libGLES_mali.so+0x1f810f0`.
2. **H2 (P1) — Driver-Internal Compiler/Descriptor Bug on Integer-Retyped Compute Shaders**: Specific retyped compute shader (`78871d252d56dd51`) or incompatible ASTC/RGBA8 image-view state triggers a NULL dereference in `libGLES_mali.so` during `vkCreateComputePipelines` / `vkCreateImageView`.
3. **H3 (P2) — Transient Driver-Private Allocation Failure**: Unchecked NULL return on a driver-internal allocation during concurrent compilation.

---

## 4. ONE Highest-Value Next Diagnostic Experiment (Zero Rebuild)

- **Test `DM_VK_CS_LANE=0`** on Demon Slayer (`0100AD80208A8000`) with the existing `0.12-h2b-eclipse` APK (keeping `DM_VK_MALI_TEX_OUTPUT=1` / ASTC ON).
- **Why**: `DM_VK_CS_LANE=0` is an existing ENV switch (`vka_pso.c:2469`) that has **never been tested** on Demon Slayer, and `compute lane: 2 threads` initialized immediately before the crash in both `112045.log` (L736->L737) and `163457.log` (L710->L713). Disabling it routes compute pipeline builds through the serialized graphics gate without any APK rebuild.
