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

## Releases

Changes pile up in `dev`; `main` gets them only with a release. The one exception: changes of documentation and CI alone (nothing in `pack/`, no jars, no core) may go to `main` without a release. Players' launchers read `pack/` from `main`, so everything else waits for a release.

- **Regular release**: once a week, or for a new base version of Prominence II. Only when `dev` has something for players.
- **Hotfix**: only when something is broken for players (the game does not start, the install or the update fails, a crash, a lost save, a quest that cannot be completed).
- **Everything in between is a pre-release** on GitHub. A pre-release never goes to CurseForge (the `Edition CurseForge` workflow uploads only full releases).

Porting to a new version of Prominence II and the release steps: [docs/PORTING.md](docs/PORTING.md).
