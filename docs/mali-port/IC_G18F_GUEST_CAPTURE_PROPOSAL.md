# IC-G18F — Bounded Guest Maxwell Reference Capture Proposal

- **Status**: **PROPOSAL ONLY — AWAITING TECHNICAL LEAD & PROJECT OWNER AUTHORIZATION**
- **Do Not Execute Without Approval**: No instrumented build, no APK build, and no game launch was performed during IC-G18V.
- **Purpose**: Close the single remaining P0 evidence gap blocking IC-G19 — determine the authoritative guest Maxwell user-clip enable mask (`0x544`) and per-plane CLIP/CULL operation (`0x650`) for the failing Demon Slayer vertex-only pipeline (`VS 206f0c6f284f21e1`) and, if reached, the secondary pipeline (`VS 7ae2d605ff360404` / `FS d64c6e2e7d9f058c`).

---

## 1. Why IC-G18F Is Now Actionable

IC-G18D was previously `BLOCKED` because the local NUP alone lacked a verified Eden loader path and IC-G18E mistakenly reported that Eden's Android log did not confirm the running NSO Build IDs.

IC-G18V's direct audit of `eden_log.txt.old.txt:334–337` **verified** that the user's existing Demon Slayer base XCI + v1.80 (`917504`) update NSP already boots in Eden Nightly (`4ddefde5e1`) with the **exact matching NSO Build IDs** from MaliPeanutGPT's stock HLE capture (`195234.log`):

- **Base Title ID**: `0100AD80208A8000` (`Demon Slayer -Kimetsu no Yaiba- The Hinokami Chronicles 2`, v1.00 Base XCI)
- **Update Title ID & Version**: `0100AD80208A8800`, Update `v1.80` (`v917504` NSP)
- **Required NSO Build IDs (MUST match verbatim before accepting any trace)**:
  - `rtld`: `1C6DAA47389CB7915F054CBE9750A98EF821A78C`
  - `main`: `DADF52C97D951FBCC95F1A7468A7FD3E` (64-char padded in NUP: `dadf52c97d951fbcc95f1a7468a7fd3e00000000000000000000000000000000`)
  - `subsdk0`: `7C1A58CAC01C4AA3935C6243F69CF0D39B351C44`
  - `sdk`: `835C229763CE5C1816A70F875BD70CCD94A85041`
- **Why Shader Dumping Alone Is Insufficient**:
  - Eden's `.ash` shader dumps (`shader_environment.cpp:95–119`) hash code with `CityHash64`, omit the NVN control prefix, append alignment padding, and record zero Maxwell register state.
  - MaliPeanutGPT's HLE key `206f0c6f284f21e1` (`hle_nvn.c:1159`, `nvn_ctl_lens` + `keys_hash`) is the first 8 bytes of `SHA-256(control_prefix || guest_code_bytes)`. Therefore, Eden's shader hash CANNOT be assumed to match `206f0c6f284f21e1` without capturing raw guest shader code bytes + SPH/program header bytes and correlating them offline.

---

## 2. Capture Environment & Instrumentation Scope

