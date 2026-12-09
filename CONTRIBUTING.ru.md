[English](CONTRIBUTING.md)

# Как вносить правки

**Основа проекта — аддон:** этот репозиторий без `editions/`. Перевод, overrides, миксины и моды аддона живут там. `editions/curseforge/` — производная редакция (мод `prominence_ru` только с переводом для CurseForge): она собирается из основы, и перевод в ней никогда не правится.

## Куда идёт правка

| Правка | Куда |
|---|---|
| Неверный или пропущенный перевод | `resourcepack/overrides.json` (одна группа на причину), затем `resourcepack/tools/build.py --pack` |
| Тексты квестов, деревьев навыков, меню (ключ — md5 английского) | `resourcepack/overrides.json`, группа `prominence_addon` / `prominence_quests` |
| Код, который переводит или чинит тексты (перевод по хэшу, сломанные языковые файлы) | `mods-src/perf_fixes` |
| Только упаковка мода для CurseForge (его точка входа, его страница) | `editions/curseforge/` |

**Правки перевода — только в основе, никогда в `editions/curseforge/`.** CI (`editions/curseforge/edition.py --check`) падает, если в этой папке появится языковой файл, файл overrides или копия класса основы.

## Ошибки и баги

Открывайте [issue](https://github.com/DoShyRaGg/prominence2-ru-addon/issues) — и для аддона, и для редакции CurseForge. Pull request'ы — в `dev`; `main` принимает pull request'ы только из `dev`.

## Релизы

Правки копятся в `dev`; в `main` они попадают только с релизом.

- **Обычный релиз** — раз в неделю или под новую версию базы Prominence II. Только если в `dev` есть что-то для игроков.
- **Хотфикс** — только при поломке у игроков (игра не запускается, не ставится или не обновляется аддон, краш, потеря сохранения, квест нельзя пройти).
- **Всё промежуточное — pre-release** на GitHub. На CurseForge pre-release не уходит (workflow `Edition CurseForge` загружает только полные релизы).

Переезд на новую версию Prominence II и шаги выпуска релиза: [docs/PORTING.ru.md](docs/PORTING.ru.md).
