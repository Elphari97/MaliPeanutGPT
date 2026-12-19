# MaliPeanutGPT — Roadmap

## Completed / Closed Milestones
- **FirstKickoff & FlowState (`M1`–`M5E`)**: Copy-mode shadow buffer correctness, `vpool` resolution, `0x250002c2` MMU fault elimination.
- **Stock-Driver Optimization (`M6`–`M8B`)**: `HOST_CACHED` staging, `DM_DIRTY_CHUNK=1`, row-scoped GPU writeback, `sw_cache`, FC27 native 60 FPS.
- **Texture Pipeline (`M9B`, `M9C`)**: CPU/GPU/Auto BCn decoding, BCn Alias sync, GPU ASTC 4×4 transcoding.
- **Operation Hyrule & Eclipse (`M11`, `H2A`, `H2B`)**: BOTW G-buffer recovery (`PASS_DUP_NULL`), Classic RP default, linear writeback `g_gw`, `TBUF_GW=0` default on Mali.
- **Operation Legacy (`M10A`–`M10C`)**: Capability-driven `vka_drv_info` policies and `153/153` upstream `v0.1.11-1` integration.
- **Operation Fidelity**: `ZeroFG` Fixed x2 & FluidMotion, True Super Resolution (`FSR 1`, `SGSR 1`), `Render → ZeroFG → SR → Present` fusion.
- **Operation Infinity Castle (`IC-A`–`IC-G19`)**: Bounded capability-gated SPIR-V `ClipDistance` lowering (`DM_VK_MALI_CLIP_EMU=1`).
- **Operation Guardian & Community Preview 1 (`0.22.0`)**: Mali Compatibility UI, Recommended Profiles, precedence fix, public release & GPL compliance remediation.

---

## Future Roadmap (Planned — Not Authorized or Implemented Yet)

1. **Operation Synergy — Cross-Project & Cross-Recompilation Research**:
   - Study `AHardwareBuffer` / memory mapping approaches, BOTW Recomp, TOTK Recomp, and other native execution / graphics projects.
2. **Operation Hyrule III — BOTW Performance Optimization**:
   - Native 30 FPS target, power efficiency, draw path optimization, texture memory optimization, Mali TBDR & synchronization.
3. **Operation Legacy M10D — Broader Mali GPU Community Validation**:
   - Community-driven hardware testing across older Mali GPUs (`G57`, `G68`, `G78`, `G610`, `G710`, `G715`, `G720`) and PanVK.
4. **Anti-Aliasing & Graphics Quality Research**:
   - Post-process / presentation AA and resolution reconstruction research.
5. **Upstream Mali Stock-Driver Contribution & Community Handover**.
