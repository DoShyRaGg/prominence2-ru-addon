# Datapacks

**English** | [Русский](README.ru.md)

The built datapacks are in the pack: `pack/config/paxi/datapacks/` (packwiz serves them, Paxi loads them). This folder holds the generators.
They run from the `minecraft` folder of a translated instance and read that instance's mods and gun packs.

| Datapack | Generator | Contents |
|---|---|---|
| Prominence_alloy_ores | `tools/alloy_ores.py` | 114 ores for Alloy Forgery, one tag per material |
| Prominence_content_compat | `tools/content_compat.py` | compatibility of the added mods, Create Ore Excavation veins |
| Prominence_tacz_balance | `tools/tacz_balance.py` (+ `gunpacks.py`), then `../scripts/gen_tacz_balance_patches.py` | the pack holds only our recipes (Create, Ad Astra, Terminal, off-switch stubs); changes to TaCZ / Elite X / gun pack recipes are numbers in `pack/prominence-addon/tacz_balance.json`, and the install script builds the `Prominence_tacz_balance_local` datapack on the player's machine |
| Prominence_tacz_loot | `tools/tacz_loot.py`, `tools/tacz_loot_targets.py` | guns and ammo in structure chests |
| Prominence_tierify_extra | `tools/tierify_extra.py` | 37 items in Tierify tags |
| Prominence_qol_recipes, _qol_compat, _seasons_compat, _quest_tags, _atlas_tags | `../resourcepack/tools/` (`recipes_pack.py`, `qol_compat_pack.py`, `seasons_pack.py`, `quest_lib.py`) | recipes, tags, crop seasons |
| Prominence_RU_advancements | `../resourcepack/tools/advancements.py` | advancements with translation keys |
| Prominence_RU_data | `../resourcepack/tools/datafix.py` | 8 Patchouli book descriptions |

Books in structures, NPC dialogue and mini-boss names are not files here: the install script builds them on the player's machine
into `Prominence_RU_local.zip` from their own mod files (`scripts/gen_addon_data.py`, data section).

`tools/tacz_packs.py` — the former gun pack cleaner (it rewrote the zips). The tacz-scaling mod now does the same at load time
(`GunPackFilter`) and the original packs are installed; the script is kept for reference.
