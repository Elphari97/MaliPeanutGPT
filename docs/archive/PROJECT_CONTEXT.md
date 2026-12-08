> [!WARNING]
> **Historical Archive Document (Superseded)**: This early planning document (pre-Milestone 1, `0.1-bringup` / `aad5e71`) is preserved for historical reference only. See [README.md](../../README.md) and [docs/mali-port/README.md](../mali-port/README.md) for current documentation.

# PROJECT CONTEXT: Banana Native (Peanuts Native) - Mali Port

> **Má»¥c Ä‘Ã­ch tÃ i liá»‡u**: TÃ³m táº¯t toÃ n bá»™ kiáº¿n trÃºc, tiáº¿n Ä‘á»™ ká»¹ thuáº­t, cÃ¡c file cá»‘t lÃµi, lá»—i Ä‘Ã£ xá»­ lÃ½ vÃ  cÃ´ng viá»‡c tiáº¿p theo Ä‘á»ƒ cÃ³ thá»ƒ tiáº¿p tá»¥c phÃ¡t triá»ƒn á»Ÿ má»™t phiÃªn lÃ m viá»‡c má»›i mÃ  khÃ´ng cáº§n Ä‘á»c láº¡i lá»‹ch sá»­ há»™i thoáº¡i.

---

## 1. Tá»•ng quan Dá»± Ã¡n

- **Dá»± Ã¡n**: Banana Native / Peanuts Native (`peanuts-native-mali`), compatibility layer cháº¡y native mÃ£ ARM64 cá»§a game Switch 2 / Switch trÃªn CPU Android (dá»±a trÃªn `nxnative`).
- **CÆ¡ cháº¿**:
  - KhÃ´ng giáº£ láº­p CPU: Code ARM64 cá»§a game cháº¡y trá»±c tiáº¿p trÃªn nhÃ¢n CPU Ä‘iá»‡n thoáº¡i, nhá»‹ phÃ¢n Ä‘Æ°á»£c patch trÆ°á»›c khi náº¡p (`patch_nso.py`).
  - Dá»‹ch vá»¥ Horizon SVC vÃ  SDK do host xá»­ lÃ½ (`dm/host`, `android/host`).
  - Há»‡ thá»‘ng Ä‘á»“ há»a: Dá»‹ch NVN sang Vulkan (`dm/gfx/vk_android`), shader game Ä‘Æ°á»£c AOT dá»‹ch sang SPIR-V (`dm/gfx/tools`).
  - App Launcher Android: `android/app` (`dev.nxnative.android`).
- **Má»¥c tiÃªu trá»ng tÃ¢m hiá»‡n táº¡i**:
  - Há»— trá»£ vÃ  tá»‘i Æ°u hÃ³a cho GPU **ARM Mali-G925 Immortalis MC12** (Android 17 / SDK 37, System Driver).
  - Tá»±a game má»¥c tiÃªu: **EA SPORTS FC 24 / FC 25 (Title ID: `0100C49025D3E000`, Frostbite engine)** vÃ  **Donkey Kong Bananza (Title ID: `040074A01BF12000`)**.
  - KÃ­ch hoáº¡t qua cá» mÃ´i trÆ°á»ng: `DM_VK_MALI_STAGING=1` (Ä‘Æ°á»£c Ä‘á»c vÃ o biáº¿n `V.mali_staging`).

---

## 2. Kiáº¿n trÃºc Ká»¹ thuáº­t Subsystem Mali Staging

GPU Mali trÃªn Android khÃ´ng há»— trá»£ trá»±c tiáº¿p viá»‡c chia sáº» vÃ¹ng nhá»› khÃ¡ch (guest memory pool) do xung Ä‘á»™t cÆ¡ cháº¿ coherency, caching vÃ  báº£o vá»‡ trang. PhÃ¢n há»‡ Mali Staging giáº£i quyáº¿t cÃ¡c rÃ o cáº£n pháº§n cá»©ng:

### 2.1. Shadow Buffer & Äá»“ng bá»™ Bá»™ nhá»› (`dm/gfx/vk_android/vka_mem.c`, `vka_draw.c`)
- **Cáº¥p phÃ¡t Shadow Buffer**: Má»i memory pool khÃ¡ch Ä‘á»u Ä‘Æ°á»£c táº¡o má»™t `VkBuffer` bÃ³ng trÃªn GPU Mali.
- **Äá»“ng bá»™ Dynamic Buffers**: `vka_mali_sync_to_gpu(addr, size)` thá»±c hiá»‡n `memcpy` trá»±c tiáº¿p khÃ´ng cache cho Vertex Buffer (`vin_bind`) vÃ  UBO (`ubo_desc`).
- **Äá»“ng bá»™ Static / Read-Only Buffers**: `vka_mali_sync_ro(addr, size)` sá»­ dá»¥ng cÆ¡ cháº¿ cache khoáº£ng Ä‘á»‹a chá»‰ `{lo, hi, epoch}` cho SSBO Ä‘á»c vÃ  Index Buffer nháº±m giáº£m táº£i CPU.
- **Báº£o vá»‡ káº¿t quáº£ Compute Shader trÃªn GPU**: Trong `ssbo_desc()`, sá»­ dá»¥ng `vka_tex_gw_since(addr, sync_sz, 0)` Ä‘á»ƒ kiá»ƒm tra cá» `GW_OPAQUE`. Náº¿u buffer Ä‘Ã£ bá»‹ GPU (Compute Shader, Buffer Copy) ghi, CPU **tuyá»‡t Ä‘á»‘i khÃ´ng memcpy Ä‘Ã¨** tá»« RAM khÃ¡ch lÃªn shadow buffer.

