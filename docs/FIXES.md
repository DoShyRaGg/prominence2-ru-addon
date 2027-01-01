# Fixes in our performance mods

**English** | [Русский](FIXES.ru.md)

Two mods of ours: **Prominence: Performance & Stability Fixes** (`perf-fixes` 1.5.6) and **Prominence: Smooth Frames** (`smooth` 1.5.3); sources in `mods-src/perf_fixes` and `mods-src/smooth`. Each fix is its own mixin or class; every mixin is optional (`require = 0`): if the target mod changes, the fix simply does not apply, and `smooth` writes that to `logs/prominence_freezes.log`.

**How they are split.** By the KT1 inventory, i.e. compared with the original Prominence II 4.1.9 (Modrinth, 459 mods):
- **Group 1**: the problem happens with the mods of Prominence II itself (Minecraft itself and Windows count too). These fixes help the pack even without the mods we add.
- **Group 2**: the problem comes only from a mod we added, or from a change of ours.

**Where the numbers come from.** Our own measurements on the author's laptop: spark profiles, the `smooth` freeze log, `latest.log`. Read them as orders of magnitude, not benchmarks. "% Render" = share of the client's main thread in a spark profile (2026-11-10 = a blood moon profile, many mobs).

## Group 1. Mods of the original Prominence II

### Performance

