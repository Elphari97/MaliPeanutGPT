# M11R — Concise Resumption Handover

**Completed**: `2026-12-03` on branch `m11-operation-hyrule` (`af0b5b39`, tag `m11b-bcrt-validated`, clean tree).  
**External Checkout**: `D:\mali-m11r-research\` (`BOTWRecompAndroid` @ `f148bf57`, `TOTKDroid` @ `a6a30458`, `xendroid-mali` @ `79439d17`).  
**Production Code Modified**: **None** (research-only milestone).

---

## 1. Single Highest-Priority Next Action (M11C)

**Implement `pass_dup_null` (Duplicate Color Attachment Slot Deduplication) in `dm/gfx/vk_android/vka_draw.c`**:
- **Reference**: `D:\mali-m11r-research\BOTWRecompAndroid\runtime\nvn\vulkan\exec.c`:
  - `begin_pass()` (L2674–2687): detect duplicate `imageView` across `ca[0..ncolor-1]`; keep the slot written by channel mask, set the duplicate slot to `VK_NULL_HANDLE` / `VK_FORMAT_UNDEFINED`, and record bitmask `pass_dup_null`.
  - `draw_()` (L8575): if a subsequent draw writes to a bit in `pass_dup_null`, split/restart the render pass.
- **Target in MaliPeanutGPT**: `dm/gfx/vk_android/vka_draw.c` (`rp_begin()` L795–837 and `vka_draw()`).
- **Why**: Directly explains BOTW's Link & Shrine pitch-black silhouettes (with blue fog/particles/HUD intact) on Mali TBDR (`r49p1`). Zero expected risk to FC27.

---

## 2. Quick-Reference Pointers for Future Milestones

| Milestone | Task | Exact External Reference |
|---|---|---|
| **M11C** | Duplicate RT slot deduplication (`pass_dup_null`) | `BOTWRecompAndroid/runtime/nvn/vulkan/exec.c` L2674–2687, L8575 |
| **M11D** | Non-BCn CPU-backed RT `LOAD_OP_LOAD` upload (`7077d56`) | `BOTWRecompAndroid/runtime/nvn/vulkan/exec.c` L2244–2395 |
| **M11D/E** | Software linear filter `slin` for `0x2a` (`a106b0c`) | `BOTWRecompAndroid/runtime/nvn/vulkan/textures.c`, `maxwell/translate.c` |
| **M11D** | Non-comparison sampler `vk_sampler_plain` | `BOTWRecompAndroid/runtime/nvn/vulkan/textures.c` |
| **Post-M11C** | LSFG 1x1 `c->blank` for `!null_desc` (`e3ccd7a`) | `BOTWRecompAndroid/runtime/nvn/vulkan/lsfg/lsfg_chain.c` L218 |
| **Op 4W** | `nlclear`, `depth_none_on`, `DETACH`, `BARRIER_FRAG`, `O(1) views_forget`, `TexContentCache`, `PREROTATE` | `BOTWRecompAndroid/exec.c` L2716; `TOTKDroid` `926862c`, `a3a9130`, `06be247`, `84feb47`, `7fa2ed6` |
| **Driver Compat** | `vk_arm_driver_major()`, Arm erratum 3787671 (`r42–r47`) | `BOTWRecompAndroid/device_compat.h` L67–109; `TOTKDroid` `e5593e5` |
