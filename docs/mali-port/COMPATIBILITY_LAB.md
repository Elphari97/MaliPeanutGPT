# MaliPeanutGPT — Compatibility Lab Database

Isolated multi-game compatibility lab (`experimental/compatibility-lab`, backend baseline `mali-m6g-verified` `e97d8bf`).
Target device: **Xiaomi 15T Pro** (Dimensity 9400+, ARM Mali-G925, stock Android Vulkan system driver).

> [!IMPORTANT]
> Upstream Peanuts Native profile inclusion does **not** imply Mali compatibility. All titles except FC 27 and Stray remain **Untested on Mali** until verified on real hardware.

## Summary

- **Total restored upstream profiles**: 87 Switch 1 titles (100% of `igawa6/peanuts-native` `peanuts/release-titles.txt`)
- **Missing / incompatible upstream profiles**: 0 Switch 1 release profiles missing (`peanuts/upstream-dropped.txt` Switch 2 profiles are excluded upstream by Peanuts Native itself).
- **Selective integrations for catalog compatibility**: `ttdat.py` + `ttdat_jobs`/`ttdat_shaders` (LEGO CITY UNDERCOVER, LEGO MARVEL Super Heroes), `rdhs_shaders`/`fzlc_shaders` (The Witcher 3), `vbf.py` LZ4 fix (FF XII), `String.join` `NX_PROFILES` in `build.gradle` (javac 64 KB constant limit for 87 games).

## Backend Profiles (Runtime-Selectable)

| Profile | STAGING | ROBUST_ACCESS | READBACK_OPT | UPLOAD_OPT | ARCH_OPT | HOST_CACHED |
|---|---|---|---|---|---|---|
| Basic Mali | 1 (auto on Mali) | 1 | 0 | 0 | 0 | 0 |
| FlowState | 1 (auto on Mali) | 1 | 1 | 0 | 0 | 0 |
| M6G (default) | 1 (auto on Mali) | 1 | 1 | 1 | 1 | 0 |

## Complete Restored Game Catalog (87 Titles)

