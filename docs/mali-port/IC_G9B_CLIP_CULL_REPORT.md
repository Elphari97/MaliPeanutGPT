# IC-G9B Clip/CullDistance Investigation — `206f0c6f284f21e1`

- **Milestone**: Operation Infinity Castle — IC-G9B
- **IC-G9A Result (`0100AD80208A8000-20261205-175104.log`)**: **FAILED TO RESOLVE CRASH** (`DM_VK_VIN_DYN=0` confirmed: `vin=1`, `dyn=20`, `pc=0x0`, `6692`-byte SPIR-V, identical `libGLES_mali.so+0x1f810f0` crash).

---

## 1. `gl_PerVertex` Clip/CullDistance Audit (`206f0c6f284f21e1_v0_6692.spvasm`)

- **Declarations (L20–23, L82–85, L109)**:
  - `gl_PerVertex` = `{ vec4 gl_Position, float gl_PointSize, float gl_ClipDistance[8], float gl_CullDistance[1] }`.
  - Combined size = `8 + 1 = 9` elements.
  - `OpCapability ClipDistance` and `OpCapability CullDistance` are **absent** from L6–11.
- **Accesses (L184–199)**:
  - `gl_ClipDistance[0..7]` (member `2`) is only zero-initialized (`OpStore %143..%154 %float_0`).
  - `gl_CullDistance[1]` (member `3`) is **never** read or written.
- **Safety**: Stripping `ClipDistance` and `CullDistance` from `gl_PerVertex` (leaving `{Position, PointSize}`) and removing the 8 `0.0` stores to member `2` is **100% semantically safe** for `206f0c6f284f21e1`.

---

## 2. ONE Targeted Next Experiment (Awaiting Approval)

Implement opt-in **`DM_VK_VS_NOCLIP=1`** (default OFF, restricted to `VK_DRIVER_ID_ARM_PROPRIETARY`, `206f0c6f284f21e1`, `ns=1`) in `vka_shader.c` / `vka_pso.c` to rewrite `gl_PerVertex` to `{vec4 Position, float PointSize}` and drop the `ClipDistance` zero-stores, then validate with `spirv-val.exe --target-env vulkan1.3` and test on `Stock Driver`.