| Mod | Problem | What it cost (our measurement) | Fix |
|---|---|---|---|
| Satin (inside Blur) | copies the whole depth buffer after every frame, although nothing reads it with a shader pack | 15–17 % Render | perf-fixes `SatinDepthMixin`: the copy is skipped with shaders |
| Sodium + LambDynLights | chunk rebuilds for dynamic light near the camera become "important" and block the frame | 10.7 % Render | perf-fixes `LdlRebuildMixin` + `SodiumLightRebuildMixin`: light rebuilds go to the background (not on 4.3.0: the base replaced LambDynLights with its fork Sodium Dynamic Lights, the fix does not cover the fork yet) |
| Sodium | every block change within 32 blocks of the camera (snow, crops, water, machines) is meshed while the frame waits | not measured on its own (one of the first session's freeze causes) | smooth `AmbientRebuildMixin`: only the player's own changes stay synchronous |
| Iris + Complementary Reimagined | entity shadows are off, but the player model is still drawn into the shadow map every frame | 4.9 % Render | perf-fixes `IrisPlayerShadowMixin`: no shadow of the player (a design choice) |
| More Mob Variants | serializes the whole entity (`writeNbt`) for every mob every frame to read one key for the texture | 1.7 % Render | perf-fixes `MmvFast`: the key is written straight from the field |
| Accessories (Trinkets layer) | compiles a regex again for every slot query | 1.6 % Render | perf-fixes `TclayerRegexMixin`: compiled once |
| Reactive Music | scans a 51×51 block slice around the player every tick | ~1.4 % Render | perf-fixes `ReactiveMusicMixin`: every other tick |
| Spell Engine (+ Spellblade Next, Invoke) | rebuilds the spell bar preview every frame | ~1 % Render | perf-fixes `SpellHudMockMixin`: built once |
| Polymorph | scans every crafting recipe on each change of a crafting grid | 250–320 ms per call on the server thread, "Can't keep up" up to 7 s: items showed up in the grid seconds late | perf-fixes `CraftingIndex`: an item → recipe index |
| The Graveyard + Recipe Essentials + BCLib | the staff recipe check on every grid click misses the cache and scans everything | 250–280 ms server ticks per click | perf-fixes `RecipeEssentialsFirstMatchMixin` (same index) |
| ModernFix | the model cache drops a model after 5 minutes, then it is read from the jar again | 100–900 ms frames on every inventory, chest or EMI page | perf-fixes `ModelCacheKeep`: models stay for the session |
| EMI + Minecraft search | the suffix array is sorted with a comparator; creative and recipe book search trees are built at every join | world join 82 s, "Baking search" 36 s of it | perf-fixes `SuffixArrayMixin` (sort 2.5–4× faster) + `LazySearchMixin` (trees built on the first search): join 74 s |
| Just Enough Structures | the loot index fingerprint includes every mod, so any mod change, even a client one, rebuilds the index | ~12 minutes of lag after joining (a CPU core, heavy GC) | perf-fixes `JesFingerprintMixin`: client mods left out |
| Block Swap (`retro_gen` on in the pack's config) | every chunk loaded from disk is scanned again (98,304 `getBlockState` calls) | 1.3–1.8 s server ticks when a dimension or a new area loads | smooth `BlockswapCompat`: chunks with nothing to swap in their palettes are skipped |
| Iris | the block → shader id table is built again on every dimension change | ~0.8 s per dimension change | smooth `IrisCompat`: once per shader pack |
| Xaero's Minimap / World Map | block colour by decoding the PNG again on the render thread | 83 frames of up to 1 s in 6 hours | smooth `XaeroColours`: colour from the block atlas |
| Minecraft: pause | every pause (Esc, losing focus) saves every loaded chunk | ~2.3 s, 31 times per session | smooth `PauseSaveMixin`: at most once per 60 s |
| Minecraft: saved data | `data/*.dat` (~390 files: raids, maps, Lootr…) are compressed on the server thread | 0.5–1.8 s server stalls | smooth `SavedDataWriter`: written in the background, as Minecraft 1.21 does |
| Minecraft: class loading | with ~500 mods a class is loaded on first use, inside the frame | 0.1–3.8 s frames in the first minutes after joining | smooth `ClassWarmup`: classes from a list are loaded in the menu |
| Minecraft: catch-up ticks | after a long frame up to 10 ticks run at once, each spawning ambient particles | 0.3–1.5 s frames for 10–15 s after a dimension change (worse with our particle mods) | smooth `CatchUp`: particles only on the first tick |
| Windows: memory | during a long pause Windows trims the idle game's memory | ~10 FPS for 1.5 minutes after a 45-minute pause | smooth `WorkingSet`: a working-set floor |
| Windows: thread priorities | on hybrid CPUs background threads take cores from the frame and the tick | not measured on its own | smooth `ThreadTuner`: Render and Server get a higher priority |

### Crashes and bugs

| Mod | Problem | Fix |
|---|---|---|
| AdventureZ 1.4.20 | Alt (or Alt+Tab) while the game loads crashes it: "player is null" | perf-fixes `AdventurezKeysMixin` |
| Minecraft: sound | a mod that touches sounds off the render thread crashes the game with `ConcurrentModificationException` (crash 2026-11-06; the mod at fault was not found) | perf-fixes `SoundSystemMixin`: that one sound tick is skipped |
| Minecraft: held item | when only durability changes (Zenith Life Mending, Just Hammers) the pickaxe "nods", replaying the equip animation | perf-fixes `ReequipMixin` |
| Minecraft: lang files | one broken lang file in a mod (ExtendedAE 1.0.2, AdventureZ 1.4.20) drops the translations of every pack above it | perf-fixes `LangFileMixin` |
| Tierify 1.2.0 | reforging with a translated (non-Latin) tier label fails right after the re-roll, so reforging is free (10 of 10 in a session) | perf-fixes `TierifyReforgeSoundMixin` |
| Patchouli | the edition number is an English ordinal made in code ("Издание 3rd") | perf-fixes `PatchouliOrdinalMixin` (translation only) |
| Distraction Free Recipes | the "Show/Hide Recipes" button is hard-coded English (fixed by the mod itself in 2.0, Prominence II 4.3.1) | perf-fixes `DfrTextMixin` (translation only, for bases before 4.3.1) |
| Prominent, Eldritch End, Spellblades and Such, quest pictures | artifact and item tooltips (Ekavar, Artifact Illusion, essences, Encased Remnant), the corruption tooltip and infusion names, the Hexblades' greeting, the "Wiki Entry" hints of quest pictures are hard-coded English | perf-fixes `LiteralTextMixin` + `HardText` (since 1.5.6, translation only): a literal text is shown by the hash of its English when the language has it, numbers kept |
| FTB Quests + Pufferfish's Skills | quest and skill tree texts are plain English strings in the config files, so the translation had to be written into those files; the files then differ from a server's | perf-fixes `FtbQuestTextMixin`, `FtbQuestDescriptionMixin`, `PuffishSkillTextMixin`, `PuffishCategoryTextMixin`: the translation is found by a hash of the English text (`prominence.quest.*`, `prominence.skill.*` keys), so the original files stay untouched (translation only) |
| Necronomicon 1.6.0 | its mixin config does not name the refmap that is in its own jar, so both of its mixins fail on every start ("No refMap loaded", [#5](https://github.com/DoShyRaGg/prominence2-ru-addon/issues/5)); no mod of the pack uses its animated item names, only its F3 line is lost | perf-fixes `NecronomiconRefmap`: its config is pointed at that refmap while Mixin loads |
| Iris + LambDynLights | light from armor, accessories and the backpack light upgrade is invisible to shaders | perf-fixes `IrisEquipmentLightMixin` (an improvement, not a bug; not on 4.3.0, see the row above) |

## Group 2. Only mods we added

| Mod (added by us) | Problem | Our measurement | Fix |
|---|---|---|---|
| TaCZ-Refabricated (+ Distant Horizons) | a stencil on the main framebuffer recreates its depth texture: DH shows through walls | — | perf-fixes `TaczStencilMixin` |
| Subtle Effects | geyser checks for every block although every geyser is off | ~2.7 % Render | perf-fixes `GeyserManagerMixin` |
| Dynamic Resource Bars (original) without Thermoo (removed by us) | a reflection exception every frame | 0.34 % Render | perf-fixes `DrbThermooMixin` |
| Create (original) + an item of our 2026-11-25 mods | an error on one item stopped every drain recipe from loading into EMI | — | perf-fixes `CreateEmiDrainMixin` |
| Serene Seasons | whole renderer reload on a sub-season change; grass and leaf colours where there are no seasons; "raining here?"; precipitation for Particle Rain | 25 % Render in Mine Cells and freezes up to 3 s; ~60 frames of 0.1–0.4 s; 283 frames / 57 s in a winter session | smooth `SeasonReloadMixin`, `SeasonColorFast`, `RainAtCache`, `PrecipitationCache` |
| Particle Rain | asks the biome of one position again for every particle type | 4–6 % Render | smooth `ParticleRainCompat` |
| Ore Harvester (Collective is original) | compiles a regex per block at every world load | 2.5–4.5 s freeze on every respawn and dimension change | smooth `IdListCache` |
| Distant Horizons | generates real chunks in the background in the (not pregenerated) Nether on 4 threads | — | smooth `DhWorldGenFilter` |
| FTB Chunks | rebuilds its hidden minimap | — | smooth `FtbMinimapMixin` |
| GGTU (upscaler) + Estrogen | entities and the held item drawn 1.37× too big | — | smooth `ViewportGuard`, `EstrogenViewportMixin`, `GgtuViewportMixin` |
| GGTU (upscaler) + Optimized Block Entities (original, 4.1.10) | with shaders and temporal upscaling, OBE bakes block entities on a chunk-builder thread and GGTU's motion capture asserts the render thread: `Chunk build failed`, a chunk section stays empty or flickers ([#21](https://github.com/DoShyRaGg/prominence2-ru-addon/issues/21)) | — | smooth `GgtuMotionThreadMixin`: off the render thread GGTU records no motion |

## Not fixes: `smooth` diagnostics

The freeze log `logs/prominence_freezes.log` (`FreezeRecorder`), JVM-level causes from JFR (`JfrWatch`), NVIDIA video memory (`GpuMemory`), the laptop power mode (`Power`), a check that the mixins applied (`MixinCheck`) and who asks for a full chunk re-mesh (`WorldReloadMixin`). They cost nothing while frames are short; every feature can be switched off in `config/prominence_smooth.json`.