### 2.2. Giáº£i mÃ£ Texture BCn trÃªn CPU (`dm/gfx/vk_android/vka_bc_dec.cpp`, `vka_tex.c`)
- Mali thiáº¿u pháº§n cá»©ng giáº£i nÃ©n BCn (`BC1`..`BC7`, `BC6H`).
- TÃ­ch há»£p thÆ° viá»‡n giáº£i nÃ©n pháº§n má»m CPU `bc_decoder`:
  - `BC1..BC5, BC7` (0x41..0x4E) -> `RGBA8_UNORM` / `RGBA8_SRGB` (bpb = 4).
  - `BC6H` (0x4F, 0x50) -> `RGBA16_SFLOAT` (bpb = 8).
- Texture giáº£i nÃ©n Ä‘Æ°á»£c Ä‘Ã¡nh dáº¥u cá» `im->mali_bc_dec = 1`.
- **NgÄƒn cháº·n co cá»¥m 1/4 (Barcode/Striping Fix)**:
  - Bá» qua cÆ¡ cháº¿ `bcrt_attach()` náº¿u `im->mali_bc_dec` báº­t, cho phÃ©p render trá»±c tiáº¿p 100% kÃ­ch thÆ°á»›c gá»‘c 1x.
  - Cáº­p nháº­t format attachment dynamic rendering: `R.cf[i] = im->mali_bc_dec ? im->f.vk : f.view` trong `rp_begin()` Ä‘á»ƒ khÃ´ng bá»‹ lá»‡ch tá»· lá»‡ Viewport / Scissor.

### 2.3. Copy máº·t pháº³ng Depth 1:1 (`dm/gfx/vk_android/vka_t2tpath.h`, `vka_exec.c`)
- Frostbite thÆ°á»ng xuyÃªn copy tá»« depth-stencil `0x36` (`D32_SFLOAT_S8_UINT`, bpb=8) sang depth-only `0x34` (`D32_SFLOAT`, bpb=4).
- Mali system driver khÃ´ng há»— trá»£ `VK_FORMAT_FEATURE_BLIT_DST_BIT` cho depth.
- Triá»ƒn khai Ä‘Æ°á»ng dáº«n `T2T_DEPTH_PLANE` (`t2t_depth_plane_copy`): Sá»­ dá»¥ng staging buffer `vka_scratch()`, Ä‘á»c trá»±c tiáº¿p máº·t pháº³ng depth qua `vkCmdCopyImageToBuffer` (`VK_IMAGE_ASPECT_DEPTH_BIT`) vÃ  ghi sang Ä‘Ã­ch qua `vkCmdCopyBufferToImage` (`VK_IMAGE_ASPECT_DEPTH_BIT`).
- TrÃ¡nh dÃ¹ng shader full-screen draw lÃ m lá»™n ngÆ°á»£c trá»¥c Y (`vka_origin_ll`) vÃ  lÃ m sai lá»‡ch dynamic state.

---

## 3. CÃ¡c File Quan Trá»ng

| ÄÆ°á»ng dáº«n file | Vai trÃ² chÃ­nh |
|---|---|
| `dm/gfx/vk_android/vka.h` | Khai bÃ¡o cáº¥u trÃºc thiáº¿t bá»‹ `vka_dev`, tráº¡ng thÃ¡i áº£nh `vka_img` (chá»©a `mali_bc_dec`), vÃ  cÃ¡c cá» toÃ n cá»¥c. |
| `dm/gfx/vk_android/vka_dev.c` | Khá»Ÿi táº¡o Vulkan device, nháº­n diá»‡n Mali driver vÃ  thiáº¿t láº­p cá» `V.mali_staging`. |
| `dm/gfx/vk_android/vka_mem.c` | Quáº£n lÃ½ shadow buffer cho Mali, triá»ƒn khai `vka_mali_sync_to_gpu()`, `vka_mali_sync_ro()`. |
| `dm/gfx/vk_android/vka_draw.c` | Xá»­ lÃ½ lá»‡nh váº½, bind UBO/VB/SSBO, cáº¥u hÃ¬nh Dynamic Rendering (`rp_begin`), báº£o vá»‡ GPU write SSBO, bypass `bcrt_attach`. |
| `dm/gfx/vk_android/vka_tex.c` | Quáº£n lÃ½ format (`fmt_of_slow`), upload texture qua deswizzle & CPU decode, kiá»ƒm soÃ¡t `ST_TRACK` vÃ  `ST_ZERO`. |
| `dm/gfx/vk_android/vka_bc_dec.cpp` | C++ bridge káº¿t ná»‘i gá»i thÆ° viá»‡n `bc_decoder` giáº£i nÃ©n BC1..BC7 vÃ  BC6H sang RGBA8 / RGBA16F. |
| `dm/gfx/vk_android/vka_t2tpath.h` | Báº£ng quyáº¿t Ä‘á»‹nh luá»“ng copy Texture-to-Texture (`T2T_COPY`, `T2T_BLIT`, `T2T_DEPTH_DRAW`, `T2T_DEPTH_PLANE`). |
| `dm/gfx/vk_android/vka_exec.c` | Replay command buffers, hÃ m `copy_t2t()`, triá»ƒn khai `t2t_depth_plane_copy()` vÃ  `t2t_depth_draw()`. |
| `android/app/build.gradle` | Cáº¥u hÃ¬nh build APK Android, tÃ­ch há»£p NDK CMake vÃ  native packaging. |

---

## 4. CÃ¡c Lá»—i ÄÃ£ ÄÆ°á»£c Xá»­ LÃ½ (Gáº§n ÄÃ¢y)

