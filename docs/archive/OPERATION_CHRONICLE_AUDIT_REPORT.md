# Operation Chronicle — Audit Report

- **Date**: `2026-12-08`
- **Scope**: Complete audit of `docs/mali-port/` (202 Markdown reports), `git log` / `git tag` / `git branch`, `.mali-dev/logs/`, and root/launcher sources.

## Audit Findings
1. **Complete Artifact Inventory**: Recovered all 202 reports in `docs/mali-port/`, 80+ Git tags (`mali-m4c-verified` through `community-preview-1-src-08647d5c`), and 30+ historical branches.
2. **PASS & FAIL Preservation**: Documented both successful milestones and negative/failed/superseded experiments (`M1` MMU fault, `M2` zero-copy probe failure, `IC-A..IC-G8` 9 failed DS2 hypotheses, `IC-G10/G11B` `NOCLIP` failure, `IC-G15` SPIR-V 1.6 validation failure, `IC-G18V` PanVK/Faux123 FS-lowering discovery, `Gate D1/D2` flicker, `HL-R1` Classic RP `SIGSEGV`, and Guardian `Extra env` precedence bug).
3. **Compatibility Honesty**: Confirmed only **5** of **153** catalog titles have verified Mali-G925 test evidence; reclassified unverified titles (`Sparking! ZERO`, `Legends: Arceus`, `Mario Kart 8 Deluxe`, etc.) strictly as `Untested`.
