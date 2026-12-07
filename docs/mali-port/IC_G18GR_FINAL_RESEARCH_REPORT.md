# IC-G18G-R — Final Blade Research Report & Gate Verdict

- **Date**: `2026-12-07`
- **Branch / Checkpoint**: `operation-hyrule-ii` (`HEAD = 2d180a5a`), zero production code modified, zero APKs built or installed, all `153/153` profiles preserved.
- **Target**: *Demon Slayer -Kimetsu no Yaiba- The Hinokami Chronicles 2* (`0100AD80208A8000`, Update `v1.80 / 917504`) on Xiaomi 15T Pro (`Mali-G925-Immortalis MC12`, ARM stock Vulkan `v1.r49p1-03bet0`).
- **Elapsed Research Time**: **`35 minutes`** (started `08:10`, completed `08:45`; well within `60 min` target and `90 min` hard budget).
- **Evidence Manifest**: `.mali-dev/diagnostics/ic-g18gr/sha256_manifest.json` (`683` archived files: firmware netlists, corpus inventory, 15 Phase C SPIR-V modules, 12 Phase D SPIR-V modules, ARM64 probe source/binary, raw logs, and 600 device readbacks).

---

## 1. Final Gate Verdict

### **RECOMMENDATION: A — READY FOR IC-G19 GENERAL IMPLEMENTATION**

> [!IMPORTANT]
> **IC-G19 REMAINS STRICTLY LOCKED** until explicit approval from the Project Owner and Technical Lead. No production code was modified during IC-G18G-R.

---

## 2. Summary of Completed Phases & Evidence Classifications

| Phase | Objective | Key Verified Findings | Classification | Detailed Report |
|---|---|---|---|---|
| **A. Register `0x650` Provenance** | Bounded `GM20B` / `nvgpu` / Nouveau / `deko3d` audit for `0x1940` (`0x650`) | NVIDIA `clb197.h` confirms `0x1940` (`0x650`) encoding (`0=CLIP`, `1=CULL`). NVIDIA's official Tegra X1 binary golden-context firmware **`gm20b/gr/sw_method_init.bin`** (`-> gm200/gr/sw_method_init.bin`, `idx=1176`) **explicitly writes `class=0xB197 reg=0x650 = 0x00000000` (`CLIP`)** on every context creation (replayed by `ctxgm20b.c:64`). Corroborated by retail Switch `deko3d` (`0x544=0xFF`, `0x64f=0x181D`, 0 writes to `0x650`) and real guest `subsdk0` (`0` writes to `0x650` over `446,400` draws). | **`VERIFIED`** (silicon firmware & `deko3d`) + **`SUPPORTED INFERENCE`** (uninspected Horizon OS `nvdrv`) | [IC_G18GR_0650_PROVENANCE_REPORT.md](IC_G18GR_0650_PROVENANCE_REPORT.md) |
| **B. Full Shader Inventory** | Scan 100% of Demon Slayer v1.80 shader corpus | Matched **`128,449 / 128,449` (`100.00%`)** of `shader_map.tsv` (`16,538` VS, `101,593` PS, `10,314` CS, `4` GS, `0` TCS, `0` TES). **`11,926 / 16,538` (`72.11%`)** of VS write `ClipDistance` — **100% static plane 0 (`0x01`)**, `0` dynamic indexing, max generic varying loc `<= 7` (out of `32`). `0/4` GS touch `ClipDistance`; `0/101,593` PS read `ClipDistance`. | **`VERIFIED`** | [IC_G18GR_SHADER_INVENTORY.md](IC_G18GR_SHADER_INVENTORY.md) |
| **C. Exact HLE Compiler Probe** | Test real HLE SPIR-V `206f0c6f284f21e1`, `7ae2d605ff360404`, `d64c6e2e7d9f058c` on ARM stock `r49p1` | Freshly translated `206f0c6f284f21e1` matched archived IC-G11A device dump byte-for-byte. `15/15` SPIR-V 1.3 modules passed `spirv-val`. On Xiaomi 15T Pro (`r49p1`, `fork()`ed): `M1` (`orig VS-only`), `M2` (`orig VS + empty FS`), `M3a` (`const 0.0f` store), and `S1` (`orig secondary pair`) all reproducibly **`SIGSEGV (11)` (`2/2`)** — proving any static `OpStore` to `BuiltIn ClipDistance` crashes `libGLES_mali.so`. Both **production candidates** (`M4` lowered primary + synth discard FS: `8.14–8.39 ms`; `S3` lowered secondary + prologue-discard FS: `13.69–13.98 ms`) compiled **`VK_SUCCESS` (`2/2`)**. | **`VERIFIED`** | [IC_G18GR_PIPELINE_TEST_MATRIX.md](IC_G18GR_PIPELINE_TEST_MATRIX.md) |
| **D. Coupled Rendering Equivalence** | Coupled `GEQUAL` PrePass → `EQUAL` 7-RT BasePass + Stencil (`0x5A`) + SSBO Atomics on same `D24S8` | On ARM stock `r49p1` (`0/300` repro mismatches, `36.0°C`), both `E_opaque` and `E_masked` achieved **`0` coverage diff, `0` `EQUAL` coupling drop, `0` S8 error, `0` RT0..RT6 error, and exact atomics** across all 5 finite cases (`pos_ctrl`, `all_neg`, `mixed_w3`, `neg_zero`, `near_clip`). Negative controls `F_omit` and `Ea_early` failed as expected. Nonfinite `nan_vert` failed (`4315` pixels rendered), documenting a verified Mali interpolator/compiler `NaN` limitation. | **`VERIFIED`** (finite coupled equivalence + nonfinite limitation) | [IC_G18GR_RENDERING_EQUIVALENCE_REPORT.md](IC_G18GR_RENDERING_EQUIVALENCE_REPORT.md) |
| **E. IC-G19 Architecture Proposal** | Minimal general capability-based lowering in `vka_spvpatch.c` / `vka_shader.c` / `vka_pso.c` | Clean `!V.clip_dist` capability-gated lowering at `pstate_fill()` with **zero `vka_gkey` / `vka_pwlist` layout changes**, full prewarm/async/`csm_pfb` compatibility, 8 fail-closed admission guards, reversible via `DM_VK_MALI_CLIP_EMU=0/1`, and zero runtime path impact on FC27/Adreno/Turnip. | **`VERIFIED`** (design audit) | [IC_G19_IMPLEMENTATION_PROPOSAL.md](IC_G19_IMPLEMENTATION_PROPOSAL.md) |

