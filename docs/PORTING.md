# Moving the addon to a new Prominence II version

**English** | [Русский](PORTING.ru.md)

Prominence II comes out about once a week. This is the procedure that moved the addon from 4.1.9 to 4.1.10 and is used for later versions: the same steps, the versions are parameters. Tools are in `scripts/port/` (and the existing `scripts/`, `resourcepack/tools/`); each prints what it would do and changes nothing without being asked.

**The base is always the Modrinth build** (project `EGs3lC8D`). The CurseForge archive of the same version is packed differently; hashes, `modrinth.index.json` and every check use the Modrinth `.mrpack`.

Paths below: `REF` = a folder for reference `.mrpack` files, `INST` = the `minecraft` folder of the translated instance (still on the old version until step 6).

## 1. Download and diff (read only)

```
python scripts/port/fetch_base.py --list
python scripts/port/fetch_base.py <new> --out REF
python scripts/port/diff_base.py REF/Prominence_v<old>.mrpack REF/Prominence_v<new>.mrpack --instance INST --out <work dir>
```

`diff_base.py` writes `diff_<old>_<new>.md/.json`: the Fabric Loader, index mods added / removed / updated (paired by Modrinth project), files moved between the index and overrides (and whether only the jar packaging changed), overrides added / removed / changed with the state of our copy (untouched / local / already new / missing), a 3-way key comparison of the configs we changed, strings and mixins of the jars in overrides, changed datapacks, quest chapters. Stop here and read it.

## 2. What it touches (read only)

- **Our mods:** every target in [FIXES.md](FIXES.md) whose mod was updated: is the mixin target still there (javap the new jar; the mixin reports in `logs/prominence_mixins_*.json` and the smooth "mixin check" line show it at run time).
- **A replaced or forked mod:** `python scripts/port/mod_refs.py OLD.jar NEW.jar` — ids, strings and data files the new jar dropped, and every place of the addon that still names them (our quest chapters, translations, datapacks).
- **Rebalances that show numbers:** for Spell Engine spells `python scripts/port/spell_text_numbers.py TWEAKS.zip MOD.jar --ru <our ru_ru.json>` lists numbers written into the text (placeholders like `{damage}` need nothing). For other mods compare the changed en_us strings from step 1 with our Russian.
- **The pack's loader:** the addon follows it (`pack/pack.toml` `[versions] fabric`, README).
- **Mods the pack now brings** that we add ourselves (MODS.md) or that do the same job (4.1.10: OBE vs our EBE).

## 3. Changes in the repository (on `dev`)

