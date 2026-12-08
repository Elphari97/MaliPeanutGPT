# IC-G18F — Linux Research Checkpoint & Pivot to Android (Option A)

- **Date**: `2026-12-06`
- **Status**: **LINUX CHECKPOINT PRESERVED — PIVOTING TO OPTION A (ISOLATED ANDROID ARM64 NCE BUILD)**
- **Pinned Eden Revision**: `4ddefde5e1735304c7143d27d87f715709b88aa7`
- **MaliPeanutGPT Repo**: branch `operation-hyrule-ii`, checkpoint `2d180a5a` (production renderer untouched, 153 profiles preserved, **IC-G19 remains LOCKED**).

---

## 1. Preserved Linux Artifacts (Intact on Drive `D:`)

| Artifact | Location | Status |
|---|---|---|
| Isolated Eden Linux source & instrumentation | `D:\eden-ic-g18f\src` (`/mnt/d/eden-ic-g18f/src`) | Preserved (`4` read-only instrumentation files + `3` `libstdc++-14` `<format>` fixes) |
| Compiled `eden-cli` binary & Ninja build cache | `D:\eden-ic-g18f\build\bin\eden-cli` | Preserved (`[456/456]` exit 0, incremental objects & `.ninja_deps` intact) |
| CPM dependency cache | `D:\eden-ic-g18f\src\.cache\cpm` | Preserved |
| Isolated Linux `eden_user` (keys symlink + 238 firmware NCAs) | `D:\eden-ic-g18f\eden_user` | Preserved (keys never exposed) |
| Archived Base v1.00 trace (`7,372` draws) | `.mali-dev/diagnostics/ic-g18f/linux-v100-archive/` | Archived with `sha256_manifest.json` |
| Diagnostic run logs (`run_null.log`, `run_lvp2.log`, `run_dbg*.log`, `run_v180.log`, `run_v100_150s.log`) | `D:\eden-ic-g18f\` | Preserved |

---

## 2. Package Integrity & NSO Build ID Verification

Both original game packages in `D:\Download` were left untouched and verified cryptographically via PFS0/HFS0 per-NCA SHA-256 self-checks (`filename == SHA256(nca)[:16]`):

- **Base XCI** (`13,783,012,915` B, file SHA-256 `08565E4CFC5974E2E82308D6D9501AD305DF3AF89C2751E947944817F33E2639`): `4/4` secure-partition NCAs passed `match=True` (`a349a6fd3f99264ec1ae60ad8a464cdc.nca`, `35e93b9414d1b5ba67b3c22cfab10df1.nca`, `5f43080c8a350f01d845c26e294d9c5c.nca`, `b0c0732b4ab6fee7f03fc80e787186c2.cnmt.nca`).
- **Update v1.80 (`917504`) NSP** (`5,695,400,729` B, file SHA-256 `A594059DA274A5A9543A197FECFB7652753659DD89E859E75177F313CB44DB5E`): `4/4` NCAs passed `match=True` (`7b72b5a6279273ceb6aae158c0c1d7e6.nca`, `8074ab3fc54b1531871bcf48c7132d84.nca`, `c2deb99e27d13bca2d2f89fec0287221.nca`, `f0fed58bb9021b53093a466e54634ed4.cnmt.nca`).
- **Verified v1.80 (`917504`) NSO Build IDs** (logged verbatim by `eden-cli`):
  - `rtld`: `1C6DAA47389CB7915F054CBE9750A98EF821A78C`
  - `main`: `DADF52C97D951FBCC95F1A7468A7FD3E`
  - `subsdk0`: `7C1A58CAC01C4AA3935C6243F69CF0D39B351C44`
  - `sdk`: `835C229763CE5C1816A70F875BD70CCD94A85041`

---

## 3. Archived Base v1.00 Supplementary Evidence (`linux-v100-archive`)

> [!NOTE]
> This capture is from **Base v1.00** (`main = DEA2B303DC03F527515DCD068FE205EE`), NOT Update v1.80 (`917504`). It is preserved strictly as instrumentation validation and supplementary evidence, never as a substitute for v1.80.

- **Run**: `eden-cli` on Lavapipe (`llvmpipe 25.2.8`, Vulkan `1.4.318`), `150s` cap, splash/title screen (no interactive controller input).
- **Summary (`summary.json`, SHA-256 `b7a3e7c06d281c89...`)**:
  - `total_draws = 7372`, `nonzero_544_draws = 7372`, `vsonly_d24s8_draws = 0`, `clip_sph_draws = 0`.
  - `reg_0x544 = 255` (`0xFF`, all 8 user clip planes enabled), `total_writes_544_ch = 1`, explicit guest write provenance: `[{"seq":1,"raw":255,"eff":255,"dma":0,"prov":"SINK_TRACK","macro":0}]`.
  - `reg_0x650 = 0` (`CLIP` for all 8 planes), `total_writes_650_ch = 0`.
  - Archived shaders (`vs_3ab3d5a58afe6052.bin` 176 B, `fs_40d229921fa564d0.bin` 360 B, `fs_fadd319275f44993.bin` 432 B) are 2D splash/UI shaders (`sph_clip_mask = 0`), not `206f0c6f284f21e1`.

---

## 4. Update v1.80 (`917504`) Linux Boot Blocker & Rejected Hypotheses

- **Classification**: **Unresolved platform-specific boot blocker** on WSL2 Linux x86_64 (`eden-cli`). *(Dynarmic is NOT claimed as the confirmed root cause because no direct instruction-level root cause was isolated; Option B investigation is suspended per Technical Lead direction.)*
- **Symptom**: Deterministically aborts immediately after `nvhost_gpu::ChannelSetTimeslice`, ~19 MB RomFS read (`offset=0x107319b..0x1211b84`), and `7,717` `MapPhysicalMemory` calls (`323.65 MiB`):
  - `SetTerminateResult(0x2a2 / 2162-0001)` -> `nn::diag::detail::AbortImpl`
  - Call stack: `APK2-Switch-Shipping.nss + 0x44003B4 -> 0x4405F2C -> 0x3F3ABD0 -> 0x3F3930C -> 0xC2AA40 -> 0xC8A55C -> 0xAABCB8`.
- **Rejected Hypotheses (tested and ruled out)**:
  1. `RendererNull` vs Lavapipe Vulkan (`llvmpipe 25.2.8`) — identical abort at `0xAABCB8`.
  2. `ManualContentProvider::AddEntriesFromContainer` vs native `ExternalContentProvider` — identical abort.
  3. Memory layout (`Memory_4Gb` vs `Memory_8Gb`) — identical abort.
  4. Operation mode (`Docked` vs `Handheld`) and `dyna_state` (`0` vs `2`) — identical abort.
  5. CPU accuracy (`Auto` vs `Accurate` vs `Paranoid`) — identical abort.
  6. Multi-core / Fastmem / Async GPU (`use_multi_core=false`, `cpuopt_fastmem=false`, `use_asynchronous_gpu_emulation=false`) — identical abort.
  7. Game package transfer corruption — ruled out (8/8 NCAs across Base XCI and Update v1.80 NSP passed cryptographic SHA-256 self-verification).
- **Pivot Rationale**: The identical pinned Eden revision (`4ddefde5e1`), game packages, keys, and firmware already booted cleanly into 3D gameplay on Android ARM64 (`NCE`) on Xiaomi 15T Pro (`eden_log.txt.old.txt`). Pivoting to **Option A** (isolated ARM64 Android research build) directly unblocks exact v1.80 (`917504`) target acquisition.
