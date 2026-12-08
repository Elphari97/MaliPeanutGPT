# IC-G16 — Guest Clip State Recovery

**Offline VS/FS validation passed. Guest clipping state remains UNKNOWN (decision D).** The runtime provenance audit found no native Maxwell command stream or equivalent clipping state at the Android replay boundary. The diagnostic APK gate therefore remains closed. No application or device run occurred in IC-G16.

## SPIR-V recovery

The source module is the archived stock VS for `206f0c6f284f21e1`. The previous assembler invocation used `--target-env vulkan1.3`, which produced a SPIR-V 1.6 module from assembly derived from SPIR-V 1.3. The original entry-point interface listed Input and Output variables. From SPIR-V 1.4, `OpEntryPoint` must also list referenced globals in other storage classes, so the 1.6 module failed with Uniform `%19` (`%vp_c3`) missing. The retained IC-G15 validator log reports `error: line 109: Interface variable id <19> is used by entry point 'main' id <34>, but is not listed as an interface`. Assembling the **same** text with `--target-env spv1.3` and validating against Vulkan 1.3 passed. A word-by-word comparison proved that only word 1, the SPIR-V version, differs from the failed binary. No uniform, descriptor, interface operand, or shader calculation changed to recover validation. [Khronos `OpEntryPoint` rules](https://registry.khronos.org/SPIR-V/specs/unified1/SPIRV.html#OpEntryPoint) · [IC-G15 failure](IC_G15_CLIPPING_EMULATION_REPORT.md#prototype-and-validation-stop)

| Binary | SPIR-V header | Bytes | SHA-256 | `spirv-val --target-env vulkan1.3` |
|---|---|---:|---|---|
| Original VS | `0x00010300` (1.3) | 6692 | `220901541DE62A6F0654088EAB99B76A969260AF5D2967F4B744083A9F8D83BF` | PASS |
| IC-G15 failed transformed VS, retained separately | `0x00010600` (1.6) | 6788 | `4F0247ACA6770A0C538B7AE5A891E218F385978996E284FB314F459CBB5F9363` | Historical FAIL |
| Recovered VS and all regenerated mask-fixture VS modules | `0x00010300` (1.3) | 6788 | `817D7DF3CFE722043AD67D561237AA8E7C2CF0C196F38FD719F257A4C284F2EE` | PASS |
| FS mask `0x01`, plane 0 | `0x00010300` (1.3) | 316 | `D66458B6E6E31374858A9CC2145B1E0C3D2165EB622BF1C4483846D922E9C704` | PASS |
| FS mask `0x00`, all disabled | `0x00010300` (1.3) | 140 | `42712F30C7EE0475570866B36CB2E9A5405E34975422013FC6CB5347AA3C3EDB` | PASS |
| FS mask `0x85`, planes 0, 2 and 7 | `0x00010300` (1.3) | 532 | `E2539A2FD7B1F7C9AC14653ABE1468317306F636AB0B378DCDFEA69B25127FD6` | PASS |

Original disassembly preserves `OpStore %362 %359` at original word 1621. The recovered VS disassembly shows the same `%359 = OpFAdd %4 %345 %358`, followed by `OpStore %12 %359`. `%12` is a scalar FP32 Output at location 17, component 0. The prototype retains all nine stores, redirecting them into eight varying scalars. Original stage outputs occupy locations 0–16. The added varying slots are 17–18, components 0–3, so the highest component index is 75 and fits the logged 128-component vertex/fragment limits. Static interface checks on disassembled binaries verify entry membership, location/component identity, FP32 input/output storage, default smooth interpolation and the live `%359` store in each VS. The plane-0 FS loads the matching input and uses ordered `< 0.0` plus `OpKill`. It emits no colors, writes no `FragDepth`, and declares no `EarlyFragmentTests`. Surviving fragments are intended to use fixed-function depth testing and writes. Actual coverage and depth equality on a device remain unmeasured. [IC-G15 depth-write evidence](IC_G15_CLIPPING_EMULATION_REPORT.md#controlled-ic-g14-results) · [Vulkan fragment operations](https://docs.vulkan.org/spec/latest/chapters/fragops.html)

### Reproduction and test results

Android NDK `28.2.13676358`, `shader-tools/windows-x86_64`. These are the successful recovery commands from the repository root. `spirv-val` returned exit `0` with empty diagnostic output for the original and recovered VS. The fixture log records exact assembler, validator and disassembler arguments for each generated VS/FS and the PASS output.

```powershell
$ndk = "$env:LOCALAPPDATA/Android/Sdk/ndk/28.2.13676358/shader-tools/windows-x86_64"
$src = '.mali-dev/diagnostics/ic-g6/stock-r49p1/206f0c6f284f21e1_v0_6692.spv'
$out = '.mali-dev/diagnostics/ic-g16'
& "$ndk/spirv-val.exe" --target-env vulkan1.3 $src
& "$ndk/spirv-dis.exe" --raw-id $src -o "$out/original.spvasm"
& "$ndk/spirv-as.exe" --target-env spv1.3 --preserve-numeric-ids '.mali-dev/diagnostics/ic-g15/plane0.vs.spvasm' -o "$out/plane0.recovered.vs.spv"
& "$ndk/spirv-val.exe" --target-env vulkan1.3 "$out/plane0.recovered.vs.spv"
& "$ndk/spirv-dis.exe" --raw-id "$out/plane0.recovered.vs.spv" -o "$out/plane0.recovered.vs.dis.spvasm"
python -B dm/tools/diagnostics/test_ic_g15_clip.py $ndk $src $out
```

The fixture runner returned exit `0`. Tested plane-0, disabled and multiple masks, assembled stage interfaces, occupied-location relocation and bounded allocation failure, direct in-bounds access chains, and rejection of pointer escapes, dynamic indices, unsupported memory operands, existing fragment shaders, CULL, stencil, MSAA and early tests. The CPU sign oracle passed positive, negative, zero (including negative zero), disabled, multi-plane and mixed-sign/perspective cases. CPU interpolation and static validation do not measure geometric clipping, per-sample coverage, early depth/stencil effects, or rasterization behavior. Artifacts and command logs are in `.mali-dev/diagnostics/ic-g16/`. `vertex-validation.log` includes the successful recovery commands, `offline-tests.log` records the fixture run, and `binary-comparison.log` records the single changed header word.

## Register definitions and provenance

| Guest method | Verified encoding | Unknown at the target draw |
|---|---|---|
| `SET_USER_CLIP_ENABLE` | B197 and C797 byte address `0x1510`, DWORD method `0x544`. Plane `i` enable is bit `i` for `i=0..7`. Mask `raw & 0xff`. | Actual class/subchannel, channel/context generation, last write or verified initial/restored word. |
| `SET_USER_CLIP_OP` | B197 and C797 byte address `0x1940`, DWORD method `0x650`. Operation uses bit `4*i` for plane `i` (positions 0, 4, 8, 12, 16, 20, 24, 28). `0` selects CLIP, `1` selects CULL. Plane 0 uses bit 0. | Last write or verified initial/restored word. The operation word alone would leave enablement unknown. |

The headers define field encodings. No reset value for the title's actual graphics context was established. The local stock and Faux123 `[clip-diag]` records explicitly report `guest_channel=unknown`, `clip_enable=unknown`, `clip_op=unknown`, `plane0_enable=unknown` and `plane0_op=unknown`. Evidence for both methods is based on class headers, with no assumption that either is the title's bound class. [B197 enable](https://raw.githubusercontent.com/NVIDIA/open-gpu-doc/master/classes/3d/clb197.h#L2365) · [B197 operation](https://raw.githubusercontent.com/NVIDIA/open-gpu-doc/master/classes/3d/clb197.h#L3010) · [C797 enable](https://raw.githubusercontent.com/NVIDIA/open-gpu-doc/master/classes/3d/clc797.h#L2748) · [C797 operation](https://raw.githubusercontent.com/NVIDIA/open-gpu-doc/master/classes/3d/clc797.h#L3397)

**Implementation classification C, unimplemented at the observed HLE boundary.** The methods are not observed entering a decoder and then being discarded. The following audit establishes the missing producer rather than a missing switch case in the Vulkan replay:

| Boundary | Source and finding |
|---|---|
| SDK graphics dispatch | [`hle_nvn.c:nvn_lookup` and `h_nvnBootstrapLoader`](../../dm/gfx/nvn/hle_nvn.c#L106) replace the SDK NVN driver with host thunks. [`nvnCommandBufferBeginRecording` / `EndRecording`](../../dm/gfx/nvn/hle_nvn.c#L1530) produce handles to HLE records. [`nvnCommandBufferBindProgram`](../../dm/gfx/nvn/hle_nvn.c#L1678) records program and stage mask. The [record enum](../../dm/gfx/nvn/nvn_obj.h#L107) contains neither register, a corresponding write record, nor a native method packet. The audited shader metadata supplies distance export usage, not rasterizer state. |
| Alternate native submission | [`hle_nvdrv.c:h_nvos_Open` and `h_nvos_Ioctl*`](../../dm/host/hle_nvdrv.c#L8) reject the device-open and ioctl path. No alternate graphics-channel submit source or native Maxwell packet decoder was located in the graphics/host paths. The vendored Ryujinx code used here supplies shader translation rather than a running guest GPU command processor. |
| Capture and submission | [`hle_nvn.c:nvnQueueSubmitCommands`](../../dm/gfx/nvn/hle_nvn.c#L1957) increments the host NVN queue submission counter and hands the HLE handles to replay. [`nvn_capture.inc:nvn_cap_submit`](../../dm/gfx/nvn/nvn_capture.inc#L422) captures at that same boundary. [`cap_seg_write`](../../dm/gfx/nvn/nvn_capture.inc#L187) walks `op_hdr` and relocates HLE payloads. Enabling `DM_NVN_CAPTURE` here would produce the same class of HLE records, not register write provenance. |
| Ownership and reset | [`hle_nvn.c:nvnQueueInitialize` / `Finalize`](../../dm/gfx/nvn/hle_nvn.c#L1325) establish and forget a logical queue serial. [`vka_rp_queue_activate` / `forget`](../../dm/gfx/vk_android/vka_exec.c#L176) preserve/restore the host `qstate` across submissions or initialize a new host queue state. [`vka_worker.c` worker replay](../../dm/gfx/vk_android/vka_worker.c#L187) activates the same queue serial before replay/resume. None associates that serial with a native graphics channel, subchannel binding, or native context reset. A zeroed `qstate` cannot establish a reset-derived plane value. |
| Replay and pre-create diagnostic | [`vka_exec.c:exec`](../../dm/gfx/vk_android/vka_exec.c#L2513) reads the HLE `op_hdr`, applies `vka_state_op`, tracks `OP_JUMP` and nested `OP_CALL`, and resumes the HLE handle and return stack around waits. [`vka_clip_diag_replay`](../../dm/gfx/vk_android/vka_exec.c#L166) supplies host frame and queue. [`vka_draw.c:draw_body`](../../dm/gfx/vk_android/vka_draw.c#L3674) emits up to 32 matched draw snapshots before pipeline lookup. [`vka_pso.c:clip_diag_pipeline`](../../dm/gfx/vk_android/vka_pso.c#L659) records the actual driver call separately. The existing log supplies shader pair, depth target state, stencil and rasterizer discard. It cannot produce native register words, last-write command sequence, or native channel IDs. |

## Diagnostic gate and next evidence

No runtime instrumentation was added in IC-G16. Extending the current log with host-only counters could label a submission, but would leave both native registers and their ownership unknown. Creating synthetic default or write events would make the diagnostic misleading. Context isolation/initialization/restore test cases for native replay are therefore deferred. The only changed executable source is the standalone Python fixture runner. The renderer, diagnostic-off path, module selection, pipeline keys, synchronization and feature negotiation received no changes. `git diff --check` passed. No APK was built, installed or inspected for this milestone. The package, signing certificate, profile set, data and caches were left untouched. No commit or tag was made.

The next input is a bounded capture from a reference execution path that actually runs or decodes the native NVN graphics stream. Capture final register state for the original VS before draw, and the secondary VS/FS independently if reached. Attach the observed class/subchannel and channel/context generation to each raw word. Include the last ordered write with method payload and submission/packet cursor, or the verified reset or context restore that supplies it. Establish the native shader or code mapping, draw order and depth state that correlate the reference draw to the target. Only a known disabled plane, or a known enable paired with a known operation, can advance its corresponding gate. Depth/coverage testing for CLIP remains a separate requirement. An enabled CULL operation would require primitive-level evidence and a different approach.

## Conditional device instructions

**Chỉ chạy kế hoạch dưới đây khi có nguồn ghi phương thức Maxwell hoặc trạng thái native đã xác minh.** Bản `0.21-icg16-diagnostic` chưa được build. Giữ bản game 1.80, cùng save và đường đi, handheld, độ phân giải 0.75×, ASTC bật, GPU BCn bật, BCn alias bật, RAM Saver tắt, FG tắt và SR tắt. Giữ nguyên dữ liệu và shader cache. Không bật phần emulation thử nghiệm.

```text
DM_VK_MALI_STAGING=1
DM_VK_MALI_TEX_OUTPUT=1
DM_VK_CS_LANE=0
DM_VK_PSO_ASYNC=0
DM_VK_PREWARM=0
DM_VK_ENC=0
DM_VK_WORKER=0
DM_VK_BREADCRUMB=1
DM_VK_PCACHE=0
DM_VK_PCACHE_NULL=1
DM_VK_VS_NOPAD=0
DM_VK_PSO_NO_FEEDBACK=0
DM_VK_VIN_DYN=1
DM_VK_VS_NOCLIP=0
DM_VK_CLIP_DIAG=1
```

Lượt **A** dùng ARM stock r49p1 và bỏ override `DM_VK_GPL`. Crash gốc có thể lặp lại. Log register phải có trước lần tạo pipeline của VS mục tiêu. Lượt **B** dùng Faux123 v1.1.9 với cùng cấu hình, chỉ đổi driver và thêm `DM_VK_GPL=0`. Khởi động lại tiến trình khi đổi driver/GPL và xác nhận `gpl_initial_active=0` cùng `path=full` cho đúng cặp shader. Log của hai lượt cần ghi nguồn của từng giá trị register, cùng draw và pipeline liên quan. Nếu vẫn `UNKNOWN`, dừng ở gate D.