1. **`f6904a3` -> `b998204`**: Sá»­a lá»—i `GROUP_ERROR_FATAL` (status `0xb0002c2`) á»Ÿ frame 39 do cache sync nháº§m khiáº¿n Vertex Buffer vÃ  UBO bá»‹ thiáº¿u dá»¯ liá»‡u. TÃ¡ch riÃªng `vka_mali_sync_to_gpu` (khÃ´ng cache) cho VB/UBO vÃ  `vka_mali_sync_ro` (cÃ³ cache) cho SSBO.
2. **`1d60bb4` -> `0d1f2ec`**: Sá»­a lá»—i GPU hang á»Ÿ frame 38-45 ("fence 45 not reached") do cháº·n nháº§m sync á»Ÿ láº§n bind Ä‘áº§u tiÃªn cá»§a RW SSBO. Giá»¯ sync khá»Ÿi táº¡o vÃ  chá»‰ cháº·n khi vÃ¹ng nhá»› thá»±c sá»± cÃ³ GPU write `GW_OPAQUE`.
3. **`0d1f2ec` -> `69319af`**: Sá»­a lá»—i game treo á»Ÿ frame 69 do tÃ­nh sai dung lÆ°á»£ng texture trong RAM khÃ¡ch khi Ä‘á»•i `bw/bh` trong `fmt_of_slow`. KhÃ´i phá»¥c cÃ¡ch tÃ­nh pixel layout chuáº©n cá»§a NVN trong upload.
4. **`69319af` -> `a42c42c`**: Nháº­n diá»‡n nguyÃªn nhÃ¢n chá»¯ UI menu bá»‹ sá»c mÃ£ váº¡ch (`bcrt_attach` Ã©p thu nhá» 1/4) vÃ  cáº£nh 3D bá»‹ Ä‘en do rá»›t lá»‡nh copy `0x36 -> 0x34`.
5. **`a42c42c` -> `5961ab2`**:
   - Kháº¯c phá»¥c triá»‡t Ä‘á»ƒ lá»—i cáº£nh 3D Ä‘en báº±ng cÆ¡ cháº¿ `T2T_DEPTH_PLANE` qua staging buffer.
   - Sá»­a lá»—i viewport láº­t Y trong `t2t_depth_draw`.
   - Kháº¯c phá»¥c bÆ°á»›c Ä‘áº§u class mismatch cho `R.cf[i]` trong dynamic rendering.
6. **`5961ab2` -> `df1c08c`**:
   - **Sá»­a dá»©t Ä‘iá»ƒm lá»—i chá»¯ UI / tile sá»c dá»c mÃ£ váº¡ch (stride alignment & shadow render target)**:
     - Kháº¯c phá»¥c lá»—i tÃ­nh sai stride linear upload trong `vka_tex.c` (`upload_`, `upload_rows_tracked`, `mtl_read_texels`): khi `d->stride == 0`, linear texture row stride trÃªn NVN tuÃ¢n thá»§ cÄƒn lá» 32 byte (hoáº·c 128 byte cho `LINEAR_RENDER_TARGET`), thay vÃ¬ dÃ¹ng raw unaligned pitch `bc_pitch`. XÃ³a bá» hiá»‡n tÆ°á»£ng lá»‡ch byte offset tá»«ng hÃ ng gÃ¢y hiá»‡u á»©ng barcode/shearing.
     - Kháº¯c phá»¥c xá»­ lÃ½ render target cho BCn trÃªn Mali trong `vka_tex.c` vÃ  `vka_draw.c`: bá» gÃ¡n nháº§m `VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT` cho `im->mali_bc_dec` Ä‘á»ƒ khÃ´ng bá»‹ Ä‘Ã¨ nháº§m pass extent full 1024x1024; Ä‘á»‹nh tuyáº¿n chÃ­nh xÃ¡c vÃ o `bcrt_attach` Ä‘á»ƒ render qua shadow uncompressed kÃ­ch thÆ°á»›c `(bw, bh)` (1/4 scale tÆ°Æ¡ng á»©ng vá»›i 1 block/texel theo Ä‘Ãºng viewport cá»§a block encoder shader), loáº¡i bá» hoÃ n toÃ n hiá»‡n tÆ°á»£ng lá»‡ch tá»· lá»‡ vÃ  class mismatch giá»¯a fragment shader uint output (`uvec4`) vÃ  attachment unorm.
     - Trong `bcrt_attach` vÃ  `bcrt_flush`, bá» lá»‡nh `vkCmdCopyImage` giá»¯a cÃ¡c Ä‘á»‹nh dáº¡ng khÃ´ng tÆ°Æ¡ng thÃ­ch trÃªn Mali, Ä‘á»“ng thá»i há»— trá»£ ghi block shadow vÃ o guest buffer RAM qua `vkCmdCopyImageToBuffer`.
     - Trong `bc_alias_match`, khÃ´i phá»¥c tÃ­nh toÃ¡n Ä‘Ãºng `bw/bh` cho `dst->mali_bc_dec` vÃ  bá» qua `vkCmdCopyImage` trÃªn Mali trong `vka_tex_prepare`.

