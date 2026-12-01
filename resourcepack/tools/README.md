# Translation tools and chapter generators

**English** | [Русский](README.ru.md)

Maintainer tools. Players don't need them: the finished translation is already in `pack/resourcepacks/Prominence_RU/`, and the install script applies it by itself.

How to run: from the `minecraft` folder of an instance with Prominence II 4.1.9 and the addon installed, for example
`python -X utf8 <path to the repo>/resourcepack/tools/leftovers.py`. The scripts read that instance's mods and configs.

The scripts were written to run inside the instance: some still write their results to `ru_translation_tools/…` and `prominence_patches/…` relative to the `minecraft` folder (where these tools used to live).

**The working data is not in the repository.** That is the translation dictionaries `cl_*.json` (translation with AI assistance), the machine translation cache `mt_cache.json` (`mt.py`), the string lists `scan.json`/`todo.json`, book drafts. Scripts that need them stop with an error without them. `build.py` and `mt.py` look for it in the folder set by `RU_TOOLS_DATA` (default: next to the script), so the scripts stay here and the data stays in the instance; the instance copies of `build.py`/`mt.py` are only wrappers that call these.

⚠ `mt.py` calls an **unofficial** Google Translate endpoint (`translate.googleapis.com`, `client=gtx`). It is not a public API: it may stop working or start refusing requests.

## Mod translation

| Script | What it does | Needs |
|---|---|---|
| `scan.py`, `scan2.py` | collect the English strings of mods and packs that have no Russian → `todo.json` | mod jars, resource packs |
| `mt.py` | **machine translation** of `todo.json` (cached) | network |
| `mt_qa.py` | finds likely machine translation mistakes | `mt_cache.json` |
| `patterns.py`, `glossary.py`, `worldnames.py` | block names by pattern, term glossary, untranslated biomes and dimensions | mod jars |
| `chunks.py` | splits big string lists into parts for translation and merges them back into `cl_*.json` | — |
| `build.py` | builds the resource pack: `cl_*.json` wins over machine translation, automatic fixes, English mod names (`modnames.py`), then the hand decisions of `resourcepack/overrides.json` and `overrides_files/`. `build.py out.zip` makes the zip for an instance; `build.py --pack <repo>/pack/resourcepacks` writes the repository's pack folders exactly as committed (see below) | `cl_*.json`, `mt_cache.json`, `todo.json`, mod jars |
| `leftovers.py` | what the pack still leaves in English | — |
| `modnames.py` | puts English mod names back where the translation turned them into Russian words (creative tabs, key binding categories, config titles); `build.py` runs it on every build, by hand it only reports | mod jars |
| `scan_literal.py`, `scan_loot.py` | untranslatable text in configs, datapacks, loot | — |

## Rebuilding the pack

The committed `pack/resourcepacks/Prominence_RU/` and `Prominence_RU_guides/` come from one command, run from the `minecraft` folder of the translated instance:

```
set RU_TOOLS_DATA=<instance>/minecraft/ru_translation_tools
python -X utf8 <repo>/resourcepack/tools/build.py --pack <repo>/pack/resourcepacks
```

On the current data it prints `0 files written, 0 removed` and `git status` stays clean. What it leaves to others: `assets/prominence_addon/lang/` (written by `scripts/gen_addon_data.py` and `gen_lang_mode.py`); quest pictures are not in the repository (the core draws them from the player's jars), and the English quest fallback keeps only the keys of our chapters.

**Hand fixes go into `resourcepack/overrides.json`, never straight into the pack**: one group per reason (`why`), `set: {namespace: {key: text}}`, `"lang": "en_us"` for the English quest fallback. Whole files translated by hand go into `resourcepack/overrides_files/` under their path in the pack. `build.py` applies both last and reports overrides that the build already gives on its own (stale: remove them). CI (`scripts/check_overrides.py`) checks that every override and every file of `overrides_files/` is in the committed pack as is; the full rebuild needs the instance and is run locally.

## Books, guides, advancements, data

| Script | What it does |
|---|---|
| `books.py` | Russian copies of Patchouli books (in the resource pack) |
| `guides.py` | Russian pages of the AE2 / ExtendedAE / Lavender guides |
| `advancements.py` | advancements with translation keys → the `Prominence_RU_advancements` datapack |
| `datafix.py` | texts in mod data (book descriptions, dialogue, mini-bosses) → `Prominence_RU_data` |
| `lore_books.py` | Russian and lore books in structures and loot (`mcfont.py` splits text into book pages). In the addon the install script builds them on the player's machine |
| `quest_images.py` | the forge picture for a quest (in the addon the install script draws it) |

## Quests, skills, menus

| Script | What it does |
|---|---|
| `new_quests.py`, `craft_quests.py`, `adventure_quests.py`, `bestiary_quests.py`, `content_quests.py`, `mod_guides.py`, `tacz_quests.py`, `vehicles_quests.py`, `wiki_quests.py` | generators of our quest chapters (`quest_lib.py` — shared helpers: stable ids, EN→RU pairs, SNBT) |
| `merge_chapters.py` | folds small generated chapters into themed ones |
| `quests.py` | quest text → `{translation key}`; the install script runs the same algorithm on the player's machine |
| `skills.py`, `fancymenu.py`, `enable.py` | direct translation of skill trees and menus, turning the pack on in `options.txt` — the old way for the maintainer's own install; in the addon the install script does it (keys instead of replacing text) |
| `recipes_pack.py`, `qol_compat_pack.py`, `seasons_pack.py` | datapacks with QoL recipes, Right Click Harvest compatibility and crop seasons |
| `nbtio.py`, `snbt.py` | reading and writing NBT/SNBT |
