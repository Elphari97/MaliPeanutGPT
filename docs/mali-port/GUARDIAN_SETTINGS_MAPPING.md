# Operation Guardian — Settings & ENV Mapping

## 1. Per-Game UI Controls → ENV Mapping & Precedence

Precedence order (later wins, deduplicated via `GameActivity.dedupEnv()`):
1. `GameActivity.settingsEnv()` (UI toggles & selectors)
2. `AdvancedSettings.lines()` (`Advanced switches`)
3. `env.txt` (global user file)
4. `LinkPlay` / `LocalStart`
5. `Prefs.gameEnv()` (`Extra environment`, trimmed key=value)
6. `env-<titleId>.txt` (per-game user file)

| UI Control | Section | Pref Key | ENV Switch | Default (Mali) |
|---|---|---|---|---|
| **Mali backend profile** | `ADVANCED / Mali Texture` | `mali_backend@<id>` | `DM_VK_MALI_POLICY`, `ROBUST_ACCESS`, `READBACK_OPT`, `UPLOAD_OPT`, `ARCH_OPT`, `HOST_CACHED` | `Auto (3)` |
| **BCn Decoder** | `ADVANCED / Mali Texture` | `bcn_decoder@<id>` | `DM_VK_MALI_BC_DECODE=0\|1\|2` | `0 (CPU)` |
| **BCn Alias** | `ADVANCED / Mali Texture` | `bcn_alias@<id>` | `DM_VK_MALI_BC_ALIAS=0\|1` | `0 (OFF)` |
| **ASTC Compression** | `ADVANCED / Mali Texture` | `tex_output@<id>` | `DM_VK_MALI_TEX_OUTPUT=0\|1` | `0 (OFF)` |
| **Texel Buffer GPU Writeback** | `ADVANCED / Mali Compatibility` | `tbuf_gw@<id>` | `DM_VK_TBUF_GW=0\|1` | `0 (OFF)` |
| **Mali G-buffer Recovery** | `ADVANCED / Mali Compatibility` | `mali_pass_dup_null@<id>` | `DM_VK_MALI_PASS_DUP_NULL=0\|1` | `0 (OFF)` |
| **ClipDistance Emulation** | `ADVANCED / Mali Compatibility` | `mali_clip_emu@<id>` | `DM_VK_MALI_CLIP_EMU=0\|1` (restart) | `0 (OFF)` |
| **Classic render passes** | `ADVANCED / Advanced` | `vk_classic_rp@<id>` | `DM_VK_CLASSIC_RP=1` (when ON) | `1` on Mali |
| **Frame Generation** | `GRAPHICS / Picture` | `fg_engine@<id>` | `DM_FG_ENGINE=0\|2` (`ZeroFG`) | `0 (OFF)` |