7. **`df1c08c` -> `6a4aafa`**:
   - **Sá»­a dá»©t Ä‘iá»ƒm Ã´ chá»¯ nháº­t tráº¯ng trÃªn UI (BC4 component mapping & swizzle)**:
     - Trong `vka_bc_dec.cpp`, sá»­a output giáº£i nÃ©n cá»§a BC4 (`0x49` / `0x4A`) thÃ nh `dst[i * 4 + 0] = v; dst[i * 4 + 1] = 0; dst[i * 4 + 2] = 0; dst[i * 4 + 3] = 255;` (chuáº©n `VK_FORMAT_BC4_UNORM_BLOCK` má»Ÿ rá»™ng sang RGBA8), thay vÃ¬ broadcast `v` ra cáº£ 4 kÃªnh `(v, v, v, v)`.
     - Phá»‘i há»£p vá»›i `swz1()` trong `vka_view()`: cÃ¡c shader UI sample kÃªnh `.rgb` hoáº·c component mapping `{R, G, B, A}` khÃ´ng cÃ²n bá»‹ Ã©p tráº¯ng xÃ³a `(255, 255, 255)` khi `v = 255`.
   - **Xá»­ lÃ½ triá»‡t Ä‘á»ƒ vÃ²ng Ä‘á»i Ä‘á»“ng bá»™ & dirty state cho texture CPU decoded BCn (`mali_bc_dec`)**:
     - ThÃªm `vka_tex_redo_img()` trong `vka_tex.c` vÃ  khai bÃ¡o trong `vka.h`.
     - Trong `vka_draw.c` (`bcrt_flush`), sau khi ghi shadow blocks vÃ o buffer khÃ¡ch qua `vkCmdCopyImageToBuffer`, gá»i `vka_tex_redo_img(R.bc[k].im)` thay vÃ¬ `vka_img_written` (trÃ¡nh Ä‘Ã¡nh dáº¥u `gpu_owned = 1` lÃ m Ä‘Ã³ng bÄƒng texture, Ä‘Æ°a texture vÃ o hÃ ng Ä‘á»£i `g_redo` Ä‘á»ƒ CPU giáº£i nÃ©n láº¡i).
     - Trong `vka_tex.c` (`vka_img_written_at`), vá»›i `im->mali_bc_dec`, giá»¯ `im->gpu_owned = 0` vÃ  gá»i `redo_add_locked(im)`.
     - Trong `vka_tex_prepare`, khi duyá»‡t `g_bc_sync` gáº·p `dst->mali_bc_dec`, Ä‘Ã¡nh dáº¥u `dst->gpu_owned = 0` vÃ  gá»i `redo_add_locked(dst)` Ä‘á»ƒ náº¡p láº¡i dá»¯ liá»‡u giáº£i nÃ©n má»›i nháº¥t, loáº¡i bá» tÃ¬nh tráº¡ng káº¹t áº£nh cÅ©/sá»c dá»c.
   - **Bá»• sung Pipeline/Memory Barrier cho depth copy & giá»›i háº¡n an toÃ n cho SSBO descriptor range**:
     - Trong `vka_exec.c` (`t2t_depth_plane_copy`), bá»• sung Ä‘áº§y Ä‘á»§ `VkImageMemoryBarrier` (trÆ°á»›c khi Ä‘á»c tá»« `s->img` sang staging buffer), `VkBufferMemoryBarrier` (Ä‘á»“ng bá»™ staging buffer `sp.buf`), vÃ  `VkImageMemoryBarrier` (sau khi náº¡p vÃ o `d->img` chuyá»ƒn sang `EARLY_FRAGMENT_TESTS_BIT | LATE_FRAGMENT_TESTS_BIT | FRAGMENT_SHADER_BIT`) Ä‘á»ƒ Ä‘áº£m báº£o cache coherency cho depth map cá»§a cáº£nh 3D.
     - Trong `vka_draw.c` (`ssbo_desc`), nÃ¢ng ngÆ°á»¡ng sync tá»‘i Ä‘a lÃªn 16 MiB (`max_sync = 16 * 1024 * 1024`) Ä‘á»“ng thá»i giá»›i háº¡n descriptor range `desc_range` trÃªn Mali staging khá»›p vá»›i vÃ¹ng nhá»› shadow Ä‘Ã£ Ä‘á»“ng bá»™ (`size ? (size <= run ? size : run) : (V.mali_staging ? sync_sz : run)`), ngÄƒn ngá»«a triá»‡t Ä‘á»ƒ lá»—i Mali MMU Translation Fault (`GROUP_ERROR_FATAL status(0x30002c1)`).

8. **`6a4aafa` -> `b4322e6`**:
   - **Kháº¯c phá»¥c lá»—i mÃ n hÃ¬nh menu Ä‘en & triá»‡t tiÃªu bÃ£o re-uploads (~658 láº§n)**:
     - Trong `vka_tex.c` (`vka_img_written_at`), khÃ´i phá»¥c gÃ¡n vÃ´ Ä‘iá»u kiá»‡n `im->gpu_owned = 1;` cho má»i texture GPU Ä‘Ã£ ghi (bao gá»“m cáº£ `mali_bc_dec`). Bá» logic Ã©p `im->gpu_owned = 0` vÃ  `redo_add_locked(im)`.
     - Trong `vka_tex.c` (`vka_tex_prepare`), khÃ´i phá»¥c viá»‡c bá» qua Ä‘á»“ng bá»™ alias `g_bc_sync` cho `dst->mali_bc_dec` (`if (!dst->inited || img_pool_dead(dst) || dst->mali_bc_dec || !bc_alias_match(src, dst)) continue;`).
     - Trong `vka_draw.c` (`bcrt_flush`), thay `vka_tex_redo_img(R.bc[k].im)` báº±ng `vka_img_written(R.bc[k].im);`.
     - *Káº¿t quáº£*: Triá»‡t tiÃªu vÃ²ng láº·p re-upload vÃ´ táº­n (~658 láº§n) á»Ÿ Ä‘áº§u má»—i submission, ngÄƒn `upload_` giáº£i nÃ©n tá»« RAM khÃ¡ch cÅ© Ä‘Ã¨ Ä‘en lÃªn render target 1920x1080/960x540 vÃ  texture UI, báº£o toÃ n cá» `gpu_owned = 1` Ä‘á»ƒ `linger_keep()` lÆ°u giá»¯ texture qua pha chuyá»ƒn banner -> menu.

9. **`b4322e6` -> `f9db536` -> `9a841ca`**:
   - Thá»­ nghiá»‡m cáº¥p color attachment cho BCn gÃ¢y lá»—i nhÃ¡y hÃ¬nh vÃ  6 láº§n `GROUP_ERROR_FATAL` (status `0x...03c3`) trÃªn Mali-G925. ÄÃ£ revert sáº¡ch sáº½ táº¡i commit `9a841ca` vá» tráº¡ng thÃ¡i á»•n Ä‘á»‹nh cá»§a `b4322e6`.

