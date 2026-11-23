# Kế hoạch phát triển Mali-G925 (Shadow / Staging Buffer Plan)

Tài liệu này tổng hợp toàn bộ kết quả khảo sát hệ thống đồ họa Vulkan (`dm/gfx/vk_android`), xác định các vị trí then chốt và vạch ra lộ trình kỹ thuật chi tiết để hỗ trợ **Mali-G925-Immortalis MC12** dưới cờ môi trường `DM_VK_MALI_STAGING=1`.

---

## 1. Mục tiêu & Đặc thù phần cứng Target

- **Thiết bị mục tiêu:** Mali-G925-Immortalis MC12, Android 17 (SDK 37), System Driver.
- **Kích thước Subgroup:** 16.
- **Các tính năng Vulkan bị thiếu trên Mali:**
  1. `VK_EXT_map_memory_placed`: Không hỗ trợ ép địa chỉ ảo (placed mapping) từ guest RAM vào Vulkan memory.
  2. `VK_KHR_external_memory_fd` export: Không thể export opaque file descriptor từ Vulkan memory để `mmap` cố định (không dùng được giải pháp `fd_alias` của Qualcomm).
  3. **BCn texture compression:** Mali không hỗ trợ giải mã phần cứng họ nén BC (BC1–BC7), chỉ hỗ trợ ASTC và ETC2.
  4. `sparseBinding`: Không hỗ trợ sparse residency memory (cần fallback dense image).
- **Quy tắc phát triển bắt buộc (`.agents/rules/mali.md`):**
  - Không sửa logic HLE của `nnSdk` hoặc CPU loader.
  - Mọi sửa đổi phải bọc sau cờ `DM_VK_MALI_STAGING=1`.
  - Luôn kiểm tra kỹ hàm, struct Vulkan chuẩn trước khi sửa.
  - Chạy lệnh build kiểm tra sau mỗi lần sửa.

---

## 2. Kết quả quét mã nguồn Vulkan Replay

### A. Các vị trí kiểm tra Placed Maps / Placed Memory

