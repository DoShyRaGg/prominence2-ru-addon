# CurseForge page materials

The page of the CurseForge edition (mod `prominence_ru`, see [../README.md](../README.md)): a translation-only edition built from the addon, which stays the base of the project. The project on CurseForge is created by the repository owner by hand; this folder has everything the form asks for.

| File | What it is |
|---|---|
| [description.md](description.md) | Page description, EN then RU, ready to paste (CurseForge editor → Markdown) |
| [icon.png](icon.png) | Project icon, 400×400: pixel art drawn by `make_images.py` (an eldritch tome with an eye, tentacles, «RU») |
| [banner.png](banner.png) | Banner at the top of the description, 1600×400: an in-game screenshot of the pack (no HUD) with the title |
| [make_images.py](make_images.py) | Makes both (Pillow, Windows fonts); `python make_images.py <minecraft/screenshots>` also rebuilds the banner |
| [screenshots/](screenshots) | Gallery images |

The banner in `description.md` is linked from `main` on GitHub (a draft: the link breaks if the file ever moves). On the page, upload `banner.png` to the project (description editor → image upload, or the gallery) and replace the link with CurseForge's own. Paste the description in **Markdown** mode and check the preview before saving.

No AI-made images anywhere on the page: the icon is drawn by code, the banner and the gallery are real screenshots. / Никаких ИИ-картинок на странице: иконка нарисована кодом, баннер и галерея — настоящие скриншоты.

## Requirements / Требования