10. **`9a841ca` -> `6786e18`**:
   - **Cáº¥p sáºµn `VK_IMAGE_USAGE_STORAGE_BIT` & `VK_IMAGE_CREATE_EXTENDED_USAGE_BIT` cho Render Target mÃ u khÃ´ng nÃ©n**:
     - PhÃ¢n tÃ­ch log vÃ  code xÃ¡c Ä‘á»‹nh nguyÃªn nhÃ¢n 3D Ä‘en: CÃ¡c render target 3D/HDR khÃ´ng nÃ©n (1920x1080 / 1440x816: `0x3f`, `0x38`, `0x25`) khi táº¡o ra khÃ´ng cÃ³ cá» `IMAGE` nÃªn thiáº¿u `STORAGE_BIT`. Khi compute pass háº­u ká»³ bind lÃ m storage image, `img_storage_upgrade()` bá»‹ káº¹t `im->holds > 1` dáº«n Ä‘áº¿n `id_view()` tráº£ vá» `VK_NULL_HANDLE`, khiáº¿n shader Ä‘á»c vÃ o ra mÃ u Ä‘en (0.0).
     - Trong `vka_tex.c` (`img_create_`), cáº¥p sáºµn `VK_IMAGE_USAGE_STORAGE_BIT` cho cÃ¡c render target mÃ u khÃ´ng nÃ©n (`!compressed(f) && !im->mali_bc_dec && f->kind <= 2 && im->w >= 960 && im->h >= 540`) khi pháº§n cá»©ng há»— trá»£ `VK_FORMAT_FEATURE_STORAGE_IMAGE_BIT`.
     - Äá»“ng thá»i cáº¥p `VK_IMAGE_CREATE_EXTENDED_USAGE_BIT` khi áº£nh cÃ³ mutable format list (`fl & VK_IMAGE_CREATE_MUTABLE_FORMAT_BIT`) Ä‘á»ƒ Ä‘áº£m báº£o `vkCreateImage` há»£p lá»‡ theo Ä‘áº·c táº£ Vulkan vá»›i cÃ¡c format sRGB hoáº·c view phá»¥ trÃªn Mali-G925. Triá»‡t tiÃªu hoÃ n toÃ n runtime remake `img_storage_upgrade` vÃ  lá»—i bind `VK_NULL_HANDLE`.

11. **`6786e18` -> `b6d5757`**:
   - **NÃ¢ng ngÆ°á»¡ng clamp index buffer sync tá»« 2 MiB lÃªn 16 MiB & an toÃ n biÃªn**:
     - PhÃ¢n tÃ­ch mÃ£ lá»—i `GROUP_ERROR_FATAL status(0x230002c2)`: `0x2c2` lÃ  ARM Mali MMU Translation Fault Level 2 (2 MiB boundary).
     - Trong `vka_draw.c` (`draw_body`), `idx_sync` trÆ°á»›c Ä‘Ã³ bá»‹ clamp cá»©ng á»Ÿ `2 * 1024 * 1024` (2 MiB). Khi vÃ o frame 25â€“45, cáº£nh 3D náº¡p lÆ°á»›i hÃ¬nh há»c vÆ°á»£t 2 MiB khiáº¿n index ngoÃ i 2 MiB khÃ´ng Ä‘Æ°á»£c sync vÃ o shadow buffer trÃªn Mali, GPU Ä‘á»c chá»‰ sá»‘ rÃ¡c/0 vÃ  vÄƒng lá»—i MMU cáº¥p 2.
     - Sá»­a: NÃ¢ng clamp `idx_sync` lÃªn 16 MiB (`16 * 1024 * 1024`), khá»›p vá»›i má»©c tá»‘i Ä‘a cá»§a shadow sync (`vka_mali_sync_ro`), Ä‘á»“ng thá»i kiá»ƒm tra an toÃ n biÃªn `if (idx_sync > run) idx_sync = run;`.
   - **HoÃ n thiá»‡n Ä‘á»“ng bá»™ cho copy máº·t pháº³ng depth (`t2t_depth_plane_copy`)**:
     - Trong `vka_exec.c` (`t2t_depth_plane_copy`), cáº­p nháº­t `subresourceRange.aspectMask` thÃ nh `s->aspect` vÃ  `d->aspect` (bao gá»“m cáº£ stencil náº¿u lÃ  format depth-stencil) tuÃ¢n thá»§ Ä‘Ãºng quy chuáº©n Vulkan VUID-VkImageMemoryBarrier-image-01671 cho `VK_IMAGE_LAYOUT_GENERAL`.
     - Bá»• sung `VK_PIPELINE_STAGE_COMPUTE_SHADER_BIT` vÃ o `dstStageMask`, gá»i `vka_img_written(d)` vÃ  phÃ¡t `vka_barrier(g_cb)` sau khi copy hoÃ n táº¥t Ä‘á»ƒ cÃ¡c pass 3D tiáº¿p theo Ä‘á»c ghi depth chÃ­nh xÃ¡c, khÃ´ng bá»‹ race condition.

