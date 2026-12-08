# IC-G18F Android capture report

**Target shader identity and emulator draw state verified. The IC-G18F acceptance gate remains incomplete.** The Android trace ties primary shader `206f0c6f284f21e1` to draw 17541 and secondary pair `7ae2d605ff360404` / `d64c6e2e7d9f058c` to draw 17940. Both draws show guest-written `0x544=0xFF` and effective emulator `0x650=0x0` with no recorded guest write. [Evidence matrix](IC_G18F_EVIDENCE_MATRIX.md)

## Device session

The Project Owner prepared the separate research app and navigated the game on a Xiaomi 15T Pro. Eden reported firmware 22.5.0, the stock Vulkan driver 49.1.0, Handheld mode, 4 GiB memory layout, Vulkan at 1×, Low GPU accuracy, asynchronous GPU emulation, CPU backend `Nce`, and Fastmem enabled. The session log has no NCE fallback warning. The title load and four matching NSO Build IDs verify execution of Update v1.80 (`917504`), even though the loader prints internal RomFS and ExeFS version strings in a different format. [Eden runtime log](../../.mali-dev/diagnostics/ic-g18f/android-20261206-205608-193/eden_log.txt)

| NSO | Verified Build ID |
|---|---|
| `rtld` | `1C6DAA47389CB7915F054CBE9750A98EF821A78C` |
| `main` | `DADF52C97D951FBCC95F1A7468A7FD3E` |
| `subsdk0` | `7C1A58CAC01C4AA3935C6243F69CF0D39B351C44` |
| `sdk` | `835C229763CE5C1816A70F875BD70CCD94A85041` |

The host monitor counted its 120-second cap from an earlier configuration log at 20:56:08 +07:00. The actual emulation view started at 20:56:42 device time, and Android recorded the ADB force-stop at 20:58:07, about 86 seconds later. The early trigger reduced the gameplay window. The monitor's start condition was corrected after capture to use the emulation-view startup or loader markers. ADB recovered the logs and trace after the stop. Android's kill event attributes the exit to the scoped force-stop. The runtime log also records a PageTable assertion and geometry-stream shader errors earlier in the run. Logging and draw collection continued. [Logcat](../../.mali-dev/diagnostics/ic-g18f/android-20261206-205608-193/logcat.txt) · [Android activity events](../../.mali-dev/diagnostics/ic-g18f/android-20261206-205608-193/activity-events.txt)

The trace directory totals 54,678 bytes, including 13 JSONL draw records, a summary and 17 deduplicated VS/FS blobs. The trace implementation exceeded the proposal's estimate of eight blobs while staying below its 2 MiB byte budget. The last summary sampled 446,400 draw ordinals and 175,982 VS-only depth/stencil draws. The JSONL contains one primary and four secondary candidates. All 13 rows passed independent FNV-1a, length and VS SPH mask checks against their referenced blobs. [Trace JSONL](../../.mali-dev/diagnostics/ic-g18f/android-20261206-205608-193/ic_g18f_trace/trace.jsonl) · [Trace summary](../../.mali-dev/diagnostics/ic-g18f/android-20261206-205608-193/ic_g18f_trace/summary.json)

## Shader identity and instruction provenance

The comparison opened the owner's NUP read-only and decoded the three shader-map entries from their IoStore material chunks in memory. For each entry it recomputed the HLE SHA-256 key over the NVN control prefix and complete code area. It then removed the 48-byte NVN code-area prefix and compared the entire captured SPH and instruction span byte-for-byte. The three corresponding Base records also match the recorded shader bytes, so the runtime NSO IDs establish which title update was executing. [Shader map](../../dm/games/0100AD80208A8000/shader_map.tsv) · [Correlation output](../../.mali-dev/diagnostics/ic-g18f/android-20261206-205608-193/shader-correlation.json)

| HLE shader key | Captured blob identifier | Exact matching bytes |
|---|---|---:|
| `206f0c6f284f21e1` | `vs_f2e883d29da423d7` | 688 |
| `7ae2d605ff360404` | `vs_94b841b102fa44d0` | 1,640 |
| `d64c6e2e7d9f058c` | `fs_36e981492538a107` | 1,040 |

In the primary VS, the 80-byte SPH declares plane 0 at byte `0x48`. Maxwell word `0xeff07f802c07ff00` at offset `0x298` relative to the SPH is the direct `AST a[0x2c0], R0` for `ClipDistance[0]`. The value comes from an FMUL, two FFMAs, and an FADD using constant-buffer slot 3 at offsets `0x7a0` through `0x7ac`. This agrees with the arithmetic and uniform vector 122 in the original HLE SPIR-V. The trace did not capture the runtime coefficients or per-vertex distance signs. [Raw primary VS](../../.mali-dev/diagnostics/ic-g18f/android-20261206-205608-193/ic_g18f_trace/vs_f2e883d29da423d7.bin) · [HLE disassembly](../../.mali-dev/diagnostics/ic-g6/stock-r49p1/206f0c6f284f21e1_v0_6692.spvasm)

## Effective Maxwell state and acceptance gate

Both correlated draws were direct indexed, one instance, no color attachments, D24S8, one sample, GEQUAL with depth test and writes enabled, stencil disabled, rasterization enabled and viewport clip word `0x181d`. Draw 17541 has VS only. Draw 17940 has the target VS and FS. Both share local channel generation 1 and the same depth target address. The trace's `object_id=0` does not establish the bound class or subchannel. Frame number, actual topology and element counts also remain unverified.

For both draws, the ordered enable history contains one record at sequence 1. Its raw and effective values are `0xFF`, DMA field 0, provenance `SINK_TRACK`, macro flag 0. All eight planes are enabled in the register, while the VS declares only plane 0, so the effective intersection is `0x01`. The operation word is `0x00000000`, which decodes to CLIP in the observed Eden register snapshot. Its write count is zero and its history is empty. This establishes a zero/default observation in Eden. It provides no guest write or independent initialization evidence to authorize a production CLIP decision under the original proposal.

The run produced one independently identified primary record and one independently identified secondary record. The other three secondary candidates do not match the target pair. Shader/state deduplication prevents the trace from counting repeat draws with the same shader and register values as separate primary records. The original occurrence and guest register provenance criteria remain open. **IC-G19 remains locked.** [Original acceptance criteria](IC_G18F_GUEST_CAPTURE_PROPOSAL.md) · [Handover report](IC_G18F_ANDROID_HANDOVER_REPORT.md)

The local evidence archive contains 24 verified file sizes and SHA-256 hashes. The repository documentation suite passed 9 of 11 checks. The two failures concern the existing contributors anchor and the generated game-patches index. The links in all three IC-G18F reports resolved in a separate local check. [Evidence hashes](../../.mali-dev/diagnostics/ic-g18f/android-20261206-205608-193/sha256-manifest.json)
