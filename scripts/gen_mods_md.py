"""MODS.md from the packwiz metadata: what the addon adds, updates, removes and what must be downloaded by hand.
  python scripts/gen_mods_md.py"""
import glob, json, os, tomllib

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
PACK = os.path.join(ROOT, 'pack')
# libraries among the added mods (other mods need them; nothing to see in game)
LIBS = {'biolith', 'corgilib', 'data-anchor', 'enhanced-celestials-2-core', 'ftb-library-fabric', 'glitchcore', 'hybrid-api', 'inline',
        'kambrik', 'libipn', 'modonomicon', 'mru', 'paucal', 'platform', 'revelationary', 'rpl', 'sparkweave',
        'fzzy-config'}
UPDATED = {'fzzy-config': '0.7.0 → 0.7.7'}


def rows(folder):
    out = []
    for f in sorted(glob.glob(os.path.join(PACK, folder, '*.pw.toml'))):
        t = tomllib.load(open(f, 'rb'))
        slug = os.path.basename(f)[:-len('.pw.toml')]
        up = t.get('update', {})
        if 'modrinth' in up:
            link = f"https://modrinth.com/project/{up['modrinth']['mod-id']}"
            src = 'Modrinth'
        elif 'curseforge' in up:
            link = f"https://www.curseforge.com/projects/{up['curseforge']['project-id']}"
            src = 'CurseForge'
        else:
            link = t['download']['url'].rsplit('/', 1)[0].replace('/releases/download/', '/releases/tag/')
            src = 'этот репозиторий (Releases)'
        out.append((t['name'], slug, t['filename'], t.get('side', 'both'), src, link))
    return out


L = ['# Моды и файлы аддона', '',
     'Список собран из метаданных packwiz (`python scripts/gen_mods_md.py`). Базовая сборка — оригинальная '
     '[Prominence II: Hasturian Era 4.1.9](https://www.curseforge.com/minecraft/modpacks/prominence-2-hasturian-era); '
     'её моды сюда не входят.', '']
mods = rows('mods')
own = [r for r in mods if r[4].startswith('этот')]
ext = [r for r in mods if not r[4].startswith('этот')]
L += ['## Наши моды', '', '| Мод | Файл | Сторона |', '|---|---|---|']
L += [f'| {n} | `{fn}` | {side} |' for n, s, fn, side, src, link in own]
L += ['', f'Исходники — `mods-src/`, файлы — в Releases.', '']
for title, pick in (('## Добавленные моды', lambda s: s not in LIBS), ('## Добавленные библиотеки', lambda s: s in LIBS and s not in UPDATED)):
    sel = [r for r in ext if pick(r[1])]
    L += [title, '', f'{len(sel)} шт.', '', '| Мод | Файл | Источник |', '|---|---|---|']
    L += [f'| [{n}]({link}) | `{fn}` | {src} |' for n, s, fn, side, src, link in sel]
    L += ['']
L += ['## Обновлённые', '', '| Мод | Версия | Источник |', '|---|---|---|']
L += [f'| [{n}]({link}) | {UPDATED[s]} | {src} |' for n, s, fn, side, src, link in ext if s in UPDATED]
L += ['', 'Старый jar базовой сборки скрипт установки переносит в `mods-disabled/`.', '']
rl = json.load(open(os.path.join(PACK, 'prominence-addon', 'remove-list.json'), encoding='utf-8'))
L += ['## Убранные из базовой сборки', '', 'Скрипт установки переносит их jar в `mods-disabled/` (не удаляет).', '',
      '| modid | Почему |', '|---|---|']
L += [f"| `{r['modid']}` | {r['reason']} |" for r in rl['remove']]
L += ['']
for folder, title in (('tacz', '## Ганпаки TaCZ'), ('shaderpacks', '## Шейдеры'), ('config/paxi/datapacks', '## Чужие датапаки'),
                      ('config/paxi/resourcepacks', '## Чужие ресурс-паки')):
    sel = rows(folder)
    if sel:
        L += [title, '', '| Что | Файл | Источник |', '|---|---|---|'] + [f'| [{n}]({link}) | `{fn}` | {src} |' for n, s, fn, side, src, link in sel] + ['']
man = json.load(open(os.path.join(ROOT, 'docs', 'manual-downloads.json'), encoding='utf-8'))['files']
L += ['## Скачать вручную', '', 'Автор исключил эти файлы из API CurseForge, поэтому packwiz не может их скачать. '
      'Скачайте файл со страницы и положите в указанную папку игры.', '', '| Что | Файл | Папка | Ссылка |', '|---|---|---|---|']
L += [f"| {m['name']} | `{m['file']}` | `{m['folder']}/` | [страница файла]({m['url']}) |" for m in man]
open(os.path.join(ROOT, 'MODS.md'), 'w', encoding='utf-8', newline='\n').write('\n'.join(L) + '\n')
print('MODS.md:', len(own), 'own,', len(ext), 'external mods,', len(man), 'manual')
