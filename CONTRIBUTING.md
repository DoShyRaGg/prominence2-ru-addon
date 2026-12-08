[Русский](CONTRIBUTING.ru.md)

# Contributing

**The base of the project is the addon:** this repository without `editions/`. Translation, overrides, mixins and the addon's mods live there. `editions/curseforge/` is a derived edition (the translation-only mod `prominence_ru` for CurseForge): it is built from the base and is never edited for the translation.

## Where a change goes

| Change | Where |
|---|---|
| A wrong or missing translation | `resourcepack/overrides.json` (one group per reason), then `resourcepack/tools/build.py --pack` |
| Quest, skill-tree or menu text (keyed by the md5 of the English) | `resourcepack/overrides.json`, group `prominence_addon` / `prominence_quests` |
| Code that translates or fixes texts (hash translators, broken language files) | `mods-src/perf_fixes` |
| Only how the CurseForge mod is packaged (its entrypoint, its page) | `editions/curseforge/` |

**Translation fixes go only into the base, never into `editions/curseforge/`.** CI (`editions/curseforge/edition.py --check`) fails when that folder holds a language file, an overrides file or a copy of a base class.

## Bugs and mistakes

Open an [issue](https://github.com/DoShyRaGg/prominence2-ru-addon/issues), for the addon and for the CurseForge edition alike. Pull requests go to `dev`; `main` takes pull requests from `dev` only.

Porting to a new version of Prominence II and releasing: [docs/PORTING.md](docs/PORTING.md).