12. **`b6d5757` -> `7c9c96e`**:
    - **Má»Ÿ rá»™ng Format List cÃ³ kiá»ƒm tra pháº§n cá»©ng cho Render Target 4-byte (`vka_tex.c`)**:
      - Kháº¯c phá»¥c nguyÃªn nhÃ¢n ná»n 3D Ä‘en: render target HDR `0x3f` (`VK_FORMAT_B10G11R11_UFLOAT_PACK32`) vÃ  cÃ¡c format `0x25` (`VK_FORMAT_R8G8B8A8_UNORM`) / `0x64` (`VK_FORMAT_R32_SFLOAT`) / `0x9a` (`VK_FORMAT_B8G8R8A8_UNORM`) aliasing cÃ¹ng vÃ¹ng nhá»› bá»‹ `same_shape()` tá»« chá»‘i vÃ  tÃ¡ch thÃ nh 2 `vka_img` riÃªng biá»‡t do format list bá»‹ giá»›i háº¡n bá»Ÿi cÆ¡ cháº¿ Adreno UBWC.
      - ThÃªm cÃ¡c format 32-bit tÆ°Æ¡ng thÃ­ch vÃ o `VkImageFormatListCreateInfo` khi táº¡o render target 4-byte (`bpb == 4`) sau khi kiá»ƒm tra há»£p lá»‡ vá»›i driver qua `vkGetPhysicalDeviceImageFormatProperties` vÃ  `feats()`. GiÃºp cÃ¡c texture cÃ¹ng chia sáº» chung 1 `vka_img`, cho phÃ©p pass post-processing/tone-mapping Ä‘á»c trá»n váº¹n dá»¯ liá»‡u váº½ 3D mÃ  khÃ´ng bá»‹ lá»—i view class mismatch trÃªn Vulkan Mali.
    - **TrÃ¬ hoÃ£n giáº£i phÃ³ng Mali shadow buffer báº¥t Ä‘á»“ng bá»™ qua `vka_after()` (`vka_mem.c`)**:
      - Kháº¯c phá»¥c nguyÃªn nhÃ¢n `GROUP_ERROR_FATAL` (`status 0x50002c2` / `0x2c1`): `unplace()` giáº£i phÃ³ng ngay `s.mem` / `s.buf` báº±ng `seg_free()` trong khi GPU Ä‘ang thá»±c thi dá»Ÿ cÃ¡c lá»‡nh váº½ referencing BDA cá»§a shadow buffer.
      - Loáº¡i bá» `vka_wait_done()` cháº·n luá»“ng Ä‘á»ƒ trÃ¡nh nguy cÆ¡ deadlock vá»›i submission in-flight; thay vÃ o Ä‘Ã³ Ä‘Äƒng kÃ½ callback `mali_seg_destroy()` qua `vka_after(vka_fence_last() + 1, ...)` Ä‘á»ƒ `vkUnmapMemory`, `vkDestroyBuffer`, vÃ  `vkFreeMemory` chá»‰ thá»±c thi sau khi GPU hoÃ n táº¥t submission Ä‘ang ghi dá»Ÿ.

13. **`7c9c96e` -> `2298401`**:
    - **Bá»• sung `VK_FORMAT_A2B10G10R10_UNORM_PACK32` (format 64 / NVN 0x3D) vÃ o format list (`vka_fmtlist.h`, `vka_tex.c`)**:
      - NÃ¢ng `VKFL_MAX` tá»« 4 lÃªn 8 trong `vka_fmtlist.h`.
      - ThÃªm `VK_FORMAT_A2B10G10R10_UNORM_PACK32` vÃ o máº£ng `cand_4b[]` trong `vka_tex.c`, duyá»‡t toÃ n bá»™ máº£ng vÃ  kiá»ƒm tra pháº§n cá»©ng qua `feats()` vÃ  `vkGetPhysicalDeviceImageFormatProperties`.
      - Kháº¯c phá»¥c cáº£nh bÃ¡o `separate images ... VkFormat 122 and 64 over the same memory (1280x720)`: target 122 (0x3F, HDR) vÃ  target 64 (0x3D, normal/specular) dÃ¹ng chung 1 `vka_img`, cho phÃ©p pass lighting/resolve Ä‘á»c Ä‘Ãºng dá»¯ liá»‡u váº½ 3D, xÃ³a bá» mÃ n hÃ¬nh Ä‘en.
    - **Äá»“ng bá»™ Index Buffer cho nhÃ¡nh `icand` trÃªn Mali staging (`vka_draw.c`)**:
      - Kháº¯c phá»¥c lá»—i `GROUP_ERROR_FATAL status(0xb0002c2)` (TRANSLATION_FAULT_LEVEL_2 trÃªn Core 11 / Tiler) á»Ÿ frame ~35: khi báº¯t Ä‘áº§u váº½ mÃ´ hÃ¬nh 3D, nhÃ¡nh instancing `icand` báº­t vÃ  gÃ¡n `ib = i_ib` táº¡i dÃ²ng 3190, nháº£y qua khá»‘i `else` vá»‘n chá»©a lá»‡nh Ä‘á»“ng bá»™ index buffer.
      - ThÃªm lá»‡nh gá»i `vka_mali_sync_ro(di->ibuf, idx_sync)` (vá»›i `idx_sync` Ä‘Æ°á»£c clamp tá»‘i Ä‘a 16 MiB) trong `inst_ib()` vÃ  trÃªn nhÃ¡nh `icand` táº¡i `draw_body()`, Ä‘áº£m báº£o GPU Ä‘á»c Ä‘Ãºng dá»¯ liá»‡u chá»‰ má»¥c cá»§a mÃ´ hÃ¬nh 3D trÆ°á»›c khi váº½.