1. Pack: removed/replaced mods, `remove-list.json` reasons, `pack.toml` loader.
2. Base version: `python scripts/port/bump_base.py --old <old> --new <new> --id <Modrinth version id> --last <last release tag of the old base>` (dry run, then `--go`) changes the part after `+` of the `pack.toml` version, `BASE_VERSION` of the installer, README/README.ru (requirements, the pin list), CHANGES, remove-list comments, the `gen_mods_md.py` link and usage notes; then `scripts/gen_mods_md.py`. Bump the launcher `VERSION` in `Launcher.java` when its code changed (the base check counts).
3. Hand translations of changed texts go into `resourcepack/overrides.json` (one group per reason). Skill-tree and menu texts are keyed by the md5 of the English: put them under `prominence_addon`, `scripts/gen_addon_data.py` applies them. Since 4.1.12 the base keys its own skill trees (`{"translate": "prominence.skills.*"}`, English in its Paxi pack `Prominence Skill Trees.zip`): `gen_addon_data.py` gives each such key the Russian of the same English (the md5 key); a new English text needs its md5 key first. **Translation fixes go only into the base** (`overrides.json` and the rest of the repository), never into `editions/curseforge/`: the CurseForge edition is built from the base and its CI check fails on any translation or copied base code there.
4. Data against the new base: `PROMINENCE_MRPACK=<new> PROMINENCE_MC=INST [PROMINENCE_MC_OVERLAY=<dir>] python scripts/gen_addon_data.py`, then `scripts/gen_lang_mode.py`. While INST is still on the old version, a config the new base changed must stand in through the overlay (the new file with our keys), or its hunks would undo the pack's change. `patches.json` and `data_i18n.json` should not change for a quiet update.
5. **Our quest chapters** (Atlas, guides, bestiary...) are generated in the translated instance and `gen_addon_data.py` copies them from INST into the pack. A change to them (an item the new base dropped, a quest that no longer works) goes into the generator under `resourcepack/tools/` (e.g. `adventure_quests.py`) and, while INST is on the old version, by hand into the chapter under `pack/config/ftbquests/quests/chapters/` with its texts in `overrides.json` (`prominence_quests`, plus the `en_us` group for the English fallback). In step 6, before `gen_addon_data.py` runs again, run in INST, in this order: the chapter generator, `merge_chapters.py` (rebuilds the themed chapters from its cache), `quests.py config/ftbquests/quests ru_translation_tools/quest_en.json` (keys); start the game once so FTB Quests rewrites the files in its own form (`1L`, full icon objects); otherwise `gen_addon_data.py` copies the old chapter back over the pack. The temporary overrides then become stale (`build.py` reports them): remove them.
6. **Lite profile** (`pack/lite.json`): the FTB mods must be the versions of the new **official server pack** (CurseForge, "Serverpack For v<new>"): compare its `mods/ftb-*.jar` with `pack/mods/ftb-*.lite.pw.toml` (filename, sha1, CurseForge file id) and with the shared `ftb-teams`/`ftb-xmod-compat` entries; a lite mod must still register nothing and keep base mods that do (a base mod the new version adds to the remove-list gets `"lite": true` only if it registers nothing). Test: a local server from that pack + a lite client joins it (`.work/game.ps1 -Server`).
7. `python scripts/gen_keys.py --report` (new key bindings), `packwiz refresh`, `gen_lite.py` (the lite profile's index), `check_pack.py`, `check_overrides.py`.

## 4. New strings

A test instance of the new base has the new jars:

```
python scripts/port/make_test_instance.py <name> --mrpack REF/Prominence_v<new>.mrpack --prism <Prism folder> --launcher build/libs/prominence-addon.jar --pack http://localhost:8765/pack.toml
python scripts/port/new_strings.py INST/mods <Prism folder>/instances/<name>/minecraft/mods --ru pack/resourcepacks/Prominence_RU --skip <remove-list mod ids>
```

`new_strings.py` lists strings new or changed in updated jars that neither our pack nor the mod's own `ru_ru.json` translates; those go into `overrides.json`. New or changed quest text: key a copy of the new chapters with `quests.py` in a temp folder and translate the new keys (`prominence_quests` in `overrides.json`).

## 5. Tests

- A fresh instance of the new base (`make_test_instance.py`) plus the addon from a local `packwiz serve`: main menu in English and in Russian. The script sets `IgnoreJavaCompatibility=true`: without it Prism silently refuses Java 21.
- A player's update: an instance on the old base + the last release, the base updated as Prism does it (`python scripts/port/emulate_base_update.py <instance> OLD.mrpack NEW.mrpack --prism <Prism folder> --go`), then the new addon: removed mods leave, the remove-list keeps its mods out.
- A world check by a person when rendering changed (4.1.10: chests, beds, signs, bells).

## 6. The translated instance

Backup first (mods, config, defaultconfigs, resourcepacks, datapacks, ru_translation_tools, options.txt, instance.cfg, mmc-pack.json, the world without Distant Horizons LODs). Then file by file from the new `.mrpack`, never Prism's update button:

```
python scripts/port/apply_base.py --instance INST --old REF/Prominence_v<old>.mrpack --new REF/Prominence_v<new>.mrpack --diff <work>/diff_<old>_<new>.json --jars <test instance>/minecraft/mods --backup <backup dir> --version-id <Modrinth id> [--decisions decisions.json] [--go]
```

It stops on every config both sides changed until `decisions.json` says `keep`, `new` or `{"set": {key: value}}`; quests are keyed the same way as on players' machines; jars are sha512 checked. Then check `scripts/gen_addon_data.py`'s report: a NEW identifier replacement in `data_i18n` means the base changed a structure under our translated copy (4.1.11: Integrated Villages joints under our lore books): rebuild that copy (`lore_books.py`) and keep only the entries whose source changed. Enter a copy of the world, compare the player (inventory, XP, components, quest progress) and the log against an older session. Run our chapter generators in the instance (step 3.5: generator, `merge_chapters.py`, `quests.py`, one game start) before `gen_addon_data.py`. Then rebuild the translation from the instance (`scan.py` → `scan.json`, `scan2.py` → `todo.json`, `build.py --pack`): a second run must write 0 files.

## 7. Release

When to release (regular release, hotfix, pre-release): [CONTRIBUTING.md](../CONTRIBUTING.md#releases). A port to a new base is a regular release.

`pack.toml` version `<addon>+<base>`. **The addon number changes only when the translation or the addon itself changes** (a fix, new strings, our mods, the core): then it goes up (`1.4.3` → `1.4.4`, or `1.5.0` for bigger work) and the tag is `v<addon>`. A port that needed none of that changes only the part after `+` (`1.4.3+4.1.11` → `1.4.3+4.1.12`); the core and the launcher are still rebuilt (the version and `BASE_VERSION` are inside them) and released under the tag `v<addon>+<base>` (`v1.4.3+4.1.12`), so the old base keeps its own pin. The `+` in a tag is safe: GitHub release downloads and `raw.githubusercontent.com` links work with it both as is and as `%2B` (checked). `scripts/build_tools.py`; a pre-release with the changed jars, the core and the launcher; pack entries pointed at the release and checked against the downloaded assets; PR `dev` → `main`, CI; that tag on the merge; release made Latest. The CurseForge edition goes into the same release: `python editions/curseforge/build.py` (version = `pack.toml`), attach `editions/curseforge/build/prominence-ru-<version>.jar` and its `.sha256`; the `Edition CurseForge` workflow checks the hashes (the `.sha256` file and GitHub's asset digest) and the jar against the release's commit, and when the release is made Latest it uploads the same file to CurseForge; its changelog is `editions/curseforge/changelog/<version>.md` (translation only: no installer, pack or addon-only items; write it before the release), the release notes only if that file is missing (see `editions/curseforge/README.md`; the very first file by hand if the API does not take it before approval). Then a menu test of a fresh instance with the pack pinned to the merge commit.
