> [!WARNING]
> **Historical Archive Document (Superseded)**: This early planning document (pre-Milestone 1, `0.1-bringup` / `aad5e71`) is preserved for historical reference only. See [README.md](../../README.md) and [docs/mali-port/README.md](../mali-port/README.md) for current documentation.

# Káº¿ hoáº¡ch phÃ¡t triá»ƒn Mali-G925 (Shadow / Staging Buffer Plan)

TÃ i liá»‡u nÃ y tá»•ng há»£p toÃ n bá»™ káº¿t quáº£ kháº£o sÃ¡t há»‡ thá»‘ng Ä‘á»“ há»a Vulkan (`dm/gfx/vk_android`), xÃ¡c Ä‘á»‹nh cÃ¡c vá»‹ trÃ­ then chá»‘t vÃ  váº¡ch ra lá»™ trÃ¬nh ká»¹ thuáº­t chi tiáº¿t Ä‘á»ƒ há»— trá»£ **Mali-G925-Immortalis MC12** dÆ°á»›i cá» mÃ´i trÆ°á»ng `DM_VK_MALI_STAGING=1`.

---

## 1. Má»¥c tiÃªu & Äáº·c thÃ¹ pháº§n cá»©ng Target

- **Thiáº¿t bá»‹ má»¥c tiÃªu:** Mali-G925-Immortalis MC12, Android 17 (SDK 37), System Driver.
- **KÃ­ch thÆ°á»›c Subgroup:** 16.
- **CÃ¡c tÃ­nh nÄƒng Vulkan bá»‹ thiáº¿u trÃªn Mali:**
  1. `VK_EXT_map_memory_placed`: KhÃ´ng há»— trá»£ Ã©p Ä‘á»‹a chá»‰ áº£o (placed mapping) tá»« guest RAM vÃ o Vulkan memory.
  2. `VK_KHR_external_memory_fd` export: KhÃ´ng thá»ƒ export opaque file descriptor tá»« Vulkan memory Ä‘á»ƒ `mmap` cá»‘ Ä‘á»‹nh (khÃ´ng dÃ¹ng Ä‘Æ°á»£c giáº£i phÃ¡p `fd_alias` cá»§a Qualcomm).
  3. **BCn texture compression:** Mali khÃ´ng há»— trá»£ giáº£i mÃ£ pháº§n cá»©ng há» nÃ©n BC (BC1â€“BC7), chá»‰ há»— trá»£ ASTC vÃ  ETC2.
  4. `sparseBinding`: KhÃ´ng há»— trá»£ sparse residency memory (cáº§n fallback dense image).
- **Quy táº¯c phÃ¡t triá»ƒn báº¯t buá»™c (`.agents/rules/mali.md`):**
  - KhÃ´ng sá»­a logic HLE cá»§a `nnSdk` hoáº·c CPU loader.
  - Má»i sá»­a Ä‘á»•i pháº£i bá»c sau cá» `DM_VK_MALI_STAGING=1`.
  - LuÃ´n kiá»ƒm tra ká»¹ hÃ m, struct Vulkan chuáº©n trÆ°á»›c khi sá»­a.
  - Cháº¡y lá»‡nh build kiá»ƒm tra sau má»—i láº§n sá»­a.

---

## 2. Káº¿t quáº£ quÃ©t mÃ£ nguá»“n Vulkan Replay

### A. CÃ¡c vá»‹ trÃ­ kiá»ƒm tra Placed Maps / Placed Memory

