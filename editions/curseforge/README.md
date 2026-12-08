# CurseForge edition: translation only

**The base of the project is the addon** (the rest of this repository). This folder is a derived edition: the mod `prominence_ru`, one client-side jar with only the Russian translation, for players who install Prominence II from CurseForge and don't want the addon. It is built from the base and holds no translation of its own.

| Path | What it is |
|---|---|
| [edition.py](edition.py) | Makes the edition from the base and checks it (`--check`, `--check-jar`) |
| [build.py](build.py) | Builds `build/prominence-ru-<addon>+<base>.jar` and its `.sha256` (needs a Prominence II instance, like `mods-src/`) |
| [src/](src) | Only the glue of a standalone mod: entrypoint, turning itself off next to the addon, FancyMenu texts at runtime |
| [resources/](resources) | `fabric.mod.json` (version filled in at build), the mixin list |
| [page/](page) | The CurseForge page: description, icon, banner, screenshots, form checklist |

## What comes from the base

- **Translation:** `pack/resourcepacks/Prominence_RU` and `Prominence_RU_guides`, which `resourcepack/tools/build.py --pack` writes from `resourcepack/overrides.json` and the rest of the base. Menu tips: `pack/prominence-addon/data_i18n.json`.
- **Code:** the hash translators of quests and skills and the text fixes are generated at build time from `mods-src/perf_fixes` (the list is `SHARED` in `edition.py`): same code, package `prominence.ru`, mod id `prominence_ru`.
- **Version:** the addon's, from `pack/pack.toml` (`1.5.1+4.1.11`). The jar is released with the addon, as one more file of the same GitHub release.

## Rule

**Translation fixes go only into the base** (`resourcepack/overrides.json` and the rest of the base), never into this folder. The same for the shared code: change `mods-src/perf_fixes`, the edition picks it up on the next build. `edition.py --check` (CI) fails when this folder holds a language file, an overrides file or a copy of a base class.

## Build and release

```
set PROMINENCE_MC=<instance>/minecraft
python editions/curseforge/build.py
python editions/curseforge/edition.py --check-jar editions/curseforge/build/prominence-ru-<version>.jar
```

The jar goes into the addon's release (see `docs/PORTING.md`, Release). The `Edition CurseForge` workflow downloads it from the published release and checks it against the release's commit. Upload to CurseForge: by hand for now; a CI step with a repository secret comes later.

Bugs and translation mistakes: [issues of this repository](https://github.com/DoShyRaGg/prominence2-ru-addon/issues), for the addon and the edition alike.

---

# Редакция для CurseForge: только перевод

**Основа проекта — аддон** (весь остальной репозиторий). Эта папка — производная редакция: мод `prominence_ru`, один клиентский jar только с русским переводом, для тех, кто ставит Prominence II с CurseForge и не хочет аддон. Он собирается из основы и своего перевода не содержит.

- **Перевод** берётся из `pack/resourcepacks/Prominence_RU` и `Prominence_RU_guides` (их пишет `resourcepack/tools/build.py --pack` из `resourcepack/overrides.json` и остальной основы), подсказки меню — из `pack/prominence-addon/data_i18n.json`.
- **Код** перевода квестов и навыков по хэшу и текстовые исправления генерируются при сборке из `mods-src/perf_fixes` (список `SHARED` в `edition.py`). В `src/` только связующий код отдельного мода.
- **Версия** — версия аддона из `pack/pack.toml` (`1.5.1+4.1.11`). Jar выходит вместе с аддоном, отдельным файлом в том же релизе GitHub.

**Правило:** правки перевода — только в основе (`resourcepack/overrides.json` и т.д.), никогда в этой папке. Общий код тоже правится в `mods-src/perf_fixes`. `edition.py --check` (CI) падает, если здесь появится языковой файл, файл overrides или копия класса основы.

Ошибки и баги — в [issues этого репозитория](https://github.com/DoShyRaGg/prominence2-ru-addon/issues), и для аддона, и для редакции.
