"""MODS.md (English) and MODS.ru.md (Russian) from the packwiz metadata: what the addon adds, updates, removes and what
must be downloaded by hand.
  python scripts/gen_mods_md.py"""
import glob, json, os, tomllib

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
PACK = os.path.join(ROOT, 'pack')
# libraries among the added mods (other mods need them; nothing to see in game)
LIBS = {'biolith', 'corgilib', 'data-anchor', 'enhanced-celestials-2-core', 'ftb-library-fabric', 'glitchcore', 'hybrid-api', 'inline',
        'kambrik', 'libipn', 'modonomicon', 'mru', 'paucal', 'platform', 'revelationary', 'rpl', 'sparkweave',
        'fzzy-config'}
UPDATED = {'fzzy-config': '0.7.0 → 0.7.7'}
OWN = 'own'

T = {
    'en': dict(
        title='# Mods and files of the addon', switch='**English** | [Русский](MODS.ru.md)',
        intro='Generated from the packwiz metadata (`python scripts/gen_mods_md.py`). The base is the original '
              '[Prominence II: Hasturian Era 4.1.9](https://www.curseforge.com/minecraft/modpacks/prominence-2-hasturian-era); '
              'its own mods are not listed here.',
        own='## Our mods', own_head='| Mod | File | Side |', own_note='Sources in `mods-src/`, files in Releases.',
        added='## Added mods', libs='## Added libraries', count='{n} in total.', head='| Mod | File | Source |',
        updated='## Updated', upd_head='| Mod | Version | Source |',
        upd_note='The install script moves the base pack\'s old jar into `mods-disabled/`.',
        removed='## Removed from the base pack', rem_note='The install script moves their jars into `mods-disabled/` (nothing is deleted).',
        rem_head='| modid | Why |', reason='reason_en',
        sections=(('tacz', '## TaCZ gun packs'), ('shaderpacks', '## Shaders'), ('config/paxi/datapacks', '## Third-party datapacks'),
                  ('config/paxi/resourcepacks', '## Third-party resource packs')),
        what_head='| What | File | Source |', this_repo='this repository (Releases)',
        manual='## Manual downloads',
        man_note='Their authors excluded these files from the CurseForge API, so packwiz cannot download them. '
                 'Download the file from its page and put it into the given folder of the game.',
        man_head='| What | File | Folder | Link |', file_page='file page', out='MODS.md'),
    'ru': dict(
        title='# Моды и файлы аддона', switch='[English](MODS.md) | **Русский**',
        intro='Список собран из метаданных packwiz (`python scripts/gen_mods_md.py`). Базовая сборка — оригинальная '
              '[Prominence II: Hasturian Era 4.1.9](https://www.curseforge.com/minecraft/modpacks/prominence-2-hasturian-era); '
              'её моды сюда не входят.',
        own='## Наши моды', own_head='| Мод | Файл | Сторона |', own_note='Исходники — `mods-src/`, файлы — в Releases.',
        added='## Добавленные моды', libs='## Добавленные библиотеки', count='{n} шт.', head='| Мод | Файл | Источник |',
        updated='## Обновлённые', upd_head='| Мод | Версия | Источник |',
        upd_note='Старый jar базовой сборки скрипт установки переносит в `mods-disabled/`.',
        removed='## Убранные из базовой сборки', rem_note='Скрипт установки переносит их jar в `mods-disabled/` (не удаляет).',
        rem_head='| modid | Почему |', reason='reason',
        sections=(('tacz', '## Ганпаки TaCZ'), ('shaderpacks', '## Шейдеры'), ('config/paxi/datapacks', '## Чужие датапаки'),
                  ('config/paxi/resourcepacks', '## Чужие ресурс-паки')),
        what_head='| Что | Файл | Источник |', this_repo='этот репозиторий (Releases)',
        manual='## Скачать вручную',
        man_note='Автор исключил эти файлы из API CurseForge, поэтому packwiz не может их скачать. '
                 'Скачайте файл со страницы и положите в указанную папку игры.',
        man_head='| Что | Файл | Папка | Ссылка |', file_page='страница файла', out='MODS.ru.md'),
}


def rows(folder):
    out = []
    for f in sorted(glob.glob(os.path.join(PACK, folder, '*.pw.toml'))):
        t = tomllib.load(open(f, 'rb'))
        slug = os.path.basename(f)[:-len('.pw.toml')]
        up = t.get('update', {})
        if 'modrinth' in up:
            link, src = f"https://modrinth.com/project/{up['modrinth']['mod-id']}", 'Modrinth'
        elif 'curseforge' in up:
            link, src = f"https://www.curseforge.com/projects/{up['curseforge']['project-id']}", 'CurseForge'
        else:
            link, src = t['download']['url'].rsplit('/', 1)[0].replace('/releases/download/', '/releases/tag/'), OWN
        out.append((t['name'], slug, t['filename'], t.get('side', 'both'), src, link))
    return out


mods = rows('mods')
own = [r for r in mods if r[4] == OWN]
ext = [r for r in mods if r[4] != OWN]
rl = json.load(open(os.path.join(PACK, 'prominence-addon', 'remove-list.json'), encoding='utf-8'))
man = json.load(open(os.path.join(ROOT, 'docs', 'manual-downloads.json'), encoding='utf-8'))['files']
for lang, t in T.items():
    src = lambda s: t['this_repo'] if s == OWN else s  # noqa: E731
    L = [t['title'], '', t['switch'], '', t['intro'], '', t['own'], '', t['own_head'], '|---|---|---|']
    L += [f'| {n} | `{fn}` | {side} |' for n, s, fn, side, sr, link in own]
    L += ['', t['own_note'], '']
    for title, pick in ((t['added'], lambda s: s not in LIBS), (t['libs'], lambda s: s in LIBS and s not in UPDATED)):
        sel = [r for r in ext if pick(r[1])]
        L += [title, '', t['count'].format(n=len(sel)), '', t['head'], '|---|---|---|']
        L += [f'| [{n}]({link}) | `{fn}` | {src(sr)} |' for n, s, fn, side, sr, link in sel] + ['']
    L += [t['updated'], '', t['upd_head'], '|---|---|---|']
    L += [f'| [{n}]({link}) | {UPDATED[s]} | {src(sr)} |' for n, s, fn, side, sr, link in ext if s in UPDATED]
    L += ['', t['upd_note'], '', t['removed'], '', t['rem_note'], '', t['rem_head'], '|---|---|']
    L += [f"| `{r['modid']}` | {r[t['reason']]} |" for r in rl['remove']] + ['']
    for folder, title in t['sections']:
        sel = rows(folder)
        if sel:
            L += [title, '', t['what_head'], '|---|---|---|'] + [f'| [{n}]({link}) | `{fn}` | {src(sr)} |' for n, s, fn, side, sr, link in sel] + ['']
    L += [t['manual'], '', t['man_note'], '', t['man_head'], '|---|---|---|---|']
    L += [f"| {m['name']} | `{m['file']}` | `{m['folder']}/` | [{t['file_page']}]({m['url']}) |" for m in man]
    open(os.path.join(ROOT, t['out']), 'w', encoding='utf-8', newline='\n').write('\n'.join(L) + '\n')
    print(t['out'] + ':', len(own), 'own,', len(ext), 'external mods,', len(man), 'manual')