| File | DÃ²ng | TÃªn hÃ m / ThÃ nh pháº§n | Chi tiáº¿t |
|---|---|---|---|
| [dm/gfx/vk_android/vka.h](file:///c:/Users/lydan/peanuts-native-mali/dm/gfx/vk_android/vka.h#L92) | 92 | `struct vka_dev` | Khai bÃ¡o cÃ¡c cá»: `int placed, placed_range, unmap_reserve, fd_alias, bda, uab;` |
| [dm/gfx/vk_android/vka.h](file:///c:/Users/lydan/peanuts-native-mali/dm/gfx/vk_android/vka.h#L241) | 241 | `vka_addr(...)` | Khai bÃ¡o API tra cá»©u Ä‘á»‹a chá»‰ guest sang `VkBuffer` vÃ  offset. |
| [dm/gfx/vk_android/vka_dev.c](file:///c:/Users/lydan/peanuts-native-mali/dm/gfx/vk_android/vka_dev.c#L31-L52) | 31â€“52 | `vka_placed_probe()` | Thá»­ nghiá»‡m map 64 KiB qua `vkMapMemory2KHR` khÃ´ng quáº£ng bÃ¡ (fallback cho Qualcomm 512.863). |
| [dm/gfx/vk_android/vka_dev.c](file:///c:/Users/lydan/peanuts-native-mali/dm/gfx/vk_android/vka_dev.c#L188) | 188 | `vka_dev_create()` | ÄÆ°a extension `VK_EXT_MAP_MEMORY_PLACED_EXTENSION_NAME` vÃ o danh sÃ¡ch báº­t cá»§a thiáº¿t bá»‹. |
| [dm/gfx/vk_android/vka_dev.c](file:///c:/Users/lydan/peanuts-native-mali/dm/gfx/vk_android/vka_dev.c#L241-L253) | 241â€“253 | `vka_dev_create()` | Truy váº¥n tÃ­nh nÄƒng `VkPhysicalDeviceMapMemoryPlacedFeaturesEXT fmp` trong chuá»—i `pNext`. |
| [dm/gfx/vk_android/vka_dev.c](file:///c:/Users/lydan/peanuts-native-mali/dm/gfx/vk_android/vka_dev.c#L284) | 284 | `vka_dev_create()` | GÃ¡n cá» `V.placed = placed && fmp.memoryMapPlaced; V.placed_range = placed && fmp.memoryMapRangePlaced;`. |
| [dm/gfx/vk_android/vka_dev.c](file:///c:/Users/lydan/peanuts-native-mali/dm/gfx/vk_android/vka_dev.c#L304-L311) | 304â€“311 | `vka_dev_create()` | Náº¿u `!V.placed`, gá»i `vka_placed_probe()` thá»­ Ä‘áº·t Ä‘á»‹a chá»‰. |
| [dm/gfx/vk_android/vka_dev.c](file:///c:/Users/lydan/peanuts-native-mali/dm/gfx/vk_android/vka_dev.c#L312-L315) | 312â€“315 | `vka_dev_create()` | Náº¿u khÃ´ng cÃ³ placed maps, thá»­ `vka_fd_probe()` (Qualcomm `fd_alias`). |
| [dm/gfx/vk_android/vka_dev.c](file:///c:/Users/lydan/peanuts-native-mali/dm/gfx/vk_android/vka_dev.c#L423) | 423 | `vka_dev_create()` | BÃ¡o lá»—i Ä‘á» nghiÃªm trá»ng: `if (!V.placed && !V.fd_alias) VRED("no placed maps or exported guest memory alias: guest memory stays anonymous and the GPU sees no memory pool");` |
| [dm/gfx/vk_android/vka_mem.c](file:///c:/Users/lydan/peanuts-native-mali/dm/gfx/vk_android/vka_mem.c#L65) | 65 | `placed_on()` | Äá»c biáº¿n mÃ´i trÆ°á»ng `DM_VK_PLACED` (máº·c Ä‘á»‹nh báº­t). |
| [dm/gfx/vk_android/vka_mem.c](file:///c:/Users/lydan/peanuts-native-mali/dm/gfx/vk_android/vka_mem.c#L500-L550) | 500â€“550 | `place()` | Thá»±c hiá»‡n Ä‘áº·t Ä‘á»‹a chá»‰ bá»™ nhá»› host vÃ o Vulkan `VkDeviceMemory` qua `vkMapMemory2KHR` (`VK_MEMORY_MAP_PLACED_BIT_EXT`). |
| [dm/gfx/vk_android/vka_mem.c](file:///c:/Users/lydan/peanuts-native-mali/dm/gfx/vk_android/vka_mem.c#L909-L914) | 909â€“914 | `vka_addr()` | Tra cá»©u Ä‘á»‹a chá»‰ trong danh sÃ¡ch cÃ¡c segment `g_sg` Ä‘á»ƒ láº¥y `VkBuffer` vÃ  offset. |
| [dm/gfx/vk_android/vka_mem.c](file:///c:/Users/lydan/peanuts-native-mali/dm/gfx/vk_android/vka_mem.c#L1021) | 1021 | `can_place()` | Äiá»u kiá»‡n tiÃªn quyáº¿t Ä‘á»ƒ táº¡o placed pool: `return size && vka_ok() && placed_on() && (V.placed || V.fd_alias);` |
| [dm/gfx/vk_android/vka_mem.c](file:///c:/Users/lydan/peanuts-native-mali/dm/gfx/vk_android/vka_mem.c#L1046-L1069) | 1046â€“1069 | `mtl_pool_add()` | Cá»•ng nháº­n memory pool; náº¿u `!can_place(size)` thÃ¬ pool khÃ´ng Ä‘Æ°á»£c Ä‘Æ°a vÃ o `g_sg`. |
| [dm/gfx/vk_android/vka_readiness.c](file:///c:/Users/lydan/peanuts-native-mali/dm/gfx/vk_android/vka_readiness.c#L49-L108) | 49â€“108 | `placed_memory_probe()` | Kháº£o sÃ¡t tÃ­nh nÄƒng placed maps Ä‘á»ƒ xuáº¥t bÃ¡o cÃ¡o sáºµn sÃ ng cho Launcher UI. |

---

### B. Vá»‹ trÃ­ táº¯t lá»‡nh váº½ (Draws and dispatches are off)

| File | DÃ²ng | TÃªn hÃ m | Chi tiáº¿t |
|---|---|---|---|
| [dm/gfx/vk_android/vka_draw.c](file:///c:/Users/lydan/peanuts-native-mali/dm/gfx/vk_android/vka_draw.c#L55-L62) | 55â€“62 | `draws_on()` | Äiá»ƒm quyáº¿t Ä‘á»‹nh báº­t/táº¯t toÃ n bá»™ draws vÃ  dispatches:<br>`int on = g_force_draws || (env >= 0 ? env : (V.placed || V.fd_alias));`<br>Náº¿u `!on`, ghi log `[RED]` má»™t láº§n: `"draws and dispatches are off (no placed guest memory, so the GPU would see no pool; DM_VK_DRAW=1 turns them on)"`. |
| [dm/gfx/vk_android/vka_draw.c](file:///c:/Users/lydan/peanuts-native-mali/dm/gfx/vk_android/vka_draw.c#L795) | 795 | `vka_draw_begin()` | Kiá»ƒm tra cá»•ng vÃ o cá»§a má»—i lÆ°á»£t váº½: `if (!g_cb || !has_rt || !draws_on()) return 0;` |
| [dm/gfx/vk_android/vka_draw.c](file:///c:/Users/lydan/peanuts-native-mali/dm/gfx/vk_android/vka_draw.c#L2630) | 2630 | `vka_draw_cmd()` | Bá» qua ghi command buffer náº¿u táº¯t váº½: `if (!g_cb || !draws_on() || !statics()) { g_skipped++; return; }` |
| [dm/gfx/vk_android/vka_draw.c](file:///c:/Users/lydan/peanuts-native-mali/dm/gfx/vk_android/vka_draw.c#L3540) | 3540 | `vka_dispatch_cmd()` | Bá» qua compute dispatch náº¿u táº¯t váº½: `if (!g_cb || !draws_on() || !statics()) { g_skipped++; return; }` |

---

### C. Vá»‹ trÃ­ táº¡o Memory Pool

| File | DÃ²ng | TÃªn hÃ m | Chi tiáº¿t |
|---|---|---|---|
| [dm/gfx/vk_android/vka_mem.c](file:///c:/Users/lydan/peanuts-native-mali/dm/gfx/vk_android/vka_mem.c#L401-L404) | 401â€“404 | `seg_buffer()` | Táº¡o `VkBuffer` cho segment bao trÃ¹m vá»›i Ä‘áº§y Ä‘á»§ usage (transfer, UBO, SSBO, VBO, IBO, indirect, texel buffers). |
| [dm/gfx/vk_android/vka_mem.c](file:///c:/Users/lydan/peanuts-native-mali/dm/gfx/vk_android/vka_mem.c#L508-L523) | 508â€“523 | `place()` | Cáº¥p phÃ¡t bá»™ nhá»› Vulkan `VkDeviceMemory` vá»›i `V.guest_type` vÃ  gá»i `vkBindBufferMemory`. |
| [dm/gfx/vk_android/vka_mem.c](file:///c:/Users/lydan/peanuts-native-mali/dm/gfx/vk_android/vka_mem.c#L1021) | 1021 | `can_place()` | Cá»•ng logic xÃ¡c Ä‘á»‹nh pool cÃ³ thá»ƒ táº¡o Vulkan backing hay khÃ´ng. |
| [dm/gfx/vk_android/vka_mem.c](file:///c:/Users/lydan/peanuts-native-mali/dm/gfx/vk_android/vka_mem.c#L1046-L1069) | 1046â€“1069 | `mtl_pool_add()` | Äiá»ƒm tiáº¿p nháº­n pool tá»« HLE (`nvnMemoryPoolInitialize`). Quáº£n lÃ½ danh sÃ¡ch pool trong `g_pool`. |
| [dm/gfx/vk_android/vka_mem.c](file:///c:/Users/lydan/peanuts-native-mali/dm/gfx/vk_android/vka_mem.c#L1135) | 1135 | `mtl_pool_need()` | Äiá»ƒm kÃ­ch hoáº¡t placement theo yÃªu cáº§u (lazy allocation) khi GPU cháº¡m Ä‘áº¿n Ä‘á»‹a chá»‰ cá»§a pool. |
| [dm/gfx/vk_android/vka_mem.c](file:///c:/Users/lydan/peanuts-native-mali/dm/gfx/vk_android/vka_mem.c#L1215-L1260) | 1215â€“1260 | `place_pool()` | Thá»±c hiá»‡n táº¡o cÃ¡c segment `seg_t`, gá»i `place()` vÃ  thÃªm vÃ o báº£ng `g_sg` qua `sg_insert()`. |

---

### D. Vá»‹ trÃ­ Bind Buffer vÃ  Texture

#### 1. Buffer Binding (VBO, IBO, UBO, SSBO, Indirect)
- **Ãnh xáº¡ Ä‘á»‹a chá»‰:** [dm/gfx/vk_android/vka_mem.c](file:///c:/Users/lydan/peanuts-native-mali/dm/gfx/vk_android/vka_mem.c#L909-L914) (`vka_addr`): Ãnh xáº¡ Ä‘á»‹a chá»‰ khÃ¡ch (`uint64_t addr`) thÃ nh `VkBuffer` vÃ  `VkDeviceSize offset`.
- **Duyá»‡t Descriptor:** [dm/gfx/vk_android/vka_bind.c](file:///c:/Users/lydan/peanuts-native-mali/dm/gfx/vk_android/vka_bind.c#L55-L105) (`vka_walk`): PhÃ¢n giáº£i cÃ¡c binding UBO/SSBO/CBUF thÃ nh tÃ i nguyÃªn `VKA_R_BUF` kÃ¨m Ä‘á»‹a chá»‰ vÃ  kÃ­ch thÆ°á»›c.
- **Vertex Buffers:** [dm/gfx/vk_android/vka_draw.c](file:///c:/Users/lydan/peanuts-native-mali/dm/gfx/vk_android/vka_draw.c#L2071-L2091) (`vin_bind`): Gá»i `vkCmdBindVertexBuffers2` vá»›i handle `VkBuffer` vÃ  offset láº¥y tá»« `vka_gpu_addr_run()`.
- **Index Buffers:** [dm/gfx/vk_android/vka_draw.c](file:///c:/Users/lydan/peanuts-native-mali/dm/gfx/vk_android/vka_draw.c#L2128-L2134) (`ib_bind`): Gá»i `vkCmdBindIndexBuffer` / `vkCmdBindIndexBuffer2KHR`.
- **Indirect Buffers:** [dm/gfx/vk_android/vka_draw.c](file:///c:/Users/lydan/peanuts-native-mali/dm/gfx/vk_android/vka_draw.c#L2589-L2615) (`mdi_ranges`): Láº¥y buffer tham sá»‘ cho `vkCmdDrawIndirect` / `vkCmdDrawIndexedIndirectCount` qua `vka_addr()`.
- **Storage/Uniform Descriptors:** [dm/gfx/vk_android/vka_draw.c](file:///c:/Users/lydan/peanuts-native-mali/dm/gfx/vk_android/vka_draw.c#L3477-L3500): Ghi descriptor sets cho UBO vÃ  SSBO tá»« `VKA_R_BUF`.

#### 2. Texture & Image Binding
- **Táº¡o Image:** [dm/gfx/vk_android/vka_tex.c](file:///c:/Users/lydan/peanuts-native-mali/dm/gfx/vk_android/vka_tex.c#L615-L620) (`img_create`): Gá»i `vkCreateImage` táº¡o `VkImage` tá»‘i Æ°u.
- **Bind Memory:** [dm/gfx/vk_android/vka_tex.c](file:///c:/Users/lydan/peanuts-native-mali/dm/gfx/vk_android/vka_tex.c#L640-L647): Gá»i `vka_imem_bind` (trong `vka_imgmem.c`) Ä‘á»ƒ gá»i `vkBindImageMemory`.
- **Táº¡o View:** [dm/gfx/vk_android/vka_tex.c](file:///c:/Users/lydan/peanuts-native-mali/dm/gfx/vk_android/vka_tex.c#L2235-L2245): Gá»i `vkCreateImageView`.
- **Táº£i dá»¯ liá»‡u Textures:** [dm/gfx/vk_android/vka_tex.c](file:///c:/Users/lydan/peanuts-native-mali/dm/gfx/vk_android/vka_tex.c#L2530-L2570) (`vka_tex_prepare`): Táº£i ná»™i dung tá»« bá»™ nhá»› guest CPU vÃ o `VkImage` qua scratch staging buffers (`vka_scratch`).

---

## 3. Lá»™ trÃ¬nh ká»¹ thuáº­t: ThÃªm nhÃ¡nh Shadow / Staging Buffer (`DM_VK_MALI_STAGING=1`)

ToÃ n bá»™ cÆ¡ cháº¿ sáº½ Ä‘Æ°á»£c bá»c nghiÃªm ngáº·t sau cá» mÃ´i trÆ°á»ng `DM_VK_MALI_STAGING=1` Ä‘á»ƒ Ä‘áº£m báº£o khÃ´ng áº£nh hÆ°á»Ÿng Ä‘áº¿n luá»“ng gá»‘c cá»§a cÃ¡c GPU Adreno/Turnip.

### Giai Ä‘oáº¡n 1: Khá»Ÿi táº¡o & Cá» mÃ´i trÆ°á»ng (`vka_dev.c`, `vka.h`)
1. Trong `vka.h`: ThÃªm trÆ°á»ng `int mali_staging;` vÃ o struct `vka_dev`.
2. Khá»Ÿi táº¡o trong `vka_dev.c`:
   ```c
   const char *ms = getenv("DM_VK_MALI_STAGING");
   V.mali_staging = ms && !strcmp(ms, "1");
   if (V.mali_staging) {
       VLOG("Mali Staging mode enabled (DM_VK_MALI_STAGING=1): using shadow staging buffers for guest memory");
   }
   ```
3. Táº¡i dÃ²ng 423 cá»§a `vka_dev.c`: Náº¿u `V.mali_staging` Ä‘ang báº­t, khÃ´ng in lá»—i Ä‘á» `VRED` vá» thiáº¿u placed maps/fd_alias.

### Giai Ä‘oáº¡n 2: KÃ­ch hoáº¡t Lá»‡nh váº½ (`vka_draw.c`)
1. Cáº­p nháº­t hÃ m `draws_on()` táº¡i `vka_draw.c` dÃ²ng 57â€“62:
   ```c
   static int draws_on(void) {
       int env = VKA_ENV("DM_VK_DRAW", -1); if (env > 0) env = 1;
       int on = g_force_draws || (env >= 0 ? env : (V.placed || V.fd_alias || V.mali_staging));
       if (!on) VRED_ONCE("draws and dispatches are off...");
       return on;
   }
   ```
2. Äáº£m báº£o toÃ n bá»™ luá»“ng pipeline setup, render pass vÃ  record lá»‡nh váº½ Ä‘Æ°á»£c kÃ­ch hoáº¡t bÃ¬nh thÆ°á»ng khi `V.mali_staging` báº­t.

### Giai Ä‘oáº¡n 3: PhÃ¢n bá»• Shadow Buffer cho Memory Pools (`vka_mem.c`)
1. Cáº­p nháº­t `can_place()` táº¡i `vka_mem.c` dÃ²ng 1021:
   ```c
   static int can_place(uint64_t size) {
       return size && vka_ok() && placed_on() && (V.placed || V.fd_alias || V.mali_staging);
   }
   ```
2. ThÃªm nhÃ¡nh xá»­ lÃ½ riÃªng trong `place()` (`vka_mem.c` dÃ²ng 500+):
   - Khi `V.mali_staging` báº­t:
     - Táº¡o `VkBuffer` shadow cho segment thÃ´ng qua `seg_buffer(n)`.
     - PhÃ¢n bá»• `VkDeviceMemory` kiá»ƒu `VK_MEMORY_PROPERTY_HOST_VISIBLE_BIT | VK_MEMORY_PROPERTY_HOST_COHERENT_BIT` (trÃªn kiáº¿n trÃºc UMA cá»§a Mali, loáº¡i bá»™ nhá»› nÃ y náº±m trá»±c tiáº¿p trÃªn DRAM vÃ  GPU truy cáº­p khÃ´ng máº¥t chi phÃ­ copy pháº§n cá»©ng).
     - Gá»i `vkBindBufferMemory` vÃ  `vkMapMemory` Ä‘á»ƒ lÆ°u con trá» CPU Ã¡nh xáº¡ `s.mapped`.
     - **KhÃ´ng gá»i unmap hoáº·c mmap fixed Ä‘Ã¨ lÃªn Ä‘á»‹a chá»‰ guest `lo`**, báº£o toÃ n tÃ­nh toÃ n váº¹n cá»§a bá»™ nhá»› HLE/CPU loader.
     - Thá»±c hiá»‡n `memcpy(s.mapped, (const void *)lo, n)` ban Ä‘áº§u.
     - ÄÄƒng kÃ½ `seg_t` (chá»©a `lo`, `hi`, `s.buf`, `s.mem`) vÃ o báº£ng tra cá»©u `g_sg` qua `sg_insert(&s)`.
   - Káº¿t quáº£: Khi cÃ¡c hÃ m váº½ gá»i `vka_addr(addr, ...)`, há»‡ thá»‘ng sáº½ tráº£ vá» thÃ nh cÃ´ng `s.buf` vÃ  offset chÃ­nh xÃ¡c mÃ  khÃ´ng bá»‹ bÃ¡o lá»—i `UNPLACED`.

### Giai Ä‘oáº¡n 4: Äá»“ng bá»™ dá»¯ liá»‡u CPU â†” GPU (Staging Synchronization)
1. **CPU -> GPU (Vertex, Index, Uniform, Indirect Buffers & Texture Upload):**
   - TrÆ°á»›c khi thá»±c thi má»—i batch lá»‡nh váº½ trong `vka_draw.c` / `vka_exec.c`:
   - Duyá»‡t cÃ¡c buffer range Ä‘ang hoáº¡t Ä‘á»™ng (`vbuf`, `ibuf`, `ubo`) vÃ  Ä‘á»“ng bá»™ dá»¯ liá»‡u tá»« Ä‘á»‹a chá»‰ guest RAM sang vÃ¹ng nhá»› `s.mapped` tÆ°Æ¡ng á»©ng.
   - **Texture Upload:** Äá»“ng bá»™ shadow buffer trÆ°á»›c cÃ¡c lá»‡nh upload texture (`vkCmdCopyBufferToImage`) náº¿u `vka_tex.c` Ä‘á»c tá»« nguá»“n `vka_addr`.
2. **GPU -> CPU (Compute Storage Buffers / Transform Feedback):**
   - Äá»‘i vá»›i cÃ¡c bá»™ nhá»› GPU ghi nháº­n Ä‘áº§u ra, thiáº¿t láº­p rÃ o cáº£n (`VkBufferMemoryBarrier`) vÃ  sao chÃ©p ngÆ°á»£c tá»« shadow buffer vá» guest RAM sau khi lá»‡nh hoÃ n táº¥t Ä‘á»ƒ CPU cÃ³ thá»ƒ Ä‘á»c Ä‘Æ°á»£c káº¿t quáº£ chÃ­nh xÃ¡c.

### Giai Ä‘oáº¡n 5: Xá»­ lÃ½ cÃ¡c giá»›i háº¡n khÃ¡c cá»§a Mali
1. **Texture BCn (BC1â€“BC7):**
   - ÄÃ£ kiá»ƒm tra `vka_tex.c`: Base codebase cá»§a Vulkan replay khÃ´ng thá»±c hiá»‡n CPU decoding (táº¥t cáº£ texture Ä‘Æ°á»£c GPU sample trá»±c tiáº¿p qua format nÃ©n pháº§n cá»©ng; cÃ¡c game Switch nhÆ° DKB chá»§ yáº¿u dÃ¹ng ASTC mÃ  Mali há»— trá»£ Ä‘áº§y Ä‘á»§).
   - Khi Ä‘á»‹nh dáº¡ng BCn khÃ´ng Ä‘Æ°á»£c driver há»— trá»£ vÃ  `V.mali_staging` báº­t, `vka_tex.c` ghi log thÃ´ng tin thay vÃ¬ bÃ¡o lá»—i Ä‘á» `[RED]`, vÃ  texture Ä‘Æ°á»£c bind null an toÃ n mÃ  khÃ´ng lÃ m crash hay Ä‘á»©t luá»“ng render.
2. **Sparse Binding Fallback:**
   - ÄÃ£ xÃ¡c nháº­n: Khi driver Mali khÃ´ng há»— trá»£ `sparseBinding`, `V.sparse_res = 0`, kÃ©o theo `vks_on() == 0`.
   - `res_candidate()` tá»± Ä‘á»™ng tráº£ vá» 0, toÃ n bá»™ texture sparse chuyá»ƒn sang fallback dense images qua `img_create_()` an toÃ n tuyá»‡t Ä‘á»‘i. `vks_queue_locked()` khÃ´ng phÃ¡t sinh lá»‡nh bind sparse nÃ o lÃªn queue.
3. **Subgroup Size 16:**
   - ÄÃ£ xÃ¡c nháº­n: Trong `vka_shader.c`, hÃ m `sg_plan()` kiá»ƒm tra `!SG_OK(V.subgroup_size)`. Vá»›i `V.subgroup_size == 16`, Ä‘iá»u kiá»‡n nÃ y tá»± Ä‘á»™ng kÃ­ch hoáº¡t `g_sg_one[stage] = 1`.
   - Táº¥t cáº£ cÃ¡c shader cÃ³ thao tÃ¡c subgroup tá»± Ä‘á»™ng Ä‘Æ°á»£c `single_lane()` chuyá»ƒn Ä‘á»•i (SPIR-V rewrite) thÃ nh 1-invocation subgroups, tÆ°Æ¡ng thÃ­ch hoÃ n toÃ n vá»›i kiáº¿n trÃºc 16 lanes cá»§a Mali-G925.

---

## Tá»•ng káº¿t tráº¡ng thÃ¡i hoÃ n thÃ nh (All 5 Phases Done)
- **Giai Ä‘oáº¡n 1**: ThÃªm cá» `DM_VK_MALI_STAGING=1`, `V.mali_staging`, vÃ  bypass lá»—i `no placed maps`. (Commit `dc8e26b`)
- **Giai Ä‘oáº¡n 2**: Báº­t draws/dispatches khi `V.mali_staging` kÃ­ch hoáº¡t. (Commit `8f96728`)
- **Giai Ä‘oáº¡n 3**: Cáº¥p phÃ¡t host-visible coherent shadow buffers trong `place()`. (Commit `d2c8a1a`)
- **Giai Ä‘oáº¡n 4**: Äá»“ng bá»™ hai chiá»u giá»¯a guest RAM vÃ  shadow buffer (`vka_mali_sync_to_gpu` / `vka_mali_sync_from_gpu`). (Commit `594cc95`)
- **Giai Ä‘oáº¡n 5**: XÃ¡c minh vÃ  hoÃ n thiá»‡n cÃ¡c hardware fallback cho Mali (BCn, Sparse dense fallback, Subgroup size 16 single-lane). (Commit pending)

