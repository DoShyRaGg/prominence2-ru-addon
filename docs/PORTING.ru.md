# Переезд аддона на новую версию Prominence II

[English](PORTING.md) | **Русский**

Prominence II выходит примерно раз в неделю. Это процедура, по которой аддон переехал с 4.1.9 на 4.1.10 и переезжает дальше: шаги те же, версии — параметры. Инструменты лежат в `scripts/port/` (и в уже существующих `scripts/`, `resourcepack/tools/`); каждый показывает, что сделает, и ничего не меняет без явного запроса.

**База — всегда сборка с Modrinth** (проект `EGs3lC8D`). Архив той же версии с CurseForge упакован иначе; хэши, `modrinth.index.json` и все проверки — по `.mrpack` с Modrinth.

Пути ниже: `REF` — папка с эталонными `.mrpack`, `INST` — папка `minecraft` переведённого инстанса (на старой версии до шага 6).

## 1. Скачать и сравнить (только чтение)

```
python scripts/port/fetch_base.py --list
python scripts/port/fetch_base.py <новая> --out REF
python scripts/port/diff_base.py REF/Prominence_v<старая>.mrpack REF/Prominence_v<новая>.mrpack --instance INST --out <рабочая папка>
```

`diff_base.py` пишет `diff_<старая>_<новая>.md/.json`: Fabric Loader, моды индекса — добавлены / убраны / обновлены (пары по проекту Modrinth), файлы, переехавшие между индексом и overrides (и поменялась ли только упаковка jar), overrides — добавлены / убраны / изменены с состоянием нашей копии (не трогали / наша правка / уже новая / нет), сверка трёх версий по ключам для конфигов, которые мы меняли, строки и миксины jar из overrides, изменённые датапаки, главы квестов. Здесь остановиться и прочитать.

## 2. Что это задевает (только чтение)

- **Наши моды:** каждая цель из [FIXES.ru.md](FIXES.ru.md), чей мод обновился: на месте ли цель миксина (javap нового jar; в игре — отчёты `logs/prominence_mixins_*.json` и строка «mixin check» smooth).
- **Заменённый мод или форк:** `python scripts/port/mod_refs.py OLD.jar NEW.jar` — id, строки и файлы данных, которых нет в новом jar, и каждое место аддона, которое их ещё упоминает (наши главы квестов, переводы, датапаки).
- **Ребаланс с числами в тексте:** для заклинаний Spell Engine `python scripts/port/spell_text_numbers.py TWEAKS.zip MOD.jar --ru <наш ru_ru.json>` покажет числа, вписанные в текст (подстановки вроде `{damage}` ничего не требуют). Для других модов — сверить изменённые строки en_us из шага 1 с нашим русским.
- **Загрузчик сборки:** аддон следует ему (`pack/pack.toml` `[versions] fabric`, README).
- **Моды, которые теперь приносит сборка,** а мы добавляем сами (MODS.ru.md) или которые делают то же самое (4.1.10: OBE против нашего EBE).

## 3. Правки в репозитории (в `dev`)