| # | Title ID | Game | Supported Versions (`game.tsv`) | Upstream Support | Mali Compatibility Status |
|---|---|---|---|---|---|
| 1 | `0100000000010000` | Super Mario Odyssey | v393216 (1.4.1) | Included in Peanuts Native | Untested on Mali |
| 2 | `0100000011D90000` | Pokémon Brilliant Diamond | v393216 (1.3.0) | Included in Peanuts Native | Untested on Mali |
| 3 | `010015100B514000` | Super Mario Bros. Wonder | v0 (1.0.0), v65536 (1.0.1), v327680 (1.2.1) | Included in Peanuts Native | Untested on Mali |
| 4 | `0100152000022000` | Mario Kart 8 Deluxe | v1441792 (4.0.0), v1507328 (4.0.1) | Included in Peanuts Native | Untested on Mali |
| 5 | `010018E011D92000` | Pokémon Shining Pearl | v393216 (1.3.0) | Included in Peanuts Native | Untested on Mali |
| 6 | `01001B300B9BE000` | Diablo III: Eternal Collection | v1441792 (2.7.7.92380) | Included in Peanuts Native | Untested on Mali |
| 7 | `01001F5010DFA000` | Pokémon Legends: Arceus | v262144 (1.1.1) | Included in Peanuts Native | Untested on Mali |
| 8 | `010028600EBDA000` | Super Mario 3D World + Bowser's Fury | v262144 (1.2.2) | Included in Peanuts Native | Untested on Mali |
| 9 | `01002DA013484000` | The Legend of Zelda: Skyward Sword HD | v65536 (1.0.1) | Included in Peanuts Native | Untested on Mali |
| 10 | `01003E601E324000` | DRAGON QUEST III HD-2D Remake | v262144 (1.1.2) | Included in Peanuts Native | Untested on Mali |
| 11 | `0100453019AA8000` | Xenoblade Chronicles X: Definitive Edition | v131072 (1.0.2) | Included in Peanuts Native | Untested on Mali |
| 12 | `01004D300C5AE000` | Kirby and the Forgotten Land | v65536 (1.1.0) | Included in Peanuts Native | Untested on Mali |
| 13 | `010051F0207B2000` | Tomodachi Life: Living the Dream | v262144 (1.0.4) | Included in Peanuts Native | Untested on Mali |
| 14 | `01005270232F2000` | OCTOPATH TRAVELER 0 | v327680 (1.0.5) | Included in Peanuts Native | Untested on Mali |
| 15 | `010055D009F78000` | Fire Emblem: Three Houses | v327680 (1.2.0) | Included in Peanuts Native | Untested on Mali |
| 16 | `01005CA01580E000` | Persona 5 Royal | v65536 (1.0.2) | Included in Peanuts Native | Untested on Mali |
| 17 | `0100606026F12000` | FINAL FANTASY RESONANCE | v65536 (1.0.1) | Included in Peanuts Native | Untested on Mali |
| 18 | `010069401ADB8000` | Unicorn Overlord | v262144 (1.05) | Included in Peanuts Native | Untested on Mali |
| 19 | `01006B601380E000` | Kirby's Return to Dream Land Deluxe | v0 (1.0.0) | Included in Peanuts Native | Untested on Mali |
| 20 | `01006BB00C6F0000` | The Legend of Zelda: Link's Awakening | v131072 (1.1.0) | Included in Peanuts Native | Untested on Mali |
| 21 | `01006F8002326000` | Animal Crossing: New Horizons | v2228224 (3.0.3) | Included in Peanuts Native | Untested on Mali |
| 22 | `01007300020FA000` | ASTRAL CHAIN | v65536 (1.0.1) | Included in Peanuts Native | Untested on Mali |
| 23 | `01007EF00011E000` | The Legend of Zelda: Breath of the Wild | v1114112 (1.9.0), v786432 (1.6.0) | Included in Peanuts Native | Untested on Mali |
| 24 | `01008CF01BAAC000` | The Legend of Zelda: Echoes of Wisdom | v196608 (1.1.0) | Included in Peanuts Native | Untested on Mali |
| 25 | `01008DB008C2C000` | Pokémon Shield | v458752 (1.3.2) | Included in Peanuts Native | Untested on Mali |
| 26 | `010093801237C000` | Metroid Dread | v327680 (2.1.0) | Included in Peanuts Native | Untested on Mali |
| 27 | `01009720213B0000` | CAPTAIN TSUBASA 2: WORLD FIGHTERS | v327680 (1.0.6) | Included in Peanuts Native | Untested on Mali |
| 28 | `010097F018538000` | DAVE THE DIVER | v3080192 (1.0.6.1267) | Included in Peanuts Native | Untested on Mali |
| 29 | `010099A00BC1E000` | Resident Evil 4 | v131072 | Included in Peanuts Native | Untested on Mali |
| 30 | `0100A0F00DA68000` | Monster Sanctuary | v524288 (2.1.0) | Included in Peanuts Native | Untested on Mali |
| 31 | `0100A6301214E000` | Fire Emblem Engage | v327680 (2.0.0) | Included in Peanuts Native | Untested on Mali |
| 32 | `0100ABF008968000` | Pokémon Sword | v458752 (1.3.2) | Included in Peanuts Native | Untested on Mali |
| 33 | `0100AD80208A8000` | Demon Slayer -Kimetsu no Yaiba- The Hinokami Chronicles 2 | v917504 (1.80) | Included in Peanuts Native | Untested on Mali |
| 34 | `0100B63016916000` | My Time at Sandrock | v851968 (1.4.2.0) | Included in Peanuts Native | Untested on Mali |
| 35 | `0100B8E016F76000` | NieR:Automata The End of YoRHa Edition | v131072 (1.0.3) | Included in Peanuts Native | Untested on Mali |
| 36 | `0100BA4026E94000` | Castlevania: Belmont's Curse | v65536 (1.1.0) | Included in Peanuts Native | Untested on Mali |
| 37 | `0100C2901153C000` | Yoru, Tomosu | v0 | Included in Peanuts Native | Untested on Mali |
| 38 | `0100C49025D3E000` | EA SPORTS FC 27 | v458752 (1.8d.6523), v524288 (1.8d.f570) | Included in Peanuts Native | Previously verified; regression test required |
| 39 | `0100C510166F0000` | Chained Echoes | v1310720 | Included in Peanuts Native | Untested on Mali |
| 40 | `0100DCA0064A6000` | Luigi's Mansion 3 | v327680 (1.4.0) | Included in Peanuts Native | Untested on Mali |
| 41 | `0100F2C0115B6000` | The Legend of Zelda: Tears of the Kingdom | v720896 (1.4.3) | Included in Peanuts Native | Untested on Mali |
| 42 | `0100F43008C44000` | Pokémon Legends: Z-A | v393216 (2.0.2) | Included in Peanuts Native | Untested on Mali |
| 43 | `0100F9F00C696000` | Crash Team Racing Nitro-Fueled | v983040 (1.0.15) | Included in Peanuts Native | Untested on Mali |
| 44 | `0100DAE01E4C8000` | STORY OF SEASONS: Grand Bazaar | v655360 | Included in Peanuts Native | Untested on Mali |
| 45 | `01006AE02236C000` | Double Dragon Revive | v0 (1.0.0), v65536 (N1.10) | Included in Peanuts Native | Untested on Mali |
| 46 | `01007A2027548000` | Trails in the Sky 2nd Chapter | v327680 (1.0.3) | Included in Peanuts Native | Untested on Mali |
| 47 | `010035F022078000` | DRAGON BALL: Sparking! ZERO | v0 (1.0.0) | Included in Peanuts Native | Untested on Mali |
| 48 | `0100A3D008C5C000` | Pokémon Scarlet | v0 (1.0.0), v786432 (4.0.0) | Included in Peanuts Native | Untested on Mali |
| 49 | `01008F6008C5E000` | Pokémon Violet | v0 (1.0.0), v786432 (4.0.0) | Included in Peanuts Native | Untested on Mali |
| 50 | `010051C0134F8000` | DRAGON BALL Z: KAKAROT + A NEW POWER AWAKENS SET | v1048576 (1.70) | Included in Peanuts Native | Untested on Mali |
| 51 | `01008BC024FDE000` | STEINS;GATE RE:BOOT | v131072 (1.0.3), v196608 (1.0.4) | Included in Peanuts Native | Untested on Mali |
| 52 | `01002B00111A2000` | Hyrule Warriors: Age of Calamity | v327680 (1.3.0) | Included in Peanuts Native | Untested on Mali |
| 53 | `01002C9022770000` | Trails in the Sky 1st Chapter | v393216 (1.0.7), v458752 (1.0.8) | Included in Peanuts Native | Untested on Mali |
| 54 | `01006000040C2000` | Yoshi's Crafted World | v65536 (1.0.1) | Included in Peanuts Native | Untested on Mali |
| 55 | `0100DE501433A000` | Tetris Effect: Connected | v1310720 (2.0.2.2) | Included in Peanuts Native | Untested on Mali |
| 56 | `0100F4300BF2C000` | New Pokemon Snap | v0 | Included in Peanuts Native | Untested on Mali |
| 57 | `010062E01FE0C000` | Digimon Story Time Stranger | v262144 (1.2.2) | Included in Peanuts Native | Untested on Mali |
| 58 | `0100F7E00C70E000` | Hogwarts Legacy | v327680 (1.0.5), v0 (1.0.0) | Included in Peanuts Native | Untested on Mali |
| 59 | `010065301A2E0000` | STAR OCEAN THE SECOND STORY R | v196608 (1.1.0) | Included in Peanuts Native | Untested on Mali |
| 60 | `010075101EF84000` | Stray | v0 (1.0.0) | Included in Peanuts Native | Testing in progress |
| 61 | `01003FC01670C000` | 13 Sentinels: Aegis Rim | v65536 (1.10) | Included in Peanuts Native | Untested on Mali |
| 62 | `01009BF0072D4000` | Captain Toad: Treasure Tracker | v393216 (1.4.2) | Included in Peanuts Native | Untested on Mali |
| 63 | `0100300012F2A000` | Advance Wars 1+2: Re-Boot Camp | v0 (1.0.0) | Included in Peanuts Native | Untested on Mali |
| 64 | `0100755017EE0000` | FANTASY LIFE i: The Girl Who Steals Time | v524288 (1.5.0), v917504 (2.2.0) | Included in Peanuts Native | Untested on Mali |
| 65 | `010003F003A34000` | Pokémon: Let's Go, Pikachu! | v131072 (1.0.2) | Included in Peanuts Native | Untested on Mali |
| 66 | `0100187003A36000` | Pokémon: Let's Go, Eevee! | v131072 (1.0.2) | Included in Peanuts Native | Untested on Mali |
| 67 | `0100F9D023176000` | Viewfinder | v0 (1.0.0) | Included in Peanuts Native | Untested on Mali |
| 68 | `010089B01AB44000` | SPY×ANYA Operation Memories | v65536 (1.0.1) | Included in Peanuts Native | Untested on Mali |
| 69 | `0100BC0018138000` | Super Mario RPG | v65536 (1.0.1) | Included in Peanuts Native | Untested on Mali |
| 70 | `0100563010E0C000` | WarioWare: Get It Together! | v0 (1.0.0) | Included in Peanuts Native | Untested on Mali |
| 71 | `0100739018020000` | LEGO 2K Drive | v1114112 (1.17) | Included in Peanuts Native | Untested on Mali |
| 72 | `010085500130A000` | LEGO CITY UNDERCOVER | v196608 (1.0.3) | Included in Peanuts Native | Untested on Mali |
| 73 | `01006F600FFC8000` | LEGO MARVEL Super Heroes | v65536 (1.0.1) | Included in Peanuts Native | Untested on Mali |
| 74 | `0100A7C01B792000` | Minecraft Dungeons II | v131072 (1.1.3.0) | Included in Peanuts Native | Untested on Mali |
| 75 | `01003D100E9C6000` | The Witcher 3: Wild Hunt — Complete Edition | v458752 (4.04b) | Included in Peanuts Native | Untested on Mali |
| 76 | `01003D200BAA2000` | Pokémon Mystery Dungeon: Rescue Team DX | v0 (1.0.0) | Included in Peanuts Native | Untested on Mali |
| 77 | `01008FE00E2F6000` | One Piece Pirate Warriors 4 | v0 (1.0.0), v1179648 (1.8.7) | Included in Peanuts Native | Untested on Mali |
| 78 | `0100EB100AB42000` | FINAL FANTASY XII THE ZODIAC AGE | v65536 (1.1.0) | Included in Peanuts Native | Untested on Mali |
| 79 | `01000EA014150000` | FINAL FANTASY (Pixel Remaster) | v262144 (1.2.0) | Included in Peanuts Native | Untested on Mali |
| 80 | `0100C5000F294000` | Battle Brothers | v917504 (1.14.0) | Included in Peanuts Native | Untested on Mali |
| 81 | `010093C0215B4000` | The Hundred Line -Last Defense Academy- | v589824 (1.2.1) | Included in Peanuts Native | Untested on Mali |
| 82 | `0100A9D01C446000` | DRAGON QUEST VII Reimagined | v0 (1.0.0), v65536 (1.1.0), v131072 (1.2.0) | Included in Peanuts Native | Untested on Mali |
| 83 | `01008C0016544000` | Sea of Stars | v0 (1.0.45861), v786432 (2.0.59001), v983040 (3.0.60151) | Included in Peanuts Native | Untested on Mali |
| 84 | `01001BB01E8E2000` | FANTASIAN Neo Dimension | v0 (1.0.0), v131072 (1.0.2) | Included in Peanuts Native | Untested on Mali |
| 85 | `01004BC0166CC000` | CRISIS CORE –FINAL FANTASY VII– REUNION | v0 (1.0.0) | Included in Peanuts Native | Untested on Mali |
| 86 | `0100ACD0163D0000` | Batman: Arkham Knight | v327680 (1.0.5) | Included in Peanuts Native | Untested on Mali |
| 87 | `010057D006492000` | OCTOPATH TRAVELER | v327680 (1.0.5) | Included in Peanuts Native | Untested on Mali |
