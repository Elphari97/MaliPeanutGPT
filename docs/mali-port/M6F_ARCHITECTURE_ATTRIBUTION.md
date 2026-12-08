# M6F.1 — Architecture-Aware Attribution (Mali-G925 / CSF)

## 1. Baseline Provenance & Backup Verification

- **FlowState Backup**: `<REPO_ROOT>-Backups\FlowState-c345669\SHA256SUMS.txt` verified (`36` files, `0` mismatches).
- **Preserved Releases**:
  - `<REPO_ROOT>-Releases\MaliPeanutGPT-v0.1-FirstKickoff.apk` (`30,438,050` bytes)
  - `<REPO_ROOT>-Releases\MaliPeanutGPT-v0.2-FlowState.apk` (`30,460,546` bytes)
- **M6E Checkpoint**: commit `28a81d12923389dd0d5c74c09c5573020077fbf7` (`mali-m6e-verified`).
- **M6E Incremental Backup**: `<REPO_ROOT>-Backups\M6E-28a81d1\` (`42` files, verified).
- **Clean M6E Checkpoint APK**: `peanut-mali-gpt-0100C49025D3E000-m6e-clean-28a81d1-debug.apk` (SHA-256: `AFC2661DE09C8BA77B3CCCCAAAD66D07FA02E3ECFFD36AFDFC06BA4B060DBE53`).
- **Development Branch**: `m6f-overdrive` (branched from `mali-m6e-verified`).

## 2. M6E Extended Gameplay Attribution (`m6e_2match_upload_opt1.log`)

Measured across `261` pace/cost windows (`37,859` frames) on Xiaomi 15T Pro (Dimensity 9400+, ARM Mali-G925-Immortalis MC12, stock Vulkan `1.3.278`):

- **CPU Recording Breakdown (`Avg recording = 15.78 ms/frame`)**:
  - `draws`: `11.20 ms` (`71.0%`)
  - `tex_prep`: `2.56 ms` (`16.2%`)
  - `sub_start`: `0.10 ms` (`wait=0.00`, `joins=0.00`)
  - `commit`: `0.46 ms` (`enc_drain=0.32`, `qsub=0.11`)
  - `other`: `1.46 ms` (`9.3%`)
- **Per-Frame Command & Sync Counts**:
  - `draws`: `533.4 / frame`
  - `passes`: `51.5 / frame`
  - `barriers`: `86.3 / frame`
  - `submits`: `4.1 / frame`
  - `part_submits`: `119.4 / frame`
- **Encoder Thread Breakdown (`ms/frame`)**:
  - `part_submits`: `0.78 ms`
  - `draws`: `0.55 ms`
  - `passes`: `0.31 ms`
  - `copies`: `0.23 ms`
  - `barriers`: `0.07 ms`
- **Sample Active Window (`frame 19022`)**:
  - `recording 21.8 ms = draws 15.3 + tex_prep 3.3 + ...`
  - `draw path 27.38 us/draw` (`sets 14.29`, `vertex buffers+dynamic 7.89`, `images+pass+key 2.44`)
  - `queue submits 4.3/frame` (lock `1.2 ms`, driver `0.3 ms`; `vkQueuePresentKHR` lock `2.7 ms`).

## 3. Ranked Bottleneck Table

| Rank | Bottleneck | Measured Evidence | Mali TBDR / CSF Impact |
|---:|---|---|---|
| 1 | **CPU Draw Recording (`sets` + `vertex buffers`)** | `11.20 ms/frame` (`71.0%` of recording); `27.38 us/draw` | Dominates replay thread CPU time |
| 2 | **Adreno-Tuned 150-Draw Mid-Pass Splits (`VKA_CHUNK_PASS_DEFAULT=150`)** | `51.5` passes/f, `86.3` barriers/f, `119.4` part_submits/f | Forces `STORE_OP_STORE` + `LOAD_OP_LOAD` + `ALL_COMMANDS` barrier on Mali TBDR, flushing on-chip tile SRAM to DRAM |
| 3 | **Texture Prep / Dirty Scan (`tex_prep`)** | `2.56 ms/frame` (`16.2%` of recording) | Reduced by M6E `UPLOAD_OPT=1`; remaining cost in `dirty_scan` |
| 4 | **Queue Submit / Present Lock Contention** | `4.1` submits/f; `vkQueuePresentKHR` holds lock `2.7 ms` | Minor compared to draw recording and tile-split bandwidth |