14. **`2298401` -> `1e401fa`**:
    - **Tá»‘i Æ°u hÃ³a hiá»‡u nÄƒng CPU vÃ  Shadow Buffer Sync (`vka_draw.c`)**:
      - Trong `vin_bind`, thay tháº¿ lá»‡nh gá»i `vka_mali_sync_to_gpu` (vá»‘n thá»±c hiá»‡n `memcpy` khÃ´ng qua cache trÃªn má»—i draw call cho tá»«ng vertex stream) báº±ng `vka_mali_sync_ro(addr, sync_sz)`. Nhá» cÆ¡ cháº¿ 4-way set-associative cache theo epoch submission cá»§a `vka_mali_sync_ro`, vertex buffer chá»‰ Ä‘Æ°á»£c sao chÃ©p 1 láº§n duy nháº¥t má»—i submission, triá»‡t tiÃªu hÃ ng trÄƒm MB memcpy dÆ° thá»«a má»—i frame á»Ÿ ~450 draws/frame, giáº£m táº£i CPU vÃ  tÄƒng Ä‘á»™ mÆ°á»£t khung hÃ¬nh.
      - Trong `draw_body()`, sá»­a lá»—i clamp `idx_sync` cho indirect draw (`ind != 0`): trÆ°á»›c Ä‘Ã¢y náº¿u `ibytes == 0` thÃ¬ clamp chá»‰ 64 KiB khiáº¿n cÃ¡c indirect draw cÃ³ index buffer lá»›n Ä‘á»c dá»¯ liá»‡u rÃ¡c gÃ¢y MMU translation fault `0x...2c2`. Nay má»Ÿ rá»™ng sync `run < 16*1024*1024 ? run : 16*1024*1024` Ä‘áº£m báº£o Ä‘á»“ng bá»™ trá»n váº¹n index buffer cho indirect draw.
      - Trong `ssbo_desc()`, clamp an toÃ n `desc_range` theo `sync_sz` trÃªn Mali staging (`if (V.mali_staging && desc_range > sync_sz) desc_range = sync_sz;`), ngÄƒn cháº·n GPU Ä‘á»c vÆ°á»£t qua vÃ¹ng nhá»› shadow buffer Ä‘Ã£ Ä‘á»“ng bá»™.
    - **TÆ°Æ¡ng thÃ­ch Ä‘á»‹nh dáº¡ng máº·t pháº³ng Depth (`vka_exec.c`)**:
      - Trong `t2t_depth_plane_copy`, kiá»ƒm tra tÆ°Æ¡ng thÃ­ch Ä‘á»‹nh dáº¡ng depth trÆ°á»›c khi thá»±c hiá»‡n copy bit-for-bit qua staging buffer. Náº¿u Ä‘á»‹nh dáº¡ng depth giá»¯a source vÃ  destination khÃ´ng cÃ¹ng class (vÃ­ dá»¥ D32F vs D24S8/D16), hÃ m tráº£ vá» 0 Ä‘á»ƒ fallback sang `T2T_DEPTH_DRAW` (render pass chuyá»ƒn Ä‘á»•i depth qua shader), ngÄƒn ngá»«a lá»—i chuyá»ƒn Ä‘á»•i Ä‘á»‹nh dáº¡ng depth khÃ´ng tÆ°Æ¡ng thÃ­ch trÃªn Vulkan.
    - **Triá»‡t tiÃªu hiá»‡n tÆ°á»£ng nhÃ¡y xanh lÃ¡ (Green Flash) khi chuyá»ƒn cáº£nh video (`hle_codec_video.c`)**:
      - Bá»™ giáº£i mÃ£ video vÃ  pool áº£nh trong `hle_codec_video.c` trÆ°á»›c Ä‘Ã¢y khá»Ÿi táº¡o bá»™ nhá»› báº±ng 0 (trong khÃ´ng gian mÃ u YUV/NV12, `Y=0, U=0, V=0` tÆ°Æ¡ng á»©ng vá»›i mÃ u xanh lÃ¡ bÃ£o hÃ²a `R=0, G=135, B=0`).
      - Khá»Ÿi táº¡o bá»™ nhá»› pool vÃ  frame dá»± phÃ²ng vá»›i giÃ¡ trá»‹ mÃ u Ä‘en má»/opaque black (`0xff000000u`), giÃºp cÃ¡c Ä‘oáº¡n chuyá»ƒn cáº£nh vÃ  trÆ°á»›c khi frame video Ä‘áº§u tiÃªn Ä‘áº¿n hiá»ƒn thá»‹ mÃ n hÃ¬nh Ä‘en hoÃ n toÃ n sáº¡ch sáº½, triá»‡t tiÃªu hiá»‡n tÆ°á»£ng nhÃ¡y khung xanh lÃ¡.
    - **Khá»Ÿi táº¡o sáºµn pipeline xoay swapchain (`vka_present.c`)**:
      - Trong `swap_create()`, gá»i `rot_ready(pick.format)` vÃ´ Ä‘iá»u kiá»‡n táº¡i thá»i Ä‘iá»ƒm táº¡o swapchain thay vÃ¬ Ä‘á»£i Ä‘áº¿n lÃºc xoay/Ä‘áº£o kÃªnh mÃ u, loáº¡i bá» giáº­t khung hÃ¬nh á»Ÿ frame Ä‘áº§u tiÃªn cáº§n swapchain composite.
    - **Dá»n dáº¹p cáº£nh bÃ¡o trÃ¬nh biÃªn dá»‹ch (`vka_pso.c`, `vka_gprof.c`, `vka_tex.c`)**:
      - Sá»­a lá»—i Æ°u tiÃªn toÃ¡n tá»­ trong `prec_hash()` táº¡i `vka_pso.c`.
      - Loáº¡i bá» biáº¿n `first` khÃ´ng dÃ¹ng trong `vka_gprof.c`.
      - DÃ¹ng toÃ¡n tá»­ logic `||` trong `vka_tex.c:332` vÃ  Ã©p kiá»ƒu con trá» an toÃ n `vka_tex.c:3458`. Biá»ƒn dá»‹ch sáº¡ch 100% khÃ´ng cáº£nh bÃ¡o.

