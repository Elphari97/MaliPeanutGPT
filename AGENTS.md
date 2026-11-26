# Notes for agents

## MaliPeanutGPT (ARM Mali-G925 / Stock System Driver)

- **Resume here first**: read [docs/mali-port/README.md](docs/mali-port/README.md), [STATE.md](docs/mali-port/STATE.md), [ROADMAP.md](docs/mali-port/ROADMAP.md), and [DECISIONS.md](docs/mali-port/DECISIONS.md) before any code change.
- **Target**: Xiaomi 15T Pro (Dimensity 9400+, ARM Mali-G925, stock Vulkan driver, no root/SELinux/kernel changes). Preserve Adreno/Turnip compatibility.
- **Rules**: never fake Vulkan capabilities, skip readiness checks, or silently skip unsupported draws/ops; never assume source matches an external APK without verifying; keep changes reversible (`DM_VK_MALI_STAGING=1` or capability-gated); follow the 10-step milestone workflow one milestone at a time; **explain all manual operations in Vietnamese**.

## Upstream Banana Native Rules

- Banana Native is moceure's Android compatibility layer for Switch 2 titles built on [nxnative](https://github.com/seedds/nxnative): guest ARM64 code runs natively (`dm/tools/patch_nso.py --target android`), host answers SVCs/SDK services (`dm/host`, `android/host`), NVN translates to Vulkan (`dm/gfx/vk_android`), shaders compile ahead of time to SPIR-V (`dm/gfx/tools`). Launcher: `android/app`; packer: `scripts/pack_android.py`. Android internals: [android/README.md](android/README.md); games table: [dm/games/README.md#games](dm/games/README.md#games).
- Inputs: only user-made console dump folders or `.nup` packages. No keys, Nintendo code, or instructions to obtain games.
- Where to start:
  | Task | Read first |
  |---|---|
  | Crash, hang, `[RED]`, wrong picture | [`issue_digest.py`](docs/agents/05-debugging.md#players-issues-and-logs), [symptoms.md](docs/agents/symptoms.md), [05-debugging.md](docs/agents/05-debugging.md) |
  | Phone run, logs, switches, saves | [android/TESTING.md](android/TESTING.md) |
  | Does not reach frame loop | [03-bringup.md](docs/agents/03-bringup.md), symptom index |
  | Rendering or shaders | [android/SHADERS.md](android/SHADERS.md), [04-graphics.md](docs/agents/04-graphics.md), [rendering](docs/reference/rendering.md), [shaders](docs/reference/shaders.md), [NVN objects](docs/reference/nvn-objects.md) |
  | Game profile | `dm/games/<id>/README.md`, [dm/games/README.md](dm/games/README.md) |
  | Packing, building, GPU drivers | [android/README.md](android/README.md), [docs/development.md](docs/development.md) |
  | Pre-PR checks | [06-dev-loop.md](docs/agents/06-dev-loop.md) |
- Record one finding once: per-game facts in `dm/games/<id>/README.md`; general mechanisms in `docs/reference/<subsystem>.md` (then run `python3 dm/tools/docs_symptoms.py`). Never state a game count in this file; `dm/tools/tests/test_docs.py` checks links, anchors, symptom index, and word caps (`AGENTS.md` 1,500; `docs/agents/0*.md` 6,000).
- Game profiles live in `dm/games/<id>/` (`game.tsv`, shader tables, optional `patches.py`). Set `DM_GAME` / `GAME` / `-PnxGames` explicitly; put per-game values in profiles, not code.
- Prefer general fixes (Horizon / NVN / Vulkan semantics) over game-specific rules; driver differences key on `driverID` / features, never driver name.
- Fix root causes (faulting instruction, wrong value, wrong Vulkan/NVN semantics), not symptoms. Use workarounds only when the cause cannot be fixed (guest code or platform/driver limit) or the user asks, and mark them open in comments and docs.
- Per-build addresses/cuts key on NSO `build_id` (`patches.py`, `dm/tools/sdk_patches.py`, `dm_main_build()`); carry addresses across builds with `dm/tools/nso_fnmap.py` and disassembly, or opt into `MATCH_CUTS` per [Function-matched cuts](docs/reference/rewriter.md#function-matched-cuts-for-unregistered-builds).
- User scripts live in `scripts/` (non-zero exit on error); agent tools stay in `dm/`.
- Game dumps, work folders (`<dump>/<id>-work`), packs, venvs, and captures stay outside this repository; never commit local paths, serials, private repos, emails, or internal IPs.
- English in code, comments, logs, and docs (except user-facing Vietnamese explanations). `[RED] ` prefixes red log lines; CJK match strings use byte escapes.
- Shader chain version is `DMSH_CHAIN` (`dm/gfx/nvn/dmsh_chain.h`); Android adds `DMSH_VK_CHAIN` / `DMSH_VK_ABI` (`dm/gfx/nvn/dmsh_chain_vk.h`). After changing chain files: (1) run `dmsh_chain.py --header` and `vk_android_build.py --header` and commit updated headers; (2) rebuild shaders into game-specific output dirs; (3) rebuild host and APK. Translator: `dm/gfx/tools/dmsh_xlate_bin` matching `dmsh_chain.lock`.
- Verification ([06-dev-loop.md](docs/agents/06-dev-loop.md#checking-a-change-for-android)): host unit tests (`make -C dm/host/tests GAME=<id> run`), `dm/gfx/tests`, Python tests (`dm/tools/tests`), then short phone runs on test app only (never overwrite user saves; force-stop after test).
- Mac/iOS builds are upstream's; Android work does not need to build/test them.
- Pull requests bring source only (no binaries, drivers, `dmsh_chain.lock`, chain headers, or `dm/third_party/` edits). Review with [07-pr-review.md](docs/agents/07-pr-review.md) and `dm/tools/pr_risk.py` before merge.
- Commit only when asked, with this checkout's git identity.
