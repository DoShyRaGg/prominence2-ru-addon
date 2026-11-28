# Датапаки

[English](README.md) | **Русский**

Собранные датапаки лежат в паке: `pack/config/paxi/datapacks/` (их раздаёт packwiz, загружает Paxi). Здесь — генераторы.
Их запускают из папки `minecraft` переведённого инстанса, они читают моды и ганпаки этого инстанса.

| Датапак | Генератор | Что внутри |
|---|---|---|
| Prominence_alloy_ores | `tools/alloy_ores.py` | 114 руд для Alloy Forgery, тег на материал |
| Prominence_content_compat | `tools/content_compat.py` | совместимость добавленных модов, жилы Create Ore Excavation |
| Prominence_tacz_balance | `tools/tacz_balance.py` (+ `gunpacks.py`), затем `../scripts/gen_tacz_balance_patches.py` | в паке только наши рецепты (Create, Ad Astra, Terminal, заглушки отключения); изменения чужих рецептов TaCZ/Elite X/ганпаков — числами в `pack/prominence-addon/tacz_balance.json`, датапак `Prominence_tacz_balance_local` собирает скрипт установки у игрока |
| Prominence_tacz_loot | `tools/tacz_loot.py`, `tools/tacz_loot_targets.py` | оружие и патроны в сундуках структур |
| Prominence_tierify_extra | `tools/tierify_extra.py` | 37 предметов в теги Tierify |
| Prominence_qol_recipes, _qol_compat, _seasons_compat, _quest_tags, _atlas_tags | `../resourcepack/tools/` (`recipes_pack.py`, `qol_compat_pack.py`, `seasons_pack.py`, `quest_lib.py`) | рецепты, теги, сезоны урожая |
| Prominence_RU_advancements | `../resourcepack/tools/advancements.py` | достижения с ключами перевода |
| Prominence_RU_data | `../resourcepack/tools/datafix.py` | 8 описаний книг Patchouli |

Книги в структурах, диалог NPC и имена мини-боссов не лежат здесь файлами: их собирает у игрока скрипт установки
в `Prominence_RU_local.zip` из файлов его модов (`scripts/gen_addon_data.py`, раздел data).

`tools/tacz_packs.py` — прежняя чистка ганпаков (переписывала zip). Теперь то же делает мод tacz-scaling при загрузке
(`GunPackFilter`), а ставятся оригинальные паки; скрипт оставлен для справки.