- EN: The mod is made for **Prominence II from CurseForge** (FTB Quests and FTB Library are already in that pack) or for use **together with our addon** (then the mod turns itself off and the addon's translation is used). The Modrinth version of Prominence II has no FTB mods and does not start without them.
- RU: Мод рассчитан на **Prominence II с CurseForge** (FTB Quests и FTB Library уже в сборке) или на работу **вместе с нашим аддоном** (тогда мод сам выключается и используется перевод аддона). Версия Prominence II с Modrinth не содержит модов FTB и без них не запускается.

## Checklist for the project form / Чек-лист формы проекта

Project (Create Project):

- [ ] Project type / Тип: **Mods** (Minecraft Java). Not a resource pack: the jar has code (mixins).
- [ ] Name / Название: `Prominence II RU — Russian Translation`. English only (CurseForge rule: names in English); no ™, no pack logo. «Русификатор» goes into the summary.
- [x] Summary / Краткое описание (the form requires English only): `Unofficial Russian translation: mods, quests, skill trees. Works on servers.` «Русификатор» stays in the description.
- [ ] Description / Описание: paste [description.md](description.md) in Markdown mode, preview; banner uploaded to CurseForge (see above).
- [ ] Icon / Иконка: [icon.png](icon.png).
- [ ] Categories / Категории: main **Miscellaneous**; extra **Utility & QoL** and **Fabric** if the form offers them. The CurseForge site was behind a bot check, so the names were not checked: pick the closest ones in the form. Do not pick categories of other mods' content (Adventure, Magic and so on).
- [ ] License / Лицензия: **MIT License** (the licence of the jar's code; the translation inside it is CC BY-NC-SA 4.0, as the description says).
- [ ] Source / Исходники: `https://github.com/DoShyRaGg/prominence2-ru-addon`
- [ ] Issues / Баг-трекер: `https://github.com/DoShyRaGg/prominence2-ru-addon/issues` (issues are taken on GitHub only; the description says so at the top)
- [ ] Gallery / Галерея: the images from [screenshots/](screenshots) (titles below).

First file (Upload File):

- [ ] File / Файл: `prominence-ru-<addon>+<base>.jar` from the addon's GitHub release (the first one: the next addon release, e.g. `prominence-ru-1.5.1+4.1.11.jar`). Never a local build that is not in a release.
- [ ] Display name / Название файла: `prominence-ru <addon>+<base>` (e.g. `prominence-ru 1.5.1+4.1.11`)
- [ ] Release type / Тип: **Release**.
- [ ] Game version / Версия игры: **1.20.1**; mod loader **Fabric**; Java **17**; environment **Client**.
- [ ] Relations / Зависимости: **Fabric API** — required. Nothing else: the other mods it works with are already in the pack.
- [ ] Changelog / Изменения (required for every file): the translation part of the addon's release notes, plus a link to that release. From then on the `Edition CurseForge` workflow uploads every release's file itself with the release notes as the changelog. First file: `First release: the translation of addon <version>, Prominence II 4.1.11.` / `Первый выпуск: перевод аддона <версия>, Prominence II 4.1.11.`

Project created 2026-12-08: id **1862110** (repository variable `CURSEFORGE_PROJECT_ID` set), [author page](https://authors.curseforge.com/#/projects/1862110); the first file `prominence-ru-1.5.1+4.1.11.jar` was uploaded by hand and is under review. Note: the hand-made file is tagged Client and Server, the CI upload tags Client only (the mod is client-side). After approval: put the public CurseForge link into the «Also on CurseForge» section of README (EN/RU).

## Gallery / Скриншоты

No logos of the pack or of other projects. Our own content of the addon (mounts chapter, gun skill trees) is not in the mod, so `docs/images/quest_ru.jpg` and `skills_ru.jpg` do not fit.

| File | Title EN / RU |
|---|---|
| `screenshots/quest_book_ru.jpg` | A quest of the pack in Russian / Квест сборки на русском |
| `screenshots/skills_ru.jpg` | Skill tree with a skill tooltip / Дерево навыков с подсказкой навыка |
| `screenshots/quest_tracker_ru.jpg` | Quest tracker in Russian / Трекер квестов на русском |
| `screenshots/ae2_guide_ru.jpg` | AE2 guide in Russian / Справочник AE2 на русском |

## Known issues / Известные проблемы

Found in the in-game check of the first build (2026-12-08); to be fixed in a later version.

- EN: **Advancement titles stay in English** (chat "has reached the goal «[A Quest from S'kellak]»", toasts, the advancements screen). The addon translates them with a datapack that replaces the literal texts with translate keys (`prominence.adv.<md5>`, `resourcepack/tools/advancements.py`). A datapack is server data, so a client-only mod can't use it. The keys are already in the pack; the fix is a client mixin that looks up literal advancement texts by hash, like the quests.
- RU: **Названия достижений остаются на английском** (чат «достиг цели «[A Quest from S'kellak]»», всплывающие уведомления, экран достижений). Аддон переводит их датапаком, который заменяет текст на ключи перевода (`prominence.adv.<md5>`). Датапак — данные сервера, клиентский мод его использовать не может. Ключи в паке уже есть; исправление — клиентский миксин, который ищет текст достижения по хэшу, как у квестов.
- EN: **The Simply Swords chapter is out of date in the pack itself.** Prominence II 4.1.11 removes the gems and sockets (`config/item_obliterator.json5` lists `runefused_gem` and `netherfused_gem`; `config/simplyswords/general.toml` has `enableUniqueGemSockets = false`), but the original English quests still talk about them: "One of Many Sockets!", "Runefused Gems and Netherfused Gems", "discovering sockets", and the Runic Forge quest gives a `runefused_gem` as a reward. Our translation follows that text. Also "Sockets" was translated as «гнёзда», and the title "Simply Swords!" was kept as the mod's name. To do: rewrite the Russian lines of this chapter to match the game (no gems) and check the rest of the chapter.
- RU: **Глава Simply Swords устарела в самой сборке.** Prominence II 4.1.11 убирает самоцветы и гнёзда (`item_obliterator.json5`: `runefused_gem`, `netherfused_gem`; `enableUniqueGemSockets = false`), а оригинальные английские квесты всё ещё про них: «One of Many Sockets!», «Runefused/Netherfused Gems», «discovering sockets», а квест Рунической кузни даёт в награду `runefused_gem`. Наш перевод повторяет этот текст; кроме того, «Sockets» переведено как «гнёзда», а название «Simply Swords!» оставлено названием мода. Сделать: переписать русские строки главы под то, что есть в игре (без самоцветов), и проверить остальную главу.
- EN: **Text pictures in the first quest chapter stay in English** ("PROMINENCE IS A MODPACK FOR EVERYONE…", "THE BASICS", "STORAGE"): they are images (textures), not text, and the Russian pack has no translated textures (the same in the addon). To do: draw Russian versions of these textures.
- RU: **Надписи-картинки в первой главе квестов остаются на английском** («PROMINENCE IS A MODPACK FOR EVERYONE…», «THE BASICS», «STORAGE»): это изображения (текстуры), а не текст, а в русском паке переведённых текстур нет (так же в аддоне). Сделать: нарисовать русские версии этих текстур.
