# Translation

**English** | [Русский](README.ru.md)

The built resource pack is `pack/resourcepacks/Prominence_RU/` (kept as a folder so the translation is visible in the history; packwiz serves it).
It holds only our files:
- `ru_ru.json` for ~350 mods;
- translated book pages (Patchouli, the AE2/ExtendedAE guide, Lavender);
- keys for the quests (`prominence_quests`), skill trees and menus (`prominence_addon`);
- `en_us.json` only for our own quest chapters.

Prominence's English quest and menu text is not in the pack. The install script takes it from the player's own files and puts it into the local `Prominence_RU_local`.
The script also puts there the pictures made from other people's textures: the firearms skill tree icons (from TaCZ's built-in gun pack; TaCZ assets are CC BY-NC-ND 4.0, derived files may not be shared) and the forge picture for the Alloy Forgery quest (Minecraft and Alloy Forgery textures).

`tools/` — translation tools: collecting strings, machine translation with fixes, building the pack, quest chapter generators and so on (see `tools/README.md`). They run from the `minecraft` folder of a translated instance.

⚠ `tools/mt.py` (machine translation) calls an **unofficial** Google Translate endpoint (`translate.googleapis.com`, `client=gtx`). It is not a public API: it may stop working or start refusing requests at any time. The finished translations are already in the pack; `mt.py` is only needed for new strings.

## How the translation was made

Machine translation and translation with AI assistance. There was no full proofreading: mistakes were fixed while playing the pack, so what the game shows often (quests, interface, the main mods) is checked better than rarely seen mods. Found a broken line? Open an issue.

| Source | What | Lang strings |
|---|---|---|
| `cl_*.json` | translation with AI assistance: quests, skill trees, menus, books, mod interfaces | ≈ 16,300 |
| `mt_cache.json` (`tools/mt.py`) | **machine translation** (Google Translate, unofficial endpoint) with automatic fixes | ≈ 18,900 |
| after `build.py` fixes | machine or AI translation changed automatically (abbreviations, numbers, terms) | ≈ 1,700 |
| `overrides.json`, `overrides_files/` | fixed by hand, in the repository: mod names, brands, proper names, Arcanus terms and its Compendium (67 files), Elite X attachments | 171 + `modnames.py` 158 |

The working dictionaries (`cl_*.json`, `mt_cache.json`) are not in the repository; the pack holds the finished result, and `tools/build.py --pack` rebuilds it exactly (see [tools/README.md](tools/README.md#rebuilding-the-pack)).

The translations are unofficial. If you are the author of a mod and object to its translation, open an issue in this repository (Issues tab) and it will be removed.
