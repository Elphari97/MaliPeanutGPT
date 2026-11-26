# M5C.1 — GPU Stall Root-Cause Investigation Report

- **M5B Checkpoint**: `ec54222` (tag `mali-m5b-verified`)
- **M5C.1 Commit**: `0e7d38b` (`mali-port(m5c.1): add zero-overhead per-pass/dispatch stall timestamping`)
- **Target Frame Under Investigation**: First full 3D match frame (`f992` / `f1055` / `f1077`), submission `part 1 of 3` (`4035.7–4918.1 ms`, `150` draws, `68` compute dispatches, `0` indirect draws/dispatches, `0` copies, `0` `flush_wait_cb`, `61.7 MB` texture uploads).

## 1. Zero-Overhead Stall Timestamping (`0e7d38b`)

- Added a dedicated per-slot `VkQueryPool g_stall_qp` (`M5C_STEPS = 128` steps/slot, gated by `V.mali_staging && DM_VK_M5C_STALL_TS=1`).
- Records `TOP_OF_PIPE` / `BOTTOM_OF_PIPE` timestamps around every dynamic/classic render pass (`rp_begin` -> `vka_rp_end`) and compute dispatch (`vka_dispatch`) via `vka_enc_call` (safe with `DM_VK_ENC=1` and `0`).
- **Zero normal-frame overhead**: `vkGetQueryPoolResults` is invoked **only** inside `gpu_slot_done()` when a part's GPU duration exceeds `200.0 ms`, printing the Top 12 slowest `RP` / `CS` steps (`ms`, `part`, dimensions/targets/depth or `CS` shader key + workgroup grid + shared memory).
- Supports independent A/B testing with `DM_VK_CLASSIC_RP=1`.

## 2. Pending On-Device Capture

- Awaiting Xiaomi 15T Pro Kick Off log from `m5c-tex-readback` (`142a753`) to inspect `M5C stall step #1..#12` for the `4+ s` match-start GPU part.