Use an **isolated, research-only instrumented build of Eden** (pinned to commit `4ddefde5e1735304c7143d27d87f715709b88aa7` or current desktop Windows/Linux build to avoid Android GPU/memory instability — desktop Windows/Linux with the user's same Base XCI + v1.80 NSP is strongly preferred because it avoids stock Mali driver limitations and runs cleanly under Vulkan validation!). Zero Eden GPL code enters MaliPeanutGPT.

### Required Trace Points (Exact Pinned Source Locations)

1. **Startup Build-ID Verification (`core/file_sys/patch_manager.cpp:475`)**:
   - Record all loaded NSO `build_id` values and abort capture if `main`, `subsdk0`, or `sdk` do not match Section 1.
2. **Channel & Class/Subchannel Binding (`video_core/control/channel_state.cpp`, `video_core/dma_pusher.cpp:113`, `video_core/engines/maxwell_3d.cpp:280`)**:
   - Track per-channel allocation generation (`channel_id`), bound 3D class ID (confirming Maxwell B197 / Ampere C797 or actual class), and subchannel index.
   - Maintain a small bounded per-channel history ring (`<= 32` entries per register) recording EVERY write to:
     - **`SET_USER_CLIP_ENABLE`** (word method `0x544`, byte offset `0x1510`): raw incoming payload, effective stored word after shadow RAM (`ConsumeSinkImpl` / `CallMethod`), submission ordinal, DMA packet/macro cursor, and provenance tag (`EXPLICIT_WRITE`, `SHADOW_RESTORE`, `MME_MACRO`, or `EMULATOR_ZERO_DEFAULT` if never written since `InitializeRegisterDefaults`).
     - **`SET_USER_CLIP_OP`** (word method `0x650`, byte offset `0x1940`): same fields and provenance tag.
   - Also record `SET_VIEWPORT_CLIP_CONTROL` (`0x64f`) and `SET_RASTER_ENABLE` / `SET_DEPTH_TEST_ENABLE` / `SET_DEPTH_WRITE_ENABLE` / `SET_DEPTH_FUNC` / `SET_STENCIL_ENABLE` at draw time for cross-check.
3. **Draw Dispatch & Pipeline Correlation (`video_core/engines/draw_manager.cpp:236`, `video_core/shader_cache.cpp:46`)**:
   - Trigger **ONLY** on draws matching the primary target filter:
     - Vertex stage enabled (`VertexB` active), Fragment stage **disabled** (`!FS` or null/passthrough — check both `shader_config[Fragment].enable == 0` AND any depth-only pass where `rt_control.count == 0` / zero active color attachments!),
     - Depth/stencil format = `D24S8` (`ZETA` format `Z24_S8` / `S8_Z24`),
     - Single sample (`msaa_mode == 1x`),
     - AND the bound VS writes `ClipDistance` (`info.stores.ClipDistances() != 0`, specifically plane 0 `0x2c0`).
   - Optionally trigger a **secondary** filter for two-stage (`VS + FS`), `0` color attachments, `D24S8`, `1x` sample draws where VS writes `ClipDistance` (to capture `7ae2d605ff360404` / `d64c6e2e7d9f058c`).

---

## 3. Required Per-Draw Captured Payload

For each matched draw, emit **one structured JSONL record** + **one raw binary shader blob** (deduplicated by code SHA-256):

1. **Provenance Header**: `title_id`, `update_version`, verified NSO `build_id`s, `channel_id`, `class_id`, `subchannel`, `frame_ordinal`, `draw_ordinal`.
2. **Effective Register State & History**:
   - `reg_0x544_effective` (decoded `enable_mask = raw & 0xff`, `plane0_enable = raw & 1`), plus last `<= 8` ordered writes (`payload`, `effective`, `provenance`, `packet_cursor`, `macro_id`).
   - `reg_0x650_effective` (decoded per-plane `op[i] = (raw >> (4*i)) & 1`, `0=CLIP`, `1=CULL`, `plane0_op`), plus last `<= 8` ordered writes with provenance.
   - Explicit flag if either register is still `EMULATOR_ZERO_DEFAULT` (never written by guest since channel init).
3. **Raw Shader Bytes for Exact HLE Key Correlation**:
   - Raw Maxwell `Shader::ProgramHeader` (`80`-byte SPH) + exact guest instruction code bytes (`start_address..read_highest`) for VS (and FS if present), plus GPU VA base/offset and Eden `CityHash64`.
   - Offline verification step: disassemble raw Maxwell code to locate the exact instruction PC, raw 64-bit opcode, and attribute offset `0x2c0` writing `ClipDistance[0]`, and confirm whether the guest code + control prefix hashes to HLE `206f0c6f284f21e1` (and match `vs_engine.bin` entry 42 / `shader_map.tsv:235`).
   - Also check the guest shader's runtime input `Uniform` / constant buffer values (`B[122]` / clip plane equation if bound!) and sample vertex `ClipDistance[0]` signs if feasible, without dumping full game assets.
4. **Draw & Render Target Correlation Signature**:
   - Active shader stage mask, color attachment count (`0`) and formats, `ZETA` format (`D24S8`), guest target width/height/layers/GPU VA, sample count (`1`), depth test enable, depth write enable, depth func (`GEQUAL`), stencil test enable (`0`), rasterizer discard (`0`), primitive topology, vertex/index count, instance count, and `0x64f` viewport clip control.

---

## 4. Expected Trace Size & Termination Conditions

- **Expected Trace Size**: `< 2 MiB` total (a few KB of JSONL + `<= 8` deduplicated raw Maxwell shader blobs of ~2–16 KiB each).
- **Hard Termination Conditions (stop automatically)**:
  1. Immediately after capturing **`4` distinct primary-filter draws** (or `4` draws matching `206f0c6f284f21e1` code signature) AND up to **`2` secondary-filter draws**; OR
  2. After `120` seconds of gameplay/menu progression past the title screen (matching the `~frame 450–600` window in `195234`/`195317`/`195435`); OR
  3. Immediately on NSO Build ID mismatch (hard fail-fast).

---

## 5. Success and Failure Criteria (Decision Gate)

| Outcome | Required Proof | Resulting Architectural Path |
|---|---|---|
| **PASS — `DISABLED`** | Matched `206f0c6f284f21e1` draw has verified `EXPLICIT_WRITE` (or documented NVN init sequence) setting `reg_0x544 & 0x01 == 0` across all observed occurrences (and no consumer reads `ClipDistance`). | Opens design review for a **state-gated, proven-inactive** ClipDistance omission variant (strictly keyed on verified disabled mask, never global/unconditional). |
| **PASS — `ENABLED + CLIP`** | Matched draw has verified `reg_0x544 & 0x01 == 1` and `(reg_0x650 & 0x01) == 0` (`CLIP`), plus late-depth single-sample non-early-test state matching `195234.log`. | Opens bounded IC-G19 design review for **varying + discard-first FS emulation (`E`)** strictly gated to proven late-depth single-sample `CLIP` draws without `EarlyFragmentTests` or prior side effects — with secondary pipeline audited separately. |
| **PASS — `ENABLED + CULL`** | Matched draw has verified `reg_0x544 & 0x01 == 1` and `(reg_0x650 & 0x01) == 1` (`CULL`). | **Rules out fragment-discard (`E`)** for this draw class (proven in IC-G18V `P_CULL_late`/`F_CULL_late` to diverge on mixed-sign triangles); requires primitive-level culling (e.g., GS or pre-rasterization culling) investigation instead. |
| **FAIL / INCONCLUSIVE** | NSO Build ID mismatch, uncorrelatable shader bytes, `EMULATOR_ZERO_DEFAULT` without guest write provenance, or draw not reached before timeout. | Keep **IC-G19 LOCKED**; report exact missing link without guessing register defaults. |
