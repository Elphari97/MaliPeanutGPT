# M6F.2 / M6F.3 — Optimization Report (`DM_VK_MALI_ARCH_OPT`)

## 1. External Research Summary (Mali-G925 TBDR + CSF)

- **ARM Mali TBDR & Render-Pass Continuity**:
  - On ARM Mali tile-based deferred rendering (TBDR) GPUs, attachments stay in fast on-chip tile SRAM across draws within a single render pass.
  - Splitting an open render pass mid-pass (`vkCmdEndRenderPass`/`vkCmdEndRendering` followed by `VK_ATTACHMENT_LOAD_OP_LOAD` and `VK_ATTACHMENT_STORE_OP_STORE`) forces full-resolution tile writeback to DRAM and reload back into tile SRAM, adding external memory bandwidth and synchronization stalls.
- **ARM CSF & CPU/GPU Overlap**:
  - `vka_exec.c` has two distinct 150-draw split mechanisms originally tuned for Adreno/Turnip:
    1. `g_chunk_draws` (`DM_VK_CHUNK=150` via `vka_rp_split_ok`): flushes command buffers **only at natural render-pass boundaries** (`!R.on` or target change) so the GPU can start executing early passes while the CPU records later passes.
    2. `VKA_CHUNK_PASS_DEFAULT` (`DM_VK_CHUNK_PASS=150` via `vka_rp_open_for`): forcibly terminates an **active open render pass** after 150 draws, reopening it with `LOAD_OP_LOAD` + `ALL_COMMANDS` barrier.

## 2. Selected Optimization & Experimental Findings

- **Feature Flag**: `DM_VK_MALI_ARCH_OPT=0/1` (default `0`, gated on `V.mali_staging == 1` in `vka_mem.c`; Adreno/Turnip unaffected).
- **Experiment 1 (`m6f-arch`, `EDB2369F...`) — Disabled both `cp` and `g_chunk_draws`**:
  - Reduced `Passes/frame` (`47.3 -> 42.3`) and `Submits/frame` (`3.99 -> 1.26`), **but regressed `RecToGPU p50/p90` from `26.61 / 35.16 ms` to `35.61 / 45.44 ms`** because eliminating pass-boundary chunk submits prevented CPU/GPU pipelining.
- **Experiment 2 (`m6f-arch2`, `C9A790C1...`) — Kept `g_chunk_draws=150`, disabled only mid-pass splits (`cp=0`)**:
  - Preserved pass-boundary CPU/GPU overlap (`Submits/frame 3.15`) while eliminating mid-pass TBDR tile splits (`Passes/frame 47.3 -> 41.8`, `-11.6%`; `Longframes/1k 112.7 -> 102.2`, `-9.3%`; `Thermal headroom min 0.23 -> 0.33`).

## 3. Correctness & Regression Fixes

- **Preserved Invariants**: GPU data authority (`g_gpu_auth`), M6E dirty tracking, GPU-generated indirect buffers, image layouts, attachment contents, and Mali `robustBufferAccess` are all preserved.
- **Selftest Fix (`vka_selftest.c`)**:
  - Added `mali_arch_opt_selftest` (`m6f arch-opt`) verifying `165` draws in one pass execute in `1` render pass with `ARCH_OPT=1` (`pass_splits_avoided > 0`) and `>= 2` passes with `ARCH_OPT=0`, with exact pixel readback (`0xff00ff00`).
  - Updated `mali_upload_opt_selftest` buffer size to `131072` / `65536` bytes so `vka_mali_sync_ro` write-protection (`size >= 65536` or `M6E_SRC_TBUF`) activates deterministically.