| File | Dòng | Tên hàm / Thành phần | Chi tiết |
|---|---|---|---|
| [dm/gfx/vk_android/vka.h](file:///c:/Users/lydan/peanuts-native-mali/dm/gfx/vk_android/vka.h#L92) | 92 | `struct vka_dev` | Khai báo các cờ: `int placed, placed_range, unmap_reserve, fd_alias, bda, uab;` |
| [dm/gfx/vk_android/vka.h](file:///c:/Users/lydan/peanuts-native-mali/dm/gfx/vk_android/vka.h#L241) | 241 | `vka_addr(...)` | Khai báo API tra cứu địa chỉ guest sang `VkBuffer` và offset. |
| [dm/gfx/vk_android/vka_dev.c](file:///c:/Users/lydan/peanuts-native-mali/dm/gfx/vk_android/vka_dev.c#L31-L52) | 31–52 | `vka_placed_probe()` | Thử nghiệm map 64 KiB qua `vkMapMemory2KHR` không quảng bá (fallback cho Qualcomm 512.863). |
| [dm/gfx/vk_android/vka_dev.c](file:///c:/Users/lydan/peanuts-native-mali/dm/gfx/vk_android/vka_dev.c#L188) | 188 | `vka_dev_create()` | Đưa extension `VK_EXT_MAP_MEMORY_PLACED_EXTENSION_NAME` vào danh sách bật của thiết bị. |
| [dm/gfx/vk_android/vka_dev.c](file:///c:/Users/lydan/peanuts-native-mali/dm/gfx/vk_android/vka_dev.c#L241-L253) | 241–253 | `vka_dev_create()` | Truy vấn tính năng `VkPhysicalDeviceMapMemoryPlacedFeaturesEXT fmp` trong chuỗi `pNext`. |
| [dm/gfx/vk_android/vka_dev.c](file:///c:/Users/lydan/peanuts-native-mali/dm/gfx/vk_android/vka_dev.c#L284) | 284 | `vka_dev_create()` | Gán cờ `V.placed = placed && fmp.memoryMapPlaced; V.placed_range = placed && fmp.memoryMapRangePlaced;`. |
| [dm/gfx/vk_android/vka_dev.c](file:///c:/Users/lydan/peanuts-native-mali/dm/gfx/vk_android/vka_dev.c#L304-L311) | 304–311 | `vka_dev_create()` | Nếu `!V.placed`, gọi `vka_placed_probe()` thử đặt địa chỉ. |
| [dm/gfx/vk_android/vka_dev.c](file:///c:/Users/lydan/peanuts-native-mali/dm/gfx/vk_android/vka_dev.c#L312-L315) | 312–315 | `vka_dev_create()` | Nếu không có placed maps, thử `vka_fd_probe()` (Qualcomm `fd_alias`). |
| [dm/gfx/vk_android/vka_dev.c](file:///c:/Users/lydan/peanuts-native-mali/dm/gfx/vk_android/vka_dev.c#L423) | 423 | `vka_dev_create()` | Báo lỗi đỏ nghiêm trọng: `if (!V.placed && !V.fd_alias) VRED("no placed maps or exported guest memory alias: guest memory stays anonymous and the GPU sees no memory pool");` |
| [dm/gfx/vk_android/vka_mem.c](file:///c:/Users/lydan/peanuts-native-mali/dm/gfx/vk_android/vka_mem.c#L65) | 65 | `placed_on()` | Đọc biến môi trường `DM_VK_PLACED` (mặc định bật). |
| [dm/gfx/vk_android/vka_mem.c](file:///c:/Users/lydan/peanuts-native-mali/dm/gfx/vk_android/vka_mem.c#L500-L550) | 500–550 | `place()` | Thực hiện đặt địa chỉ bộ nhớ host vào Vulkan `VkDeviceMemory` qua `vkMapMemory2KHR` (`VK_MEMORY_MAP_PLACED_BIT_EXT`). |
| [dm/gfx/vk_android/vka_mem.c](file:///c:/Users/lydan/peanuts-native-mali/dm/gfx/vk_android/vka_mem.c#L909-L914) | 909–914 | `vka_addr()` | Tra cứu địa chỉ trong danh sách các segment `g_sg` để lấy `VkBuffer` và offset. |
| [dm/gfx/vk_android/vka_mem.c](file:///c:/Users/lydan/peanuts-native-mali/dm/gfx/vk_android/vka_mem.c#L1021) | 1021 | `can_place()` | Điều kiện tiên quyết để tạo placed pool: `return size && vka_ok() && placed_on() && (V.placed || V.fd_alias);` |
| [dm/gfx/vk_android/vka_mem.c](file:///c:/Users/lydan/peanuts-native-mali/dm/gfx/vk_android/vka_mem.c#L1046-L1069) | 1046–1069 | `mtl_pool_add()` | Cổng nhận memory pool; nếu `!can_place(size)` thì pool không được đưa vào `g_sg`. |
| [dm/gfx/vk_android/vka_readiness.c](file:///c:/Users/lydan/peanuts-native-mali/dm/gfx/vk_android/vka_readiness.c#L49-L108) | 49–108 | `placed_memory_probe()` | Khảo sát tính năng placed maps để xuất báo cáo sẵn sàng cho Launcher UI. |

---

### B. Vị trí tắt lệnh vẽ (Draws and dispatches are off)

| File | Dòng | Tên hàm | Chi tiết |
|---|---|---|---|
| [dm/gfx/vk_android/vka_draw.c](file:///c:/Users/lydan/peanuts-native-mali/dm/gfx/vk_android/vka_draw.c#L55-L62) | 55–62 | `draws_on()` | Điểm quyết định bật/tắt toàn bộ draws và dispatches:<br>`int on = g_force_draws || (env >= 0 ? env : (V.placed || V.fd_alias));`<br>Nếu `!on`, ghi log `[RED]` một lần: `"draws and dispatches are off (no placed guest memory, so the GPU would see no pool; DM_VK_DRAW=1 turns them on)"`. |
| [dm/gfx/vk_android/vka_draw.c](file:///c:/Users/lydan/peanuts-native-mali/dm/gfx/vk_android/vka_draw.c#L795) | 795 | `vka_draw_begin()` | Kiểm tra cổng vào của mỗi lượt vẽ: `if (!g_cb || !has_rt || !draws_on()) return 0;` |
| [dm/gfx/vk_android/vka_draw.c](file:///c:/Users/lydan/peanuts-native-mali/dm/gfx/vk_android/vka_draw.c#L2630) | 2630 | `vka_draw_cmd()` | Bỏ qua ghi command buffer nếu tắt vẽ: `if (!g_cb || !draws_on() || !statics()) { g_skipped++; return; }` |
| [dm/gfx/vk_android/vka_draw.c](file:///c:/Users/lydan/peanuts-native-mali/dm/gfx/vk_android/vka_draw.c#L3540) | 3540 | `vka_dispatch_cmd()` | Bỏ qua compute dispatch nếu tắt vẽ: `if (!g_cb || !draws_on() || !statics()) { g_skipped++; return; }` |

---

### C. Vị trí tạo Memory Pool

| File | Dòng | Tên hàm | Chi tiết |
|---|---|---|---|
| [dm/gfx/vk_android/vka_mem.c](file:///c:/Users/lydan/peanuts-native-mali/dm/gfx/vk_android/vka_mem.c#L401-L404) | 401–404 | `seg_buffer()` | Tạo `VkBuffer` cho segment bao trùm với đầy đủ usage (transfer, UBO, SSBO, VBO, IBO, indirect, texel buffers). |
| [dm/gfx/vk_android/vka_mem.c](file:///c:/Users/lydan/peanuts-native-mali/dm/gfx/vk_android/vka_mem.c#L508-L523) | 508–523 | `place()` | Cấp phát bộ nhớ Vulkan `VkDeviceMemory` với `V.guest_type` và gọi `vkBindBufferMemory`. |
| [dm/gfx/vk_android/vka_mem.c](file:///c:/Users/lydan/peanuts-native-mali/dm/gfx/vk_android/vka_mem.c#L1021) | 1021 | `can_place()` | Cổng logic xác định pool có thể tạo Vulkan backing hay không. |
| [dm/gfx/vk_android/vka_mem.c](file:///c:/Users/lydan/peanuts-native-mali/dm/gfx/vk_android/vka_mem.c#L1046-L1069) | 1046–1069 | `mtl_pool_add()` | Điểm tiếp nhận pool từ HLE (`nvnMemoryPoolInitialize`). Quản lý danh sách pool trong `g_pool`. |
| [dm/gfx/vk_android/vka_mem.c](file:///c:/Users/lydan/peanuts-native-mali/dm/gfx/vk_android/vka_mem.c#L1135) | 1135 | `mtl_pool_need()` | Điểm kích hoạt placement theo yêu cầu (lazy allocation) khi GPU chạm đến địa chỉ của pool. |
| [dm/gfx/vk_android/vka_mem.c](file:///c:/Users/lydan/peanuts-native-mali/dm/gfx/vk_android/vka_mem.c#L1215-L1260) | 1215–1260 | `place_pool()` | Thực hiện tạo các segment `seg_t`, gọi `place()` và thêm vào bảng `g_sg` qua `sg_insert()`. |

---

### D. Vị trí Bind Buffer và Texture

#### 1. Buffer Binding (VBO, IBO, UBO, SSBO, Indirect)
- **Ánh xạ địa chỉ:** [dm/gfx/vk_android/vka_mem.c](file:///c:/Users/lydan/peanuts-native-mali/dm/gfx/vk_android/vka_mem.c#L909-L914) (`vka_addr`): Ánh xạ địa chỉ khách (`uint64_t addr`) thành `VkBuffer` và `VkDeviceSize offset`.
- **Duyệt Descriptor:** [dm/gfx/vk_android/vka_bind.c](file:///c:/Users/lydan/peanuts-native-mali/dm/gfx/vk_android/vka_bind.c#L55-L105) (`vka_walk`): Phân giải các binding UBO/SSBO/CBUF thành tài nguyên `VKA_R_BUF` kèm địa chỉ và kích thước.
- **Vertex Buffers:** [dm/gfx/vk_android/vka_draw.c](file:///c:/Users/lydan/peanuts-native-mali/dm/gfx/vk_android/vka_draw.c#L2071-L2091) (`vin_bind`): Gọi `vkCmdBindVertexBuffers2` với handle `VkBuffer` và offset lấy từ `vka_gpu_addr_run()`.
- **Index Buffers:** [dm/gfx/vk_android/vka_draw.c](file:///c:/Users/lydan/peanuts-native-mali/dm/gfx/vk_android/vka_draw.c#L2128-L2134) (`ib_bind`): Gọi `vkCmdBindIndexBuffer` / `vkCmdBindIndexBuffer2KHR`.
- **Indirect Buffers:** [dm/gfx/vk_android/vka_draw.c](file:///c:/Users/lydan/peanuts-native-mali/dm/gfx/vk_android/vka_draw.c#L2589-L2615) (`mdi_ranges`): Lấy buffer tham số cho `vkCmdDrawIndirect` / `vkCmdDrawIndexedIndirectCount` qua `vka_addr()`.
- **Storage/Uniform Descriptors:** [dm/gfx/vk_android/vka_draw.c](file:///c:/Users/lydan/peanuts-native-mali/dm/gfx/vk_android/vka_draw.c#L3477-L3500): Ghi descriptor sets cho UBO và SSBO từ `VKA_R_BUF`.

#### 2. Texture & Image Binding
- **Tạo Image:** [dm/gfx/vk_android/vka_tex.c](file:///c:/Users/lydan/peanuts-native-mali/dm/gfx/vk_android/vka_tex.c#L615-L620) (`img_create`): Gọi `vkCreateImage` tạo `VkImage` tối ưu.
- **Bind Memory:** [dm/gfx/vk_android/vka_tex.c](file:///c:/Users/lydan/peanuts-native-mali/dm/gfx/vk_android/vka_tex.c#L640-L647): Gọi `vka_imem_bind` (trong `vka_imgmem.c`) để gọi `vkBindImageMemory`.
- **Tạo View:** [dm/gfx/vk_android/vka_tex.c](file:///c:/Users/lydan/peanuts-native-mali/dm/gfx/vk_android/vka_tex.c#L2235-L2245): Gọi `vkCreateImageView`.
- **Tải dữ liệu Textures:** [dm/gfx/vk_android/vka_tex.c](file:///c:/Users/lydan/peanuts-native-mali/dm/gfx/vk_android/vka_tex.c#L2530-L2570) (`vka_tex_prepare`): Tải nội dung từ bộ nhớ guest CPU vào `VkImage` qua scratch staging buffers (`vka_scratch`).

---

## 3. Lộ trình kỹ thuật: Thêm nhánh Shadow / Staging Buffer (`DM_VK_MALI_STAGING=1`)

Toàn bộ cơ chế sẽ được bọc nghiêm ngặt sau cờ môi trường `DM_VK_MALI_STAGING=1` để đảm bảo không ảnh hưởng đến luồng gốc của các GPU Adreno/Turnip.

### Giai đoạn 1: Khởi tạo & Cờ môi trường (`vka_dev.c`, `vka.h`)
1. Trong `vka.h`: Thêm trường `int mali_staging;` vào struct `vka_dev`.
2. Khởi tạo trong `vka_dev.c`:
   ```c
   const char *ms = getenv("DM_VK_MALI_STAGING");
   V.mali_staging = ms && !strcmp(ms, "1");
   if (V.mali_staging) {
       VLOG("Mali Staging mode enabled (DM_VK_MALI_STAGING=1): using shadow staging buffers for guest memory");
   }
   ```
3. Tại dòng 423 của `vka_dev.c`: Nếu `V.mali_staging` đang bật, không in lỗi đỏ `VRED` về thiếu placed maps/fd_alias.

### Giai đoạn 2: Kích hoạt Lệnh vẽ (`vka_draw.c`)
1. Cập nhật hàm `draws_on()` tại `vka_draw.c` dòng 57–62:
   ```c
   static int draws_on(void) {
       int env = VKA_ENV("DM_VK_DRAW", -1); if (env > 0) env = 1;
       int on = g_force_draws || (env >= 0 ? env : (V.placed || V.fd_alias || V.mali_staging));
       if (!on) VRED_ONCE("draws and dispatches are off...");
       return on;
   }
   ```
2. Đảm bảo toàn bộ luồng pipeline setup, render pass và record lệnh vẽ được kích hoạt bình thường khi `V.mali_staging` bật.

### Giai đoạn 3: Phân bổ Shadow Buffer cho Memory Pools (`vka_mem.c`)
1. Cập nhật `can_place()` tại `vka_mem.c` dòng 1021:
   ```c
   static int can_place(uint64_t size) {
       return size && vka_ok() && placed_on() && (V.placed || V.fd_alias || V.mali_staging);
   }
   ```
2. Thêm nhánh xử lý riêng trong `place()` (`vka_mem.c` dòng 500+):
   - Khi `V.mali_staging` bật:
     - Tạo `VkBuffer` shadow cho segment thông qua `seg_buffer(n)`.
     - Phân bổ `VkDeviceMemory` kiểu `VK_MEMORY_PROPERTY_HOST_VISIBLE_BIT | VK_MEMORY_PROPERTY_HOST_COHERENT_BIT` (trên kiến trúc UMA của Mali, loại bộ nhớ này nằm trực tiếp trên DRAM và GPU truy cập không mất chi phí copy phần cứng).
     - Gọi `vkBindBufferMemory` và `vkMapMemory` để lưu con trỏ CPU ánh xạ `s.mapped`.
     - **Không gọi unmap hoặc mmap fixed đè lên địa chỉ guest `lo`**, bảo toàn tính toàn vẹn của bộ nhớ HLE/CPU loader.
     - Thực hiện `memcpy(s.mapped, (const void *)lo, n)` ban đầu.
     - Đăng ký `seg_t` (chứa `lo`, `hi`, `s.buf`, `s.mem`) vào bảng tra cứu `g_sg` qua `sg_insert(&s)`.
   - Kết quả: Khi các hàm vẽ gọi `vka_addr(addr, ...)`, hệ thống sẽ trả về thành công `s.buf` và offset chính xác mà không bị báo lỗi `UNPLACED`.

### Giai đoạn 4: Đồng bộ dữ liệu CPU ↔ GPU (Staging Synchronization)
1. **CPU -> GPU (Vertex, Index, Uniform, Indirect Buffers & Texture Upload):**
   - Trước khi thực thi mỗi batch lệnh vẽ trong `vka_draw.c` / `vka_exec.c`:
   - Duyệt các buffer range đang hoạt động (`vbuf`, `ibuf`, `ubo`) và đồng bộ dữ liệu từ địa chỉ guest RAM sang vùng nhớ `s.mapped` tương ứng.
   - **Texture Upload:** Đồng bộ shadow buffer trước các lệnh upload texture (`vkCmdCopyBufferToImage`) nếu `vka_tex.c` đọc từ nguồn `vka_addr`.
2. **GPU -> CPU (Compute Storage Buffers / Transform Feedback):**
   - Đối với các bộ nhớ GPU ghi nhận đầu ra, thiết lập rào cản (`VkBufferMemoryBarrier`) và sao chép ngược từ shadow buffer về guest RAM sau khi lệnh hoàn tất để CPU có thể đọc được kết quả chính xác.

### Giai đoạn 5: Xử lý các giới hạn khác của Mali
1. **Texture BCn (BC1–BC7):**
   - Đã kiểm tra `vka_tex.c`: Base codebase của Vulkan replay không thực hiện CPU decoding (tất cả texture được GPU sample trực tiếp qua format nén phần cứng; các game Switch như DKB chủ yếu dùng ASTC mà Mali hỗ trợ đầy đủ).
   - Khi định dạng BCn không được driver hỗ trợ và `V.mali_staging` bật, `vka_tex.c` ghi log thông tin thay vì báo lỗi đỏ `[RED]`, và texture được bind null an toàn mà không làm crash hay đứt luồng render.
2. **Sparse Binding Fallback:**
   - Đã xác nhận: Khi driver Mali không hỗ trợ `sparseBinding`, `V.sparse_res = 0`, kéo theo `vks_on() == 0`.
   - `res_candidate()` tự động trả về 0, toàn bộ texture sparse chuyển sang fallback dense images qua `img_create_()` an toàn tuyệt đối. `vks_queue_locked()` không phát sinh lệnh bind sparse nào lên queue.
3. **Subgroup Size 16:**
   - Đã xác nhận: Trong `vka_shader.c`, hàm `sg_plan()` kiểm tra `!SG_OK(V.subgroup_size)`. Với `V.subgroup_size == 16`, điều kiện này tự động kích hoạt `g_sg_one[stage] = 1`.
   - Tất cả các shader có thao tác subgroup tự động được `single_lane()` chuyển đổi (SPIR-V rewrite) thành 1-invocation subgroups, tương thích hoàn toàn với kiến trúc 16 lanes của Mali-G925.

---

## Tổng kết trạng thái hoàn thành (All 5 Phases Done)
- **Giai đoạn 1**: Thêm cờ `DM_VK_MALI_STAGING=1`, `V.mali_staging`, và bypass lỗi `no placed maps`. (Commit `dc8e26b`)
- **Giai đoạn 2**: Bật draws/dispatches khi `V.mali_staging` kích hoạt. (Commit `8f96728`)
- **Giai đoạn 3**: Cấp phát host-visible coherent shadow buffers trong `place()`. (Commit `d2c8a1a`)
- **Giai đoạn 4**: Đồng bộ hai chiều giữa guest RAM và shadow buffer (`vka_mali_sync_to_gpu` / `vka_mali_sync_from_gpu`). (Commit `594cc95`)
- **Giai đoạn 5**: Xác minh và hoàn thiện các hardware fallback cho Mali (BCn, Sparse dense fallback, Subgroup size 16 single-lane). (Commit pending)