1. Пак: убранные/заменённые моды, причины в `remove-list.json`, загрузчик в `pack.toml`.
2. Версия базы: `python scripts/port/bump_base.py --old <старая> --new <новая> --id <id версии на Modrinth> --last <тег последнего релиза старой базы>` (сначала без `--go`) меняет часть после `+` в версии `pack.toml`, `BASE_VERSION` установщика, README/README.ru (требования, список закрепления), CHANGES, комментарии remove-list, ссылку в `gen_mods_md.py` и подсказки по запуску; затем `scripts/gen_mods_md.py`. `VERSION` лаунчера в `Launcher.java` поднять, если поменялся его код (проверка базы тоже считается).
3. Ручные переводы изменившихся текстов — в `resourcepack/overrides.json` (одна группа на причину). Тексты деревьев навыков и меню ключуются md5 английского: их — в `prominence_addon`, их применяет `scripts/gen_addon_data.py`. С 4.1.12 база сама ключует свои деревья навыков (`{"translate": "prominence.skills.*"}`, английский — в её Paxi-паке `Prominence Skill Trees.zip`): `gen_addon_data.py` даёт каждому такому ключу русский того же английского (md5-ключ); новому английскому тексту сначала нужен свой md5-ключ. **Правки перевода — только в основе** (`overrides.json` и остальной репозиторий), никогда в `editions/curseforge/`: редакция для CurseForge собирается из основы, и её проверка в CI падает на любом переводе или скопированном коде основы там.
4. Данные под новую базу: `PROMINENCE_MRPACK=<новая> PROMINENCE_MC=INST [PROMINENCE_MC_OVERLAY=<папка>] python scripts/gen_addon_data.py`, затем `scripts/gen_lang_mode.py`. Пока INST на старой версии, конфиг, который поменяла новая база, подставляется через overlay (новый файл с нашими ключами), иначе его hunks отменят изменение сборки. При спокойном обновлении `patches.json` и `data_i18n.json` не меняются.
5. **Наши главы квестов** («Атлас», гайды, бестиарий...) генерируются в переведённом инстансе, а `gen_addon_data.py` копирует их из INST в пак. Правка в них (предмет, который новая база убрала, квест, который больше не выполняется) идёт в генератор в `resourcepack/tools/` (например `adventure_quests.py`) и, пока INST на старой версии, вручную в главу в `pack/config/ftbquests/quests/chapters/`, а её тексты — в `overrides.json` (`prominence_quests` и группа `en_us` для английского запасного текста). На шаге 6, до нового запуска `gen_addon_data.py`, прогнать в INST по порядку: генератор главы, `merge_chapters.py` (пересобирает тематические главы из своего кэша), `quests.py config/ftbquests/quests ru_translation_tools/quest_en.json` (ключи); один раз запустить игру, чтобы FTB Quests переписал файлы в свой вид (`1L`, полные объекты иконок); иначе `gen_addon_data.py` скопирует старую главу обратно в пак. Временные overrides после этого станут лишними (`build.py` о них сообщит) — убрать.
6. **Профиль lite** (`pack/lite.json`): моды FTB должны быть в версиях нового **официального серверного пака** (CurseForge, «Serverpack For v<новая>»): сравните его `mods/ftb-*.jar` с `pack/mods/ftb-*.lite.pw.toml` (имя файла, sha1, id файла на CurseForge) и с общими записями `ftb-teams`/`ftb-xmod-compat`; мод в lite по-прежнему ничего не регистрирует и не убирает моды базы, которые регистрируют (мод базы, который новая версия добавляет в remove-list, получает `"lite": true`, только если ничего не регистрирует). Проверка: локальный сервер из этого пака + lite-клиент заходит на него (`.work/game.ps1 -Server`).
7. `python scripts/gen_keys.py --report` (новые клавиши), `packwiz refresh`, `gen_lite.py` (индекс профиля lite), `check_pack.py`, `check_overrides.py`.

## 4. Новые строки

У тестового инстанса новой базы новые jar:

```
python scripts/port/make_test_instance.py <имя> --mrpack REF/Prominence_v<новая>.mrpack --prism <папка Prism> --launcher build/libs/prominence-addon.jar --pack http://localhost:8765/pack.toml
python scripts/port/new_strings.py INST/mods <папка Prism>/instances/<имя>/minecraft/mods --ru pack/resourcepacks/Prominence_RU --skip <modid из remove-list>
```

`new_strings.py` показывает строки, новые или изменённые в обновлённых jar, которых нет ни в нашем паке, ни в собственном `ru_ru.json` мода; их — в `overrides.json`. Новый или изменённый текст квестов: прогнать копию новых глав через `quests.py` во временной папке и перевести новые ключи (`prominence_quests` в `overrides.json`).

## 5. Тесты