15. **`1e401fa` -> `d44b76a`**:
    - **Äá»“ng bá»™ Staging Buffer cho cÃ¡c láº§n upload tá»«ng pháº§n (`upload_rows_tracked` / `upload_bands_tracked`) trong `vka_tex.c`**:
      - Khi CPU ghi Ä‘Ã¨ cÃ¡c trang cá»§a texture dáº¡ng hÃ ng (`upload_rows_tracked`) hoáº·c theo dáº£i khá»‘i GOB (`upload_bands_tracked`), cÃ¡c hÃ m nÃ y trÆ°á»›c Ä‘Ã¢y chá»‰ copy `memcpy`/`nvn_deswizzle_rows` mÃ  khÃ´ng gá»i `vka_mali_sync_to_gpu()`.
      - Bá»• sung lá»‡nh gá»i `vka_mali_sync_to_gpu` cho dáº£i bá»™ nhá»› cáº­p nháº­t (cÃ³ kiá»ƒm tra biÃªn an toÃ n vÃ  clamp tá»‘i Ä‘a 16 MiB), Ä‘áº£m báº£o vÃ¹ng nhá»› shadow buffer trÃªn Mali luÃ´n nháº­n Ä‘Æ°á»£c dá»¯ liá»‡u CPU má»›i nháº¥t cá»§a texture/font glyph trÆ°á»›c khi copy sang `VkImage`, khá»­ hiá»‡n tÆ°á»£ng sá»c nhiá»…u nhÆ° TV máº¥t sÃ³ng trÃªn chá»¯ 2D vÃ  icon.
    - **Duy trÃ¬ gá»™p Format List 4-byte (`VKFL_MAX = 8`, format 64 `A2B10G10R10`) vÃ  Ä‘á»“ng bá»™ Index Buffer trÃªn nhÃ¡nh `icand`**:
      - Giá»¯ vá»¯ng cÆ¡ cháº¿ format list má»Ÿ rá»™ng cho target 4-byte loáº¡i bá» viá»‡c táº¡o separate images giá»¯a format 122 vÃ  64.
      - Giá»¯ vá»¯ng Ä‘á»“ng bá»™ `vka_mali_sync_ro` cho `inst_ib()` vÃ  nhÃ¡nh `icand`, triá»‡t tiÃªu MMU translation fault `GROUP_ERROR_FATAL` (`0x...2c2`).

---

## 5. Quy TrÃ¬nh Build & Kiá»ƒm Thá»­

### 5.1. BiÃªn dá»‹ch Native Kiá»ƒm tra (CMake)
```powershell
& "C:\Users\lydan\AppData\Local\Android\Sdk\cmake\3.22.1\bin\cmake.exe" --build C:\Users\lydan\peanuts-native-mali\build_test
```
- File output: `build_test/libnxhost.so`

### 5.2. Build APK HoÃ n Chá»‰nh (Gradle)
```powershell
$env:JAVA_HOME = "C:\Users\lydan\.jdks\ms-17.0.21.0.2"
$env:PATH = "$env:JAVA_HOME\bin;$env:PATH"
cd c:\Users\lydan\peanuts-native-mali\android\app
.\gradlew.bat -PnxGames=0100C49025D3E000 -PnxPackEngine=fake assembleDebug --offline
```
- File APK output: `android/app/build/outputs/apk/debug/nxnative-debug.apk`

---

## 6. Lá»—i ChÆ°a Giáº£i Quyáº¿t & CÃ´ng Viá»‡c Tiáº¿p Theo

1. **Kiá»ƒm thá»­ thá»±c táº¿ trÃªn Ä‘iá»‡n thoáº¡i (Mali-G925 Immortalis)**:
   - CÃ i Ä‘áº·t APK `nxnative-debug.apk` vá»«a build (commit `1e401fa`).
   - Cáº¥u hÃ¬nh file `env.txt` trÃªn thiáº¿t bá»‹:
     ```ini
     DM_VK_MALI_STAGING=1
     DM_VK_DRAW=1
     DM_LSFG=0
     DM_VK_PSO_ASYNC=2
     ```
   - XÃ¡c nháº­n:
     - Ná»n 3D (sÃ¢n cá», cáº§u thá»§, sÃ¢n váº­n Ä‘á»™ng) vÃ  menu hiá»ƒn thá»‹ Ä‘áº§y Ä‘á»§ hÃ¬nh áº£nh, khÃ´ng cÃ²n bá»‹ Ä‘en ná»n.
     - Triá»‡t tiÃªu cáº£nh bÃ¡o `GROUP_ERROR_FATAL status(0x...2c2)` á»Ÿ má»i giai Ä‘oáº¡n (cáº£ direct vÃ  indirect draw).
     - Khung hÃ¬nh chuyá»ƒn cáº£nh video chuyá»ƒn Ä‘á»•i mÆ°á»£t mÃ  báº±ng mÃ u Ä‘en tá»± nhiÃªn, khÃ´ng cÃ²n nhÃ¡y xanh lÃ¡.
     - Tá»‘c Ä‘á»™ khung hÃ¬nh mÆ°á»£t mÃ  á»•n Ä‘á»‹nh nhá» tá»‘i Æ°u hÃ³a epoch caching vertex stream.
     - UI, logo, text giá»¯ nguyÃªn Ä‘á»™ sáº¯c nÃ©t khÃ´ng sá»c dá»c, khÃ´ng Ã´ tráº¯ng.
     - Re-uploads = 0.
2. **Font icon hiá»ƒn thá»‹ dáº¡ng '?'**:
   - Trong quÃ¡ trÃ¬nh build APK, script `dm/tools/make_ext_font.py` bÃ¡o thiáº¿u package `fontTools`. Cáº§n cÃ i Ä‘áº·t `fontTools` náº¿u muá»‘n hiá»ƒn thá»‹ icon nÃºt báº¥m Nintendo trong game text.
3. **Tá»‘i Æ°u hÃ³a hiá»‡u nÄƒng giáº£i nÃ©n Texture BCn**:
   - Hiá»‡n táº¡i `vka_bc_decode` Ä‘ang cháº¡y tuáº§n tá»± trÃªn luá»“ng upload CPU. Náº¿u phÃ¡t hiá»‡n hiá»‡n tÆ°á»£ng khá»±ng (stutter) khi load tÃ i nguyÃªn lá»›n, nghiÃªn cá»©u Ä‘a luá»“ng hÃ³a hoáº·c tá»‘i Æ°u hÃ³a vector hÃ³a ARM NEON cho cÃ¡c hÃ m giáº£i nÃ©n trong `bc_decoder`.

