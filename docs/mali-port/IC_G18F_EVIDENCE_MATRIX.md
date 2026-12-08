# IC-G18F evidence matrix

| Evidence | Base v1.00 supporting run | Update v1.80 Android target run | Assessment |
|---|---|---|---|
| Title build | Linux archive recorded Base main Build ID `DEA2B303DC03F527515DCD068FE205EE`. | All four NSO Build IDs match the `917504` reference. | Update identity verified in the instrumented Android session. |
| Capture scope | 7,372 splash/UI draws, no VS-only D24S8 draws or nonzero SPH clip mask. | 446,400 draw ordinals at the last summary, 13 captured draw records. | The Base trace validates the hook. The Android trace supplies the target evidence. |
| Primary shader and draw | The splash vertex shader appears in both captures with identical bytes. | Draw 17541 matches 688 bytes of the NUP-derived `206f0c6f284f21e1` shader from the SPH through the captured terminal branch. | Primary shader identity verified by bytes and independent HLE key reconstruction. |
| Secondary shader pair | No target pair captured. | Draw 17940 matches both `7ae2d605ff360404` and `d64c6e2e7d9f058c`. | One target secondary pair verified. Three more candidates use a different pair. |
| Clip distance output | Splash VS SPH mask zero. | Primary SPH mask `0x01`. Direct `AST` to `0x2c0` at SPH-relative offset `0x298`. Runtime value computed using slot 3, vector 122. | Actual plane-0 output and its arithmetic verified. Coefficients and sampled vertex signs remain unknown. |
| `0x544` enable | `0xFF`, one `SINK_TRACK` write. | Both target draws record `0xFF` with the same ordered guest write, sequence 1. | Plane 0 is enabled in the correlated state. SPH mask and register intersection are `0x01`. |
| `0x650` operation | Zero with empty write history during splash. | Zero on both targets, with zero captured writes and empty history. | CLIP encoding observed in Eden. Explicit guest programming or independently documented initialization still required by the original acceptance gate. |
| Context and draw signature | Splash/UI only. | Channel generation 1, `object_id=0`, same depth address, D24S8/1×, GEQUAL and depth writes, stencil off, zero colors. | Attachment and depth/stencil signature verified. Class binding, subchannel, frame index and primitive details unresolved. |
| Capture bounds | Preserved separate 150-second Linux instrumentation run. | Scope stopped by ADB at 20:58:07 +07:00. Trace payload 54,678 bytes. | Size budget satisfied. One exact primary and one exact secondary record fall short of the original count. |
| IC-G19 | Locked. | Locked. | Exact shader and enable mask evidence are available. Guest operation provenance and occurrence criteria remain open. |

The v1.00 Linux archive is supporting evidence. The Android result and the two shader identities above come from the verified `917504` runtime. [Linux checkpoint](IC_G18F_LINUX_CHECKPOINT.md) · [Android capture](IC_G18F_ANDROID_CAPTURE_REPORT.md) · [Original proposal](IC_G18F_GUEST_CAPTURE_PROPOSAL.md)

## Autonomous closure against the original gate

| Original criterion | Verdict | Closure evidence |
|---|---|---|
| Exact title and all four NSO Build IDs | PASS | Instrumented ARM64 Android session matched `917504` and all four IDs. The runtime log selected NCE with Fastmem. |
| Exact primary shader and guest instruction | PASS | Four distinct draw ordinals matched the byte-correlated `206f0c6f284f21e1` SPH and code through the terminal branch. `AST` to `0x2c0` remains verified. |
| Secondary pipeline separately identified | PASS | Two additional draw ordinals matched both recorded target stages. |
| Primary draw state and context | PASS | Class `0xB197`, subchannel 0, channel 1 generation 1, one observed bind, presentation ordinal 680, indexed triangles, captured element counts, D24S8, one sample, GEQUAL writes, zero colors and stencil disabled. |
| Extended draw and write provenance | BLOCKED | Depth target address and ordered register values were recorded. Target dimensions/layers, exact sink DMA packet cursor, guest frame ordinal and context restoration after a second bind were not measured. |
| Bounded capture with no shader duplication by occurrence | PASS | Four primary records plus two secondary records, three unique shader blobs, 8,835 trace bytes. The monitor force-stopped the isolated app at completion. |
| Authoritative effective `0x544` | PASS | Guest write `0xFF` in the observed channel. Plane-0 SPH intersection `0x01`. The sink packet cursor remains unknown. |
| Authoritative guest operation at `0x650` | BLOCKED | Eden live and shadow register values start at zero and remain zero. Zero writes and no restore observed. The public method header defines the encoding and supplies no reset evidence. |
| DISABLED disposition | FAIL | The captured guest write explicitly enables plane 0. |
| ENABLED + CLIP disposition | BLOCKED | Observed Eden value has CLIP encoding. Original strict provenance criterion remains unresolved. |
| ENABLED + CULL disposition | FAIL | The captured operation word never had plane 0 set to CULL. This finding concerns the Eden observation. |
| Late depth, early tests, and side-effect equivalence | BLOCKED | Guest mandated and opportunistic early-Z words are zero. Primary has no FS. Secondary has two guest discard instructions. Physical Mali ordering and per-draw production equivalence were not measured. |
| Runtime coefficients and vertex signs, where feasible | PASS for coefficients, BLOCKED for measured signs | Primary constant buffer 3 vector 122 was `(+0,+0,+0,-0)` in four records. For finite operands the traced formula returns zero. No measured per-vertex outputs were acquired. |

The closure decision remains **BLOCKED** under the original failure rule for emulator-default operation without guest provenance. IC-G19 remains locked pending Technical Lead review. [Closure report](IC_G18F_CLOSURE_REPORT.md) · [Automation report](IC_G18F_AUTOMATION_REPORT.md)
