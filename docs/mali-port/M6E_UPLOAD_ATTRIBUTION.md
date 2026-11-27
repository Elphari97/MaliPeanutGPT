# M6E.1 — Focused Upload Attribution Report

- **Branch**: `m6e-overdrive` (over `c345669`, `mali-v0.2-flowstate`)
- **Device**: Xiaomi 15T Pro (`Mali-G925-Immortalis MC12`, stock Vulkan `1.3.278` driver `0xc401000`)
- **Attribution Build**: `peanut-mali-gpt-0100C49025D3E000-m6e-attrib-c345669-dirty-debug.apk` (`SHA-256: 890A9298BF028D92067B73EAAA22C7CCCB0629967DFC38C0AAB6E1378B9226C6`)
- **Attribution Log**: `.mali-dev/logs/m6e/m6e1_attrib.log` (`DM_VK_MALI_UPLOAD_ATTRIB=1`, `~120 s` active FC 27 Kick Off gameplay)

---

## 1. FlowState Baseline Context (`c345669`, 2-Match Standalone)

From `.mali-dev/logs/m6dv/flowstate_standalone_2match.log` (`42,702` frames, `1,595.65 s`):
- `bytes_to_gpu`: `1,370,093.50 MB` (`32.16 MB/frame`)
- `bytes_from_gpu`: `34,093.49 MB` (`0.800 MB/frame`)
- `vka_mali_sync_ro` cache: `126,851,709` hits / `24,427,157` misses (`83.9%` hit rate), `43,083` resets (`vka_mali_sync_reset()` every submission)
- `M5C texprof` (`42,900` prepares): `gw_sync 33,847.0 ms`, `gw_up 84,599.4 ms`, `dirty_scan 56,499.3 ms` (`dirty_up 12,758.1 ms`), `desc 106.1 ms`
- Active gameplay `pace cost`: `recording 13.6 ms/frame` (`draws 8.4–8.9 ms` + `texture prepare 4.2–4.3 ms`)

---

## 2. Exact `bytes_to_gpu` Call-Site Attribution (`m6e1_attrib.log`)

Using `DM_VK_MALI_UPLOAD_ATTRIB=1` (measuring exact `memcpy` bytes into `s.mali_mapped` and `memcmp(shadow, guest)` unchanged-byte ratio per call site):

| Rank | Source (`M6E_SRC_*`) | Calls | Requested MB | Transferred MB | % of Total | Unchanged MB (`memcmp == 0`) | Unchanged % | Sync CPU ms |
|---|---|---|---|---|---|---|---|---|
| **1** | **`TBUF`** (`tbuf_img_ask` + `vka_tbuf`) | `19,178` | `38,673.19` | **`23,897.24`** | **35.6%** | **`23,897.24`** | **100.0%** | `18,517.7` |
| **2** | **`VERTEX`** (`vin_bind`) | `6,457,856` | `367,027.26` | **`15,693.16`** | **23.4%** | **`15,381.68`** | **98.0%** | `16,530.4` |
| **3** | **`UBO`** (`ubo_desc`, `ro=0`) | `7,375,114` | `12,208.44` | **`12,064.78`** | **18.0%** | **`11,866.61`** | **98.4%** | `15,556.1` |
| **4** | **`TEX_UP`** (`upload*`) | `33,276` | `15,759.14` | **`6,987.11`** | **10.4%** | **`6,248.14`** | **89.4%** | `5,351.3` |
| **5** | **`SSBO`** (`ssbo_desc`) | `6,222,346` | `13,859,531.74` | **`4,855.90`** | **7.2%** | `171.72` | 3.5% | `3,341.4` |
| **6** | **`EXEC_COPY`** (`buf_copy`/`copy_bt`) | `34,527` | `2,148.43` | **`2,148.31`** | **3.2%** | `861.01` | 40.1% | `1,103.5` |
| **7** | **`INDEX`** (`inst_ib`/IB) | `1,228,699` | `3,389.41` | **`1,492.62`** | **2.2%** | **`1,491.82`** | **99.9%** | `2,457.6` |
| **8** | **`INDIRECT`** (`draw`/`dispatch` args) | `5,994` | `0.09` | `0.00` | 0.0% | `0.00` | 0.0% | `7.0` |
| **Total** | — | — | — | **`67,139.12`** | **100.0%** | **`59,918.22`** | **89.2%** | — |

*(Note: `Sync CPU ms` under `DM_VK_MALI_UPLOAD_ATTRIB=1` includes the diagnostic `memcmp` read of `HOST_COHERENT` `shadow` memory.)*

---

## 3. Key Attribution Findings

1. **89.2% of all `bytes_to_gpu` (`59,918.22 / 67,139.12 MB`) was byte-for-byte identical** to what was already in `s.mali_mapped`.
2. **Two root causes drove `TBUF` + `UBO` (`53.6%` of total `bytes_to_gpu`)**:
   - `ubo_desc()` (`vka_draw.c:1055`) passed `ro = 0`, bypassing `vka_mali_sync_ro()` completely and re-copying the same UBOs on every draw call (`7.37M` calls, `98.4%` unchanged).
   - `vka_tbuf_refresh()` (`vka_tbuf.c:175`) passed `ro = 0`, bypassing `vka_mali_sync_ro()` completely on every frame (`23.9 GB`, `100.0%` unchanged).
3. **`vka_mali_sync_reset()` (`vka_draw.c:166`) wiped `g_mali_ivs` on every submission** (`4,602` resets), forcing static `TBUF` (`tbuf_img_ask`), `VERTEX`, and `INDEX` buffers (many in virtual pools) to re-upload every frame.
4. **`dirty_scan` (`vka_tex.c`)**: Visited `10,864,274` image checks across `4,390` scans, finding `167,008` clean vs `31,530` dirty (`1.5:1` to `5.3:1` clean-to-hit ratio on `nvn_dirty_since_span`).
