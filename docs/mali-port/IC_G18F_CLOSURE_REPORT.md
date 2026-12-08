# IC-G18F closure report

**BLOCKED on authoritative guest `0x650` provenance. IC-G19 remains locked pending Technical Lead review.** The autonomous Android run verified all four v1.80 NSO Build IDs, four independent primary draws and two secondary draws. Every captured `0x650` value comes from Eden's zero initialization in the observed channel. The run established the emulator's state and its origin.

## New evidence

The verified incremental build reused Gemini's `6n282o5m` Ninja cache. The package retained `dev.eden.icg18f.research`, the same signer and UID, and its three isolated provider authorities. The installed APK SHA-256 was `f96ea980e5f895fce1b4d2e17a84b3caad2e463d9752a25599c8d4fb5e4e525e`. ADB opened the app, found Demon Slayer in the Android view hierarchy, tapped inside its measured bounds, verified the four NSO IDs, and stopped only the research app on the 4+2 threshold. The target draws appeared during automatic progression from launch. [Session](../../.mali-dev/diagnostics/ic-g18f/closure-20261206-215433-281016/session.json) · [Install](../../.mali-dev/diagnostics/ic-g18f/closure-20261206-215433-281016/install.json)

| Draws | Verified HLE keys | Indexed element counts |
|---|---|---|
| 5969–5972 | `206f0c6f284f21e1` | 225, 198, 318, 318 |
| 6368–6369 | `7ae2d605ff360404` / `d64c6e2e7d9f058c` | 1224, 6 |

All six draws occurred after 680 renderer frame-end notifications, on channel ID 1, engine generation 1, subchannel 0, guest-bound class `0xB197`. The renderer bind count was 1. Each draw was an indexed triangle list with one instance, zero color attachments, D24S8, one sample, GEQUAL depth test and writes, stencil disabled, and rasterization enabled. Guest viewport clip control was `0x181d`. Each shader blob matched the earlier NUP-correlated SPH and instruction bytes independently. The six JSONL records share three deduplicated blobs. The trace directory totals 8,835 bytes. The earlier 24-file manifest and the new 15-file manifest independently verified. [Trace](../../.mali-dev/diagnostics/ic-g18f/closure-20261206-215433-281016/ic_g18f_closure_trace/trace.jsonl) · [SHA-256 manifest](../../.mali-dev/diagnostics/ic-g18f/closure-20261206-215433-281016/sha256-manifest.json)

## Initialization, binding and restore audit

In the pinned Eden tree, `ChannelState::Init` constructs a fresh payload containing `Maxwell3D`, which zeroes the register block in `InitializeRegisterDefaults` and copies it into shadow RAM after applying named defaults. The initializer leaves `user_clip_op` at zero. Eden installs a default engine binding for subchannel 0. The trace separately observes the guest `Puller::ProcessBindMethod` class value, which was `0xB197`. `GPU::BindChannel` selects the existing channel and binds it into the renderer. The register block stays in that channel's payload. The observed count of one provides no example of restoration after a second context bind.

Both the deferred sink and direct method paths apply the current shadow mode. Track and TrackWithFilter write the incoming payload to shadow and live registers. Replay copies the selected shadow value to the live register when its method is processed. The capture records initial live zero, initial shadow zero, current shadow zero, live zero and zero tracked methods for `0x650`; the draw-time mode is TrackWithFilter. All six rows carry the single ordered `0x544` guest write `raw=effective=0xFF`, `SINK_TRACK`, sequence 1. The existing sink trace gives DMA field zero, so it does not identify the exact packet cursor for that write.

NVIDIA's Maxwell B class header specifies the method at byte offset `0x1940` and the CLIP/CULL encoding for every plane. The checked class header supplies no reset value for that method. Nouveau's GM20B source loads separate context and method initialization data. Its driver path cannot establish which initialization the target guest and original console context applied. No native guest write or independent reset/restore observation for the exact context was acquired. Further repetitions of the same Eden initialization would only reobserve that implementation. [NVIDIA Maxwell B class header](https://github.com/NVIDIA/open-gpu-doc/blob/master/classes/3d/clb197.h#L3010) · [Nouveau GM20B initialization](https://github.com/torvalds/linux/blob/master/drivers/gpu/drm/nouveau/nvkm/engine/gr/gm20b.c)

## Clip arithmetic and fragment ordering

All four primary draws capture slot 3 vector 122 bits `00000000 00000000 00000000 80000000`, decoded as `(+0,+0,+0,-0)`. The verified VS instruction sequence is FMUL, FFMA, FFMA, FADD followed by `AST a[0x2c0]` at SPH-relative `0x298`. For finite source operands this coefficient vector yields zero and the ordered negative test is false. Individual vertex results were not sampled. Nonfinite source operands and runtime states beyond the four recorded draws remain unverified.

Both guest early-Z registers were zero on all six draws. Eden's Vulkan pipeline copies the mandated early-Z bit into the SPIR-V fragment execution-mode decision, so these records establish no guest request for forced `EarlyFragmentTests`. They do not measure when the Mali implementation physically tests or writes depth. The primary has no guest FS. An opcode audit of the three exact captured streams found attribute stores in the VS stages and no storage-store or atomic instructions. The secondary FS contains two `KIL` instructions. Its fragment behavior needs separate handling in any equivalence assessment. The original stock HLE pipeline crashed before drawing and the prior synthetic tests provide ordering controls. [Original device comparison](IC_G18V_INDEPENDENT_VERIFICATION_REPORT.md) · [Prior shader correlation](IC_G18F_ANDROID_CAPTURE_REPORT.md)

## Gate verdict

The offline validator independently rechecked the earlier and closure archives and decoded the shader opcode and coefficient tables. [Machine-readable audit](../../.mali-dev/diagnostics/ic-g18f/closure-validation.json) · [Audit SHA-256](../../.mali-dev/diagnostics/ic-g18f/closure-validation.sha256.json)

Exact build, shader identity, occurrence count, draw signature, effective plane mask, and byte budget pass. The disabled branch fails because plane 0 was enabled. The enabled-plus-CLIP branch is blocked by default-only operation provenance. An enabled-plus-CULL observation is absent. The evidence matrix records the limits of the early-test, coefficient and context measurements individually. No production implementation decision follows from the zero coefficient vector or from Eden's default operation. [Evidence matrix](IC_G18F_EVIDENCE_MATRIX.md) · [Original criteria](IC_G18F_GUEST_CAPTURE_PROPOSAL.md)