- Свежий инстанс новой базы (`make_test_instance.py`) плюс аддон с локального `packwiz serve`: главное меню на английском и на русском. Скрипт ставит `IgnoreJavaCompatibility=true`: без него Prism молча не запускает Java 21.
- Обновление игрока: инстанс на старой базе + последний релиз, база обновлена так, как это делает Prism (`python scripts/port/emulate_base_update.py <инстанс> OLD.mrpack NEW.mrpack --prism <папка Prism> --go`), затем новый аддон: убранные моды уходят, remove-list держит свои моды выключенными.
- Проверка в мире человеком, если менялся рендер (4.1.10: сундуки, кровати, таблички, колокола).

## 6. Переведённый инстанс

Сначала бэкап (mods, config, defaultconfigs, resourcepacks, datapacks, ru_translation_tools, options.txt, instance.cfg, mmc-pack.json, мир без LOD Distant Horizons). Потом по файлам из нового `.mrpack`, никогда не кнопкой обновления Prism:

```
python scripts/port/apply_base.py --instance INST --old REF/Prominence_v<старая>.mrpack --new REF/Prominence_v<новая>.mrpack --diff <рабочая>/diff_<старая>_<новая>.json --jars <тестовый инстанс>/minecraft/mods --backup <папка бэкапа> --version-id <id на Modrinth> [--decisions decisions.json] [--go]
```

Скрипт останавливается на каждом конфиге, который поменяли обе стороны, пока `decisions.json` не скажет `keep`, `new` или `{"set": {ключ: значение}}`; квесты ключуются так же, как у игроков; jar сверяются по sha512. Затем посмотреть отчёт `scripts/gen_addon_data.py`: НОВАЯ замена идентификатора в `data_i18n` значит, что база поменяла структуру под нашей переведённой копией (4.1.11: соединения Integrated Villages под нашими книгами-лором) — пересобрать копию (`lore_books.py`) и взять из неё только файлы, у которых поменялся исходник. Вход в копию мира, сравнение игрока (инвентарь, опыт, компоненты, прогресс квестов) и лога с прошлой сессией. Прогнать в инстансе генераторы наших глав (шаг 3.5: генератор, `merge_chapters.py`, `quests.py`, один запуск игры) до `gen_addon_data.py`. Затем пересборка перевода из инстанса (`scan.py` → `scan.json`, `scan2.py` → `todo.json`, `build.py --pack`): повторный запуск должен писать 0 файлов.

## 7. Релиз

Когда выпускать (обычный релиз, хотфикс, pre-release): [CONTRIBUTING.ru.md](../CONTRIBUTING.ru.md#релизы). Переезд на новую базу — обычный релиз.

Версия в `pack.toml` — `<аддон>+<база>`. **Номер аддона меняется, только когда меняется перевод или сам аддон** (исправление, новые строки, наши моды, ядро): тогда он растёт (`1.4.3` → `1.4.4`, или `1.5.0` для большой работы), тег — `v<аддон>`. Если переезд ничего такого не потребовал, меняется только часть после `+` (`1.4.3+4.1.11` → `1.4.3+4.1.12`); ядро и лаунчер всё равно пересобираются (в них версия и `BASE_VERSION`) и выходят под тегом `v<аддон>+<база>` (`v1.4.3+4.1.12`), чтобы у старой базы осталось своё закрепление. `+` в теге ссылки не ломает: скачивание из релиза и ссылки `raw.githubusercontent.com` работают и с `+` как есть, и с `%2B` (проверено). `scripts/build_tools.py`; предрелиз с изменившимися jar, ядром и лаунчером; записи пака переведены на релиз и сверены со скачанными ассетами; PR `dev` → `main`, CI; этот тег на мерж; релиз Latest. Редакция для CurseForge идёт в тот же релиз: `python editions/curseforge/build.py` (версия = `pack.toml`), приложить `editions/curseforge/build/prominence-ru-<версия>.jar` и его `.sha256`; workflow `Edition CurseForge` сверит хэши (файл `.sha256` и digest ассета на GitHub) и сам jar с коммитом релиза, а когда релиз станет Latest, загрузит этот же файл на CurseForge с заметками релиза как списком изменений (см. `editions/curseforge/README.md`; самый первый файл — вручную, если API не принимает его до одобрения). Затем тест до меню свежего инстанса с паком, закреплённым на мерж-коммите.
