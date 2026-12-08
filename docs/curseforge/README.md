# CurseForge page materials (draft)

The page of the standalone translation mod (`mods-src/ru_translation`, mod id `prominence_ru`). Not published yet.

## Requirements / Требования

- EN: The mod is made for **Prominence II from CurseForge** (FTB Quests and FTB Library are already in that pack) or for use **together with our addon** (then the mod turns itself off and the addon's translation is used). The Modrinth version of Prominence II has no FTB mods and does not start without them.
- RU: Мод рассчитан на **Prominence II с CurseForge** (FTB Quests и FTB Library уже в сборке) или на работу **вместе с нашим аддоном** (тогда мод сам выключается и используется перевод аддона). Версия Prominence II с Modrinth не содержит модов FTB и без них не запускается.

## Known issues / Известные проблемы

Found in the in-game check of 1.0.0+4.1.11 (2026-12-08); to be fixed in a later version.

- EN: **Advancement titles stay in English** (chat "has reached the goal «[A Quest from S'kellak]»", toasts, the advancements screen). The addon translates them with a datapack that replaces the literal texts with translate keys (`prominence.adv.<md5>`, `resourcepack/tools/advancements.py`). A datapack is server data, so a client-only mod can't use it. The keys are already in the pack; the fix is a client mixin that looks up literal advancement texts by hash, like the quests.
- RU: **Названия достижений остаются на английском** (чат «достиг цели «[A Quest from S'kellak]»», всплывающие уведомления, экран достижений). Аддон переводит их датапаком, который заменяет текст на ключи перевода (`prominence.adv.<md5>`). Датапак — данные сервера, клиентский мод его использовать не может. Ключи в паке уже есть; исправление — клиентский миксин, который ищет текст достижения по хэшу, как у квестов.
- EN: **Quest title "Simply Swords!"** is shown as is: the translation keeps the mod's name on purpose (the same in the addon). To be decided whether to translate it.
- RU: **Название квеста «Simply Swords!»** не переведено: перевод намеренно оставляет название мода (так же в аддоне). Решим, переводить ли.
