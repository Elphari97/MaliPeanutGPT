# Guardian — Recommendation & Settings Precedence Audit

- **Date**: `2026-12-07`
- **Scope**: End-to-end trace of UI toggles, `Prefs`, `RecommendedProfiles`, `GameActivity.settingsEnv()`, `Extra environment`, `dedupEnv()`, and backend initialization.

---

## 1. Complete Settings Flow Trace

1. **UI Toggle (`GameSettings.java`)**:
   - Writes boolean/int to `SharedPreferences` (`launcher.xml`), e.g. `vk_classic_rp@<id>`, `tbuf_gw@<id>`, `mali_pass_dup_null@<id>`, `mali_clip_emu@<id>`, `bcn_alias@<id>`, `tex_output@<id>`.
   - Does **not** edit `env@<id>` (`Extra environment`).
2. **Recommendation Popup (`RecommendedProfiles.java`)**:
   - `"Keep My Current Settings"` does **not** modify any `SharedPreferences` key except `rec_profile_ver@<id>` (only if `"Remember my choice"` is checked). Verified clean: **no `RECOMMENDATION OVERRIDE BUG`**.
   - `"Use Recommended Settings"` calls `Entry.apply` (writes `vk_classic_rp@<id>`, etc.).
3. **Environment Resolution (`GameActivity.java`)**:
   - `settingsEnv()` (`L766-825`) emits UI-controlled `DM_VK_*` lines (`DM_VK_TBUF_GW`, `DM_VK_MALI_PASS_DUP_NULL`, `DM_VK_MALI_CLIP_EMU`, `DM_VK_CLASSIC_RP`).
   - `start()` (`L1099-1210`) appends `user` (`AdvancedSettings`, `env.txt`, `LinkPlay`, **`Extra environment` (`Prefs.gameEnv`)**, `env-<id>.txt`).
   - `dedupEnv()` (`L1210`) keeps the **last** occurrence of each key.
4. **Where the Bug Occurs**:
   - When a user previously had `DM_VK_CLASSIC_RP=0`, `DM_VK_TBUF_GW=0/1`, `DM_VK_MALI_CLIP_EMU=1`, or `DM_VK_MALI_PASS_DUP_NULL=1` in **`Extra environment`** (`env@<id>`), those legacy lines remain in `env@<id>` and **silently override the new UI toggles** on every launch!

---

## 2. Impact Across All 5 Recommended Games (from `launcher.xml`)

| Game | Legacy Keys Present in `env@<id>` | Impact on UI Toggles |
|---|---|---|
| **Hogwarts Legacy** (`0100F7E00C70E000`) | `DM_VK_CLASSIC_RP=0`, `DM_VK_TBUF_GW=1` | UI `Classic render passes = ON` is overridden to `0`; UI `Texel Buffer GPU Writeback = OFF` is overridden to `1` (`152249.log` confirmed `tbuf gw:` active!) |
| **Demon Slayer 2** (`0100AD80208A8000`) | `DM_VK_MALI_CLIP_EMU=1`, `DM_VK_TBUF_GW=0` | UI toggles for `ClipDistance Emulation` and `Texel Buffer GPU Writeback` are overridden by `Extra environment` |
| **FC27** (`0100C49025D3E000`) | None (`PN_BUILD_ID`, `DM_MII_*`, `DM_SHARED_FONT*` only) | Unaffected |
| **BOTW** (`01007EF00011E000`) | None (if `DM_VK_MALI_PASS_DUP_NULL=1` was added earlier, it overrides UI `OFF`) | Affected only if user manually added `DM_VK_*` to `Extra environment` |
| **Stray** (`010075101EF84000`) | None | Unaffected |

---

## 3. Proposed Fix Strategy (Awaiting Approval — Not Implemented Yet)

To preserve `Extra environment` power-user overrides while preventing stale migrated lines from overriding UI toggles:
1. When migrating or when the user **explicitly toggles** a Guardian UI switch (`Classic render passes`, `Texel Buffer GPU Writeback`, `G-buffer Recovery`, `ClipDistance Emulation`, `BCn Alias`, `ASTC Compression`) or clicks **`Use Recommended Settings`**, strip any conflicting line for that specific key from `Prefs.gameEnv(c, id)` (or migrate one-time from `env@<id>` into `SharedPreferences` and remove the migrated key from `env@<id>`).
2. Keep `env.txt` and `env-<id>.txt` and any *other* `Extra environment` keys untouched and still winning!
