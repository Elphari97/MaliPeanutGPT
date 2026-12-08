# IC-G11 Sunlight Report — Semantics-Aware `DM_VK_VS_NOCLIP=1`

- **Milestone**: Operation Infinity Castle — IC-G11 (Sunlight)
- **Diagnostic APK**: `0.19-icg11-diagnostic` (`dev.nxnative.peanutmali.m9b4.test`, `153/153` profiles)

---

## 1. Semantics-Aware Eligibility Analyzer (`vka_shader_noclip_module`)

Generalized `DM_VK_VS_NOCLIP=1` (opt-in, default OFF) in `vka_shader.c` and `vka_pso.c`:
- **Scope**: `VK_DRIVER_ID_ARM_PROPRIETARY`, vertex stage (`order[i] == 0 && !mesh`), no `ns == 1` restriction, no hardcoded shader hashes.
- **Eligibility Rules**:
  1. `OpCapability ClipDistance` (`32`) and `CullDistance` (`33`) must be absent (`cap_present` -> reject).
  2. `gl_PerVertex` `ClipDistance` / `CullDistance` members must be identified via `OpMemberDecorate BuiltIn` (`no_builtins` -> unchanged).
  3. Every `OpAccessChain` to `gl_PerVertex` must use a constant member index (`dynamic_index` -> reject).
  4. No `OpLoad` or non-store instruction may reference removed member access chains (`read_or_escape` -> reject).
  5. Every `OpStore` to a removed member access chain must store constant `0` / `OpConstantNull` (`nonzero_write` -> reject).
- **Caching & Diagnostics**: Per-shader thread-safe cache (`nc[1024]`) and bounded counters (`elig`, `trans`, `rej`, `hits`).

---

## 2. Validation Evidence

- `206f0c6f284f21e1_v0_6692.spv` (`6692` B, `SHA-256 22090154...`) -> `206f0c6f284f21e1_noclip.spv` (`6264` B, `SHA-256 9B8AE583...`, `removed_members=2`, `removed_stores=9`): both passed `spirv-val.exe --target-env vulkan1.3` (`exit=0`).

---

## 3. IC-G11 Test Protocol

Run on **Stock Driver** with:
```text
DM_VK_MALI_STAGING=1
DM_VK_MALI_TEX_OUTPUT=1
DM_VK_BREADCRUMB=1
DM_VK_VS_NOCLIP=1
```

---

## 4. IC-G11A Analyzer Regression Fix (`0.19.1-icg11a-diagnostic`)

- **Regression (`180321.log`)**: `206f0c6f284f21e1` was rejected with `read_or_escape` because the analyzer scanned literal operands in `OpConstant` / `OpName` / `OpDecorate` as IDs.
- **Fix (`vka_shader.c`)**: Skip literal-only opcodes (`OpName`, `OpMemberName`, `OpString`, `OpLine`, `OpSource*`, `OpConstant`, `OpSpecConstant`) and check only `w[i+1]` on `OpDecorate`/`OpMemberDecorate`.