---

## 3. Unresolved Blockers & Explicit Risk Register

1. **Proprietary Horizon OS `nvdrv` Binary**: Not directly inspected (`SUPPORTED INFERENCE` via primary NVIDIA `GM20B` `sw_method_init.bin` + `deko3d` + real `subsdk0`). No further research warranted.
2. **Nonfinite `NaN` ClipDistance (`VERIFIED` Limitation)**: Mali-G925 `r49p1` does not discard `NaN` smooth varyings even with `!(d >= 0.0)`. Acceptable for finite UE5 geometry; documented explicitly.
3. **Gameplay Performance & Visual Validation (Deferred to IC-G19)**: Synthesized FS on `ns=1` PrePass and late-Z on `ns=2` BasePass have not yet been benchmarked in live Demon Slayer gameplay (no production APK built during IC-G18G-R). If IC-G19 is approved, Demon Slayer gameplay + FC27/BOTW/Stray regression will validate actual frame rate, visuals, and power.

---

## 4. Workspace Integrity & Next Step

- **Workspace Changes**: Strictly limited to `docs/mali-port/` reports + `STATE.md`, `ROADMAP.md`, `DECISIONS.md` and ignored `.mali-dev/diagnostics/ic-g18gr/` artifacts. Zero production C/C++/Java/Gradle files modified.
- **Next Step (Awaiting Owner & Technical Lead Decision)**:
  - **If Option A is approved**: Unlock **IC-G19** — implement `vka_spv_clip_*` in `vka_spvpatch.c` + host unit tests (`spirv-val`), wire into `vka_shader.c` / `vka_pso.c` behind `!V.clip_dist` + `DM_VK_MALI_CLIP_EMU=1`, build 153-profile APK, validate Demon Slayer gameplay + FC27/BOTW/Stray regression, then transition to **Operation Polish**.
  - **If Owner prefers immediate release**: Defer Infinity Castle at this clean checkpoint and proceed directly to **Operation Polish** + **Operation Guardian**.
