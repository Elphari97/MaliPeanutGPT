# MaliPeanutGPT — Game Compatibility (Community Preview)

## Primary Test Environment

All validated compatibility results below were physically tested on:

- **Device**: Xiaomi 15T Pro
- **SoC**: MediaTek Dimensity 9400+
- **GPU**: ARM Immortalis-G925 MC12
- **Driver**: ARM stock Android Vulkan system driver (`Vulkan 1.3.278`, `v1.r49p1-03bet0.4505ac1771886c7c25f13653ad4cdff7`)
- **Root / Custom Driver**: None

> **Important**:
> - Results on Xiaomi 15T Pro (Mali-G925 `r49p1`) do **not** guarantee identical behavior on other Mali GPU generations (`G57`, `G68`, `G78`, `G610`, `G710`, `G715`, `G720`) or custom PanVK drivers.
> - The presence of **153 game profiles** in [COMPATIBILITY.md](../COMPATIBILITY.md) does **not** mean all 153 titles are playable. Only **5 titles** have verified test evidence; the remaining **148 titles** are **Untested**.
> - Historical reference measurements are observed values from controlled validation gates (`IC-G19` / `Guardian`), not guaranteed performance.

---

## Compatibility Classifications

- **Playable**: Completes extended gameplay cleanly without required compatibility hacks beyond default Mali profile settings.
- **Playable with workarounds**: Completes extended gameplay cleanly when specific Mali compatibility switches are enabled.
- **Experimental**: Requires experimental opt-in features (such as bounded `ClipDistance` lowering) with documented configuration limits.
- **In-game with major issues**: Reaches gameplay but exhibits severe rendering or stability defects.
- **Boot only**: Boots or completes short smoke runs; extended gameplay is unverified or blocked.
- **Not working**: Fails to boot or crashes immediately.
- **Untested**: Profile exists in catalog; not yet tested on MaliPeanutGPT.

---

## Evidence-Based Compatibility Matrix

| Game | Title ID | Compatibility Status | Tested Device / GPU | Driver | Recommended Settings | Required Workarounds | Known Issues | Performance Observations | Validation Build |
|---|---|---|---|---|---|---|---|---|---|
| **EA SPORTS FC 27** | `0100C49025D3E000` | **Playable** | Xiaomi 15T Pro (Mali-G925 MC12) | Stock ARM `r49p1` | `BCn=GPU`, `Alias=ON`, `ASTC=ON`, `Classic RP=ON`, `TBUF_GW=OFF` (`0.75x`, `FSR1` optional, `ZeroFG` optional) | None beyond Mali defaults | Occasional minor lighting/exposure variation in untested cutscenes | **57.74 FPS** avg / **59.92 FPS** med native (`617.4s`, `5.07 W` avg at `0.75x`, `0` crashes) | `ic-g19-validated` (`0.21.1`) / `0.22.0` |
| **The Legend of Zelda: Breath of the Wild** | `01007EF00011E000` | **Playable with workarounds** | Xiaomi 15T Pro (Mali-G925 MC12) | Stock ARM `r49p1` | `G-buffer Recovery=ON`, `Classic RP=ON`, `TBUF_GW=OFF` | `DM_VK_MALI_PASS_DUP_NULL=1`, `DM_VK_CLASSIC_RP=1`, `DM_VK_TBUF_GW=0` | Native FPS averages ~24–25 FPS; further optimization planned for Operation Hyrule III | **24.51 FPS** avg native (`369.2s`, `128,280/128,280` G-buffer slots deduplicated, `0` crashes) | `ic-g19-validated` (`0.21.1`) / `0.22.0` |
| **Stray** | `010075101EF84000` | **Playable with workarounds** | Xiaomi 15T Pro (Mali-G925 MC12) | Stock ARM `r49p1` | `TBUF_GW=OFF`, `Classic RP=ON`, `ASTC=ON` | `DM_VK_TBUF_GW=0` (eliminates lighting flicker) | Occasional minor stutter on uncached areas; thermal behavior varies over long sessions | **29.65 FPS** avg native (`324.3s`, `1103 MiB`, `0` crashes) | `ic-g19-validated` (`0.21.1`) / `0.22.0` |
| **Demon Slayer: The Hinokami Chronicles 2** | `0100AD80208A8000` | **Experimental** | Xiaomi 15T Pro (Mali-G925 MC12) | Stock ARM `r49p1` | `ClipDistance Emulation=ON`, `TBUF_GW=ON`, `Classic RP=ON`, `ZeroFG x2` | `DM_VK_MALI_CLIP_EMU=1`, `DM_VK_TBUF_GW=1` (Gate D3) | Bounded `ClipDistance[0]` limits (`NaN` not discarded on `r49p1`); `FG=OFF + TBUF_GW=1` and `ASTC=1 + ZeroFG x2 + TBUF_GW=1` not separately validated; `TBUF_GW=0` flickered in D1/D2 | **~27.6 FPS** native → **~60.2 FPS** presented with `ZeroFG x2` (`D3`, `256/256` PSOs, `0` flicker, `0` crashes) | `ic-g19-validated` (`0.21.1`) / `0.22.0` |
| **Hogwarts Legacy** | `0100F7E00C70E000` | **Boot only** *(short gameplay verified)* | Xiaomi 15T Pro (Mali-G925 MC12) | Stock ARM `r49p1` | `Classic RP=OFF` (Dynamic Rendering), `TBUF_GW=OFF` (recommended default) | `DM_VK_CLASSIC_RP=0` | Historical `SIGSEGV` in `libGLES_mali.so` with `Classic RP=ON` (`0.9`/`0.11`/`0.20`); extended gameplay unverified | **35.69 FPS** native / **62.6 FPS** `ZeroFG x2` (`40.3s` short run, `0` crashes) | `0.22.0-guardian` / `0.22.0` |
| **DRAGON BALL: Sparking! ZERO** | `010035F022078000` | **Untested** | — | — | — | — | No validated MaliPeanutGPT run logs on current build (only synthetic `4488x4488` alias test in M9B-4) | — | — |
| **Pokémon Legends: Arceus** | `01001F5010DFA000` | **Untested** | — | — | — | — | No validated MaliPeanutGPT run logs on current build | — | — |
| **Pokémon Brilliant Diamond / Shining Pearl** | `0100000011D90000` / `010018E011D92000` | **Untested** | — | — | — | — | No validated MaliPeanutGPT run logs on current build | — | — |
| **Pokémon Sword / Shield** | `0100ABF008968000` / `01008DB008C2C000` | **Untested** | — | — | — | — | No validated MaliPeanutGPT run logs on current build | — | — |
| **Other 143 Catalog Titles** | See [COMPATIBILITY.md](../COMPATIBILITY.md) | **Untested** | — | — | — | — | Community reports welcome via [GitHub Issue Templates](../.github/ISSUE_TEMPLATE/) | — | — |

---

## Copyable Environment Blocks

Use the **Recommended Settings** prompt or **Game Settings › Advanced** UI toggles whenever possible. See [docs/ENVIRONMENT_VARIABLES.md](ENVIRONMENT_VARIABLES.md) for the full ENV reference and precedence rules.
