# IC-G18D — Guest reference acquisition

**Acquisition BLOCKED.** The local NUP contains the exact title update and matching NSO build identities. The checked local resources supply neither an exact-build native command capture nor a reference setup verified to run this input and capture effective Maxwell state at the target draw. The go/no-go check stopped before launching a reference executable. No new trace was acquired. Guest enable mask, plane-0 enable, per-plane CLIP/CULL operation and guest instruction provenance remain **UNKNOWN**.

## Verified input and local reference inventory

The repository NUP reader confirmed base title `0100AD80208A8000`, update `0100AD80208A8800` at `917504` (1.80), and the following NSO Build IDs by reading the first `0x60` bytes of each update module in place. Each matches the profile prefix and stock HLE capture `195234` lines 94–98. The SHA-256 values in the machine-readable inventory cover the 96-byte headers. No title content was extracted or exported. SDK 16.2.3 and HLE NVN 55.15 are directly logged at lines 178 and 327. [Profile](../../dm/games/0100AD80208A8000/game.tsv#L10) · [HLE build record](../../.mali-dev/diagnostics/ic-g15/0100AD80208A8000-20261205-195234.log#L94) · [Header hashes and inventory](../../.mali-dev/diagnostics/ic-g18d/inventory.log)

| Module | NSO Build ID |
|---|---|
| `main` | `dadf52c97d951fbcc95f1a7468a7fd3e00000000000000000000000000000000` |
| `subsdk0` | `7c1a58cac01c4aa3935c6243f69cf0d39b351c44000000000000000000000000` |
| `sdk` | `835c229763ce5c1816a70f875bd70ccd94a85041000000000000000000000000` |

- **Local Eden archive.** The existing `Eden-Windows-v0.2.1-amd64-clang-pgo.zip` contains `eden.exe` and `eden-cli.exe`. Its SHA-256 `6c1b53ce325170a026cc0f87098380027dc6170d94ba95f913aab7596fd097cb` matches the G17 specimen. G17 tied the archived decoder source to revision `58c1e20ee58efa3900ba616207d460886214480b`. The stock archive has no established register-history export for this target. Its audited loader accepts other title formats and has no verified route for the NUP's loose RomFS and update/add-on semantics. The stock executables were left in the archive. [G17 native reference feasibility](IC_G17_HLE_CLIP_PROVENANCE_REPORT.md#native-reference-feasibility)
- **Alternatives already on disk.** A bounded filename/type inventory covered the existing download/game folders, the local dump folder, installed-program location, and Eden data directory. It found the same NUP and Eden archive, with no candidate exact-title emulator-ready image, separate trace-capable build, or matching native capture in those locations. Common emulator executables were absent from `PATH`. The G17 archive contains individual decoder source snapshots. Those files provide a future hook location, with no complete local reference checkout or executable trace output established by the inventory. [Inventory scope and checks](../../.mali-dev/diagnostics/ic-g18d/inventory.py)

## Target and decision register

The recorded HLE target is capture `195234`, lines 832–846, frame 503, diagnostic draw 1, replay queue 1, VS `206f0c6f284f21e1`, no FS or color, D24S8, single sample, GEQUAL with depth writes and stencil off. The original 6692-byte host SPIR-V retains SHA-256 `220901541de62a6f0654088eab99b76a969260af5d2967f4b744083a9f8d83bf`. `vs_engine.bin` entry 42 and its WorldGridMaterial association are correlation leads. The host shader digest and replay queue are distinct from a native shader digest and GPU channel. [Target capture](../../.mali-dev/diagnostics/ic-g15/0100AD80208A8000-20261205-195234.log#L832) · [Shader map](../../dm/games/0100AD80208A8000/shader_map.tsv#L235)

| Evidence gate | Decision | Evidence or missing record |
|---|---|---|
| Exact-build identity | **VERIFIED** for the local input and HLE capture | NUP update record, three NSO headers, `195234` lines 94–98. No reference execution occurred. |
| Native target-draw correlation | **BLOCKED** | No native draw record with stage bytes or a verified control/code mapping and matching topology/index/count, target view, depth/stencil state and adjacent events. |
| Class, channel and context history | **UNKNOWN** | No native class/subchannel binding, channel generation, packet order, context reset/restore or macro history. |
| Effective enable word and plane-0 enable | **UNKNOWN** | No draw-correlated effective `SET_USER_CLIP_ENABLE` at byte `0x1510` / word `0x544`. Every plane's enable value is unknown. |
| Operation of each enabled plane | **UNKNOWN** | No effective `SET_USER_CLIP_OP` at byte `0x1940` / word `0x650` for a verified native class and context. No per-plane CLIP, CULL or DISABLED conclusion. |
| Guest opcode provenance | **UNKNOWN** | The host output at word 1621 is established by IC-G18C. Exact guest code bytes and the instruction PC and opcode for output `0x2c0` remain uncaptured. |
| Mixed-sign coverage corroboration | **UNKNOWN** | No native primitive sample or coverage readback was collected. |

The smallest unblock is the local path to an already authorized **bounded native capture of this exact build and draw**, if one exists. It needs the two raw and effective register words, matching class/subchannel and context provenance, plus enough shader and draw evidence to correlate the target. If no capture exists, the alternate route is an existing authorized emulator-ready instance of update 1.80 and Technical Lead authorization for an isolated trace-capable reference build. That build would log ordered ingress and effective application of the two methods, including macro and shadow restore provenance, then snapshot them when the matching shader and draw signature is found. No full trace or additional title data is needed for the handoff. [Existing correlation plan](IC_G17_HLE_CLIP_PROVENANCE_REPORT.md#correlation-plan-for-a-later-approved-capture)

## Historical ENV matrix reconciliation

The original historical rows are preserved. The ENV inventory now distinguishes the recovered raw logs from the earlier user-confirmed entries and from the older December 3 run. `164219` lines 57 and 104 and `164427` lines 57 and 106 verify that the launcher requested `DM_VK_CS_LANE=0`. Both reach the recorded crash. The excerpts provide no positive runtime lane-count report for those runs. `164427` line 192 and `164601` line 196 explicitly report `prewarm: off (DM_VK_PREWARM=0)`, with 52 keys skipped in each. The December 3 `224340` log line 191 instead reports 43 prewarmed keys and displays `DM_VK_PREWARM=0` as the off-switch hint. No experiment was rerun for this correction. [Hashed log excerpts and record offsets](../../.mali-dev/diagnostics/ic-g18d/historical-env-excerpts.json)

## Reproducibility and stop condition

From the repository root, the bounded inventory ran with `rtk proxy python -B .mali-dev/diagnostics/ic-g18d/inventory.py`. It used Git status/diff, read-only NUP metadata/header access, ZIP inventory, and targeted local file/log reads. It rehashed **80 A–E and 256 IC-G18C readbacks** against their archived hashes with no missing files or mismatches, and recorded SHA-256 for the CPU oracle, input modules and fixtures, Qwen handoff and prior reports. Git remained on `operation-hyrule-ii` at `a8969569`. The tracked non-document diff stayed unchanged. Only the report and three existing checkpoint documents changed, with verification artifacts in the ignored diagnostics directory. No experiments were rerun, no phone or APK operation occurred, and no commit or tag was made. IC-G18D stopped at the acquisition gate for Technical Lead review. IC-G19 remains locked. [Starting Git status and diff stat](../../.mali-dev/diagnostics/ic-g18d/git-start.txt) · [Evidence preservation manifest](../../.mali-dev/diagnostics/ic-g18d/preservation.json)
