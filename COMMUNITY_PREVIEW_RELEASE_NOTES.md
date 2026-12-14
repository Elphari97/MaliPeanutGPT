# MaliPeanutGPT — Community Preview 2

- **Version:** `0.22.0-community-preview.2` (Pre-release)
- **Catalog:** `198/198` game profiles (`+45` new titles from Peanuts Native `v0.2.1-1`)
- **Target:** ARM Mali / Immortalis GPUs (Mali-G720 & Mali-G925) on stock Android Vulkan drivers (no root required)

> Experimental Community Preview focused on Mali Vulkan efficiency, frame pacing, and game compatibility — not a Stable 1.0 release.

## What's New & Improved vs. Community Preview 1

### Mali Vulkan & Frame Pacing (Locked G5B Baseline)
- **Uncached Staging Memory (`HOST_CACHED=0`):** Cuts redundant cache flush/invalidate overhead on Mali, lowering CPU/SoC heat and improving frame pacing.
- **Lock-Free Vertex/Index Memo (`VIDX_MEMO=1`):** Reduces CPU lock contention during `vk-replay` draw recording (`Rec` time down significantly on heavy draw-call titles like *BOTW*).
- **Mali TBDR & Queue Tuning:** Narrowed render-pass barriers (`RP_BAR_NARROW=1`), tuned pass chunking (`CHUNK_PASS=600`), encoder spin (`ENC_SPIN=20`), fast hash lookup (`SW_HASH_OPT=1`), and Bloom/binary-search invalidation.
- **Verified Targets (Xiaomi 15T Pro / Dimensity 9400+ / Mali-G925):**
  - *EA SPORTS FC 27*: Stable `~60 FPS` at `1x` native resolution, smoother pacing, lower thermals, plus Manager Career (`1.8f.2caf`) support.
  - *The Legend of Zelda: Breath of the Wild*: Improved warm gameplay stability (`~27.4 FPS`), reduced CPU recording latency, `0` crashes.

### Upstream Sync from Peanuts Native `v0.2.1-1`
- **+45 New Game Profiles (`153 -> 198`):** Includes *Red Dead Redemption, Borderlands 3, BioShock Infinite, SONIC X SHADOW GENERATIONS, Kingdom Hearts I & II (native Vulkan), Monster Hunter Rise, Monster Hunter Stories 2, NBA 2K26, Outer Wilds, TUNIC, INSIDE, Burnout Paradise Remastered, Crash Bandicoot 4, Persona 4 Golden, Mario Tennis Aces, Batman: Arkham Asylum, DRAGON QUEST I & II HD-2D Remake, FINAL FANTASY TACTICS*, and more.
- **6 Runtime & Stability Fixes:**
  - Fixed crashes in *Super Smash Bros. Adventure* and *Mario Tennis Aces* (null memory callback fault hook).
  - Fixed crashes in *13 Sentinels* and *Unicorn Overlord* (64 KB `StandardAllocator` alignment).
  - Added UTF-8 `InlineKeyboard` support and delay handling (*Monster Hunter Stories 2*).
  - Silenced `[RED]` log spam on SDK 20.5+ titles (`nvnQueueResetMemoryUsageCounts` no-op).
  - Automatic `:pack` worker step-down on Scudo OOM / Android LMK `SIGKILL (-9)` during on-device shader/pack building.
  - Includes Android 15+ triple swapchain, SDK 19 `ro`/Oodle, MediaTek thread naming, and Mali-gated `storeOp DONT_CARE`.

### Kept Unchanged for Compatibility
- Preserved the existing MaliPeanutGPT UI (keeping Mali Backend, BCn/ASTC, Super Resolution, ZeroFG, CPU Affinity, and Power CSV controls intact).
- Preserved existing save paths and `DMSH_CHAIN` compatibility so your saves and compatible shader packs stay safe.

## Installation
1. Back up your saves first (`Game Settings -> Saves -> Back up saves`) and note any custom `Extra environment` overrides.
2. Install `MaliPeanutGPT-CommunityPreview-2.apk` and verify the SHA-256 checksum below. In-place upgrade over Community Preview 1 is supported (identical Package ID `dev.nxnative.peanutmali.m9b4.test`, Android Debug signing key `af3f1f34...`, higher `versionCode=2200002`, and preserved `DMSH_CHAIN`), though backing up saves first is still recommended.
3. Remove old experimental overrides (`DM_VK_MALI_VIDX_MEMO_V2`, etc.) if you manually added any, then tap **Prepare** if prompted.

## Release Assets & Checksums
- `MaliPeanutGPT-CommunityPreview-2.apk` — SHA-256: `B844456EEBEDFEBAB957972031E7B401678D2605FEEFE259BBE794B95AA26685`
- `MaliPeanutGPT-CommunityPreview-2.apk.sha256`
- `MaliPeanutGPT-CommunityPreview-2-source-8f398251.tar.gz` — SHA-256: `EEB2C98CCFB9A8C69A626B025158B23FAA30FFF1660651E1A8DFA7DD2C40AE98`
