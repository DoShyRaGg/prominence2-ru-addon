# What the addon changes compared to the original Prominence II 4.1.12

**English** | [Русский](CHANGES.ru.md)

A short overview. The exact lists are in [MODS.md](../MODS.md) (mods) and in the install script's data
(`pack/prominence-addon/`: `patches.json` — which setting values change, `remove-list.json` — which mods are removed).

This page describes the full profile. The **Lite** profile (for ordinary servers, [README](../README.md#lite-for-ordinary-servers)) keeps only
the translation, our client mods (Performance & Stability Fixes, Smooth Frames, Tooltips), about 30 client mods and the client
settings: `pack/lite.json` lists its files, entries with `"lite": true` in `patches.json` and `remove-list.json` are its changes.

## Our mods

| Mod | What it does |
|---|---|
| Prominence: Performance & Stability Fixes | fixes found by profiling (spark): framebuffer stencil for TaCZ (Distant Horizons no longer shows through walls), no extra Satin depth copies with shaders, caches for FancyMenu and recipes (inventory and crafting table open faster), ModernFix models without cache expiry, free Tierify reforging and more |
| Prominence: Smooth Frames | against stutters: thread priorities, background chunk rebuilds on a Serene Seasons sub-season change, weather and particle caches, a floor for the Windows working set after minimizing; records long frames to `logs/prominence_freezes.log` |
| Prominence: TACZ RPG Scaling | TaCZ firearm damage grows with the ranged damage attribute; attributes for 7 firearms skill trees; guns and ammo in structure chests; gun pack cleaning at load time (hides `zeta_g` and the second Helldivers pack, LR Tactical tabs, repairs lang files) |
| Prominence: Tooltips | armor trim material effects in the tooltip; hold W over an enchanted item to see exact enchantment numbers |
| Prominence: Trims | useless trim materials removed from crafting (All The Trims adds every item), pretty decorative materials get effects of their own |
| Prominence: Anvil prior-work cap | the anvil's prior-work penalty stays at 15 levels or less |
| Prominence: Iris DH Projection Fix | Distant Horizons LODs no longer drift with view bobbing and TaCZ animations under shaders |
| Prominence: Year-round Scarred Night | the Scarred Night event (Spellblades X Prominence) works all year |

## Added and removed mods

About a hundred mods: Distant Horizons, Spectrum, TaCZ with Tweaks and Elite X, Deeper and Darker, FTB Quests/Chunks, C2ME, Tectonic, Create add-ons, ships and planes, sound and particles and more.
Nine mods of the base pack are removed or replaced (conflicts with C2ME, replaced by Inventory Profiles Next, an old fzzy_config and others).
The full list with reasons is in [MODS.md](../MODS.md).

## Translation

Russian translation of every mod in the pack: 115 mods without Russian translated from scratch, 88 completed, 117 keep their own translation. Plus quests, skill trees, menus, Patchouli books and AE2/ExtendedAE/Lavender guides, advancements and books in structures. Mod names stay in English. The game language decides: in English the mods' own texts stay and our content (quests, firearms skill trees, lore books) is in English; the switch is `config/prominence-addon.json` (see the README, "Language").
How it was made: [resourcepack/README.md](../resourcepack/README.md).

## Quests and skill trees

- 11 quest chapters of our own: firearms, magic, atlas, bestiary, Create add-ons, gear, kitchen, living world, mounts, tools, odds and ends.
- 7 firearms skill trees (pistols, SMGs, shotguns, rifles, snipers, machine guns, launchers). Experience comes only from kills with a gun of that class.

## Datapacks

| Datapack | What |
|---|---|
| Prominence_alloy_ores | more ores for the Alloy Forgery multiblock forge |
| Prominence_content_compat | compatibility of the added mods, Create Ore Excavation veins twice as frequent |
| Prominence_tacz_balance (+ the local `…_local`, built on the player's machine) | TaCZ gun smith recipes fitted to the pack's economy, Ad Astra metals for Helldivers, ammo via Create |
| Prominence_tacz_loot | period guns in structure chests |
| Prominence_qol_recipes, _qol_compat, _seasons_compat, _quest_tags, _atlas_tags, _tierify_extra | recipes, tags, crop seasons, Tierify tags |
| Prominence_RU_advancements | advancements with translation keys (English fallback) |
| Prominence_RU_local (built on the player's machine) | books in structures and loot tables, NPC dialogue and mini-boss names in Russian, or our lore books in English; Patchouli book titles as translation keys |
| Create Immersive Aircrafts (third-party, from Modrinth) | aircraft recipes via Create |

## Settings

The script changes only single values, and only if you haven't changed them yourself:
- AE2 channels ×4;
- blur exclusion for TaCZ screens;
- mob scaling in the new dimensions;
- EMF LOD 12;
- footsteps only for players;
- no spark background profiler;
- no water circles;
- Xaero map without biome blending and OPAC claims (claims are in FTB Chunks);
- experience kept on death;
- Zenith loot tiers for the new dimensions;
- key bindings: the author's layout and the real conflicts fixed, applied once and only to keys still at the pack default ([CONTROLS.md](CONTROLS.md));
- Essential update windows are off: `autoUpdate=false` for the mod (`essential/essential-loader.properties`) and for its loader (`essential/loader/stage1/fabric/stage2.fabric_1.20.1.properties`), so the start never waits for "Essential Mod Update!" or "Essential Loader Update!"; Essential is updated together with the pack;
- Euphoria Patcher shows its messages only in the log (`doPopUpLogging = false` in `config/euphoria_patcher/settings.toml`): Prominence II 4.1.12 ships Complementary r5.10.1, which Euphoria Patcher 1.11.2 does not recognise, and its red "FILE VERIFICATION FAILED" overlay covered the main menu on every launch;
- menu tips: the Halloween lines the base still shows all year ("Have a Spooky Season!", "Boo!") are removed, in both languages.

Settings of the added mods (Distant Horizons, C2ME, Tectonic, Serene Seasons, Subtle Effects and others) come as our files; packwiz does not overwrite them once they exist, so your own changes stay.

Recommendations the script doesn't apply are in the README.
