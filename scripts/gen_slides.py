"""gen_slides.py: the 8 slides about how the translation and the addon are made, as static SVG files
docs/images/method/{en,ru}_N.svg (800x600, large text for phones), the same as PNG at 2x (1600x1200, _N.png), and the
slide block in README.md / README.ru.md between <!-- slides:start --> and <!-- slides:end --> (one <details> per slide:
a manual "slider"; GitHub runs no scripts in a README). The README shows the SVG; "full size" links to the PNG, because
the GitHub app and raw.githubusercontent show an SVG file as text.
PNGs are drawn by headless Microsoft Edge (Windows; env EDGE = path to msedge/chrome elsewhere) from the SVG, so the
fonts are the ones the slides name (Segoe UI).
  python scripts/gen_slides.py"""
import glob
import os
import subprocess
from xml.sax.saxutils import escape

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'docs', 'images')
W, H = 800, 600
FONT = "'Segoe UI', 'Helvetica Neue', Arial, sans-serif"
BG, CARD, FG, DIM, ACC, ACC2 = '#0f1117', '#1a1d27', '#e8e8ee', '#9aa0b4', '#f0a640', '#6cc4ff'

S = {
    'ru': [
        ('Как сделан перевод', None, [
            'В репозитории нет файлов Prominence II. Здесь только наш перевод, наши моды',
            'и «инструкции», которые скрипт выполняет на компьютере игрока поверх его копии сборки.',
            '',
            '§366 модов с текстом: 143 переведены с нуля, 132 дописаны, у 91 оставлен свой русский.',
            '§99,9 % из 84 475 строк модов показываются по-русски.',
            'Квесты (все главы оригинала + 11 наших), деревья навыков, меню, книги, гайды AE2.']),
        ('Архитектура генерации', 'arch', []),
        ('Откуда строки перевода', None, [
            '§≈18 900 — машинный перевод (Google, resourcepack/tools/mt.py):',
            '   §-коды, %s, {0} маскируются перед переводом и возвращаются после;',
            '   кэш и докачка с места остановки, пакеты строк, 4 потока, повтор при ошибках.',
            '§≈16 300 — перевод с помощью ИИ (Claude, cl_*.json): квесты, интерфейс, основные моды.',
            '§≈1 700 — тот или другой после автоматических правок.',
            'Полной вычитки не было: частое в игре выверено лучше, чем редкие моды.']),
        ('Не только lang-файлы', None, [
            'Книги в структурах, лут, диалоги NPC и имена мини-боссов лежат в NBT и JSON внутри модов.',
            '',
            '§Свой читатель NBT (scripts/lib/nbtio) и сопоставление деревьев (pair_tree)',
            '   по структурным ключам (pos, Slot), а не по порядку строк.',
            '§В репозиторий попадают только md5 английских строк и наш русский текст.',
            '§Ядро аддона собирает локальный датапак из модов самого игрока.']),
        ('Проверки качества', None, [
            '§modnames.py — названия модов остаются английскими',
            '   (Alloy Forgery, а не «Подделка сплава»).',
            '§propernames.py — имена собственные одинаковы во всех модах и квестах.',
            '§lint_ru.py — римские цифры кириллицей, «%sслово», плейсхолдеры и % против английского (иначе «Format error»).',
            '§count_mods.py — цифры покрытия пересчитываются, а не пишутся вручную.',
            '§Перед каждым релизом — запуск до меню на русском и на английском.']),
        ('Бережно к установке игрока', None, [
            '§Настройка меняется, только если у игрока стоит значение сборки;',
            '   свои изменения игрока не трогаются, каждое решение пишется в лог.',
            '§Копия файла до первой правки; --rollback и --uninstall возвращают всё назад.',
            '§Повторно уже сделанное не применяется (состояние в state.json).',
            '§Ошибка, нет интернета — игра всё равно запускается, без обновления.']),
        ('Воспроизводимая сборка', None, [
            '§scripts/build_tools.py: javac --release 17, UTF-8, без зависимостей.',
            '§Фиксированное время и атрибуты записей ZIP, файлы отсортированы:',
            '   те же исходники дают те же байты jar.',
            '§Хэши jar сверяются с записями packwiz и с файлами релиза на GitHub.',
            '§Чужие ресурсы (текстуры TaCZ) не публикуются: картинки рисуются у игрока.']),
        ('Нашли кривую строку?', None, [
            'Откройте issue в этом репозитории — переводы правятся по ходу игры.',
            '',
            'Если вы автор мода и против перевода — тоже issue, перевод будет убран.',
            '',
            '§github.com/DoShyRaGg/prominence2-ru-addon/issues']),
    ],
    'en': [
        ('How the translation is made', None, [
            'There are no Prominence II files in this repository: only our translation, our mods and',
            '"instructions" a script runs on the player\'s computer over their own copy of the pack.',
            '',
            '§366 mods with text: 143 translated from scratch, 132 completed, 91 kept as they were.',
            '§99.9% of the mods\' 84,475 strings show in Russian.',
            'Quests (every original chapter + 11 of ours), skill trees, menus, books, AE2 guides.']),
        ('How the data is generated', 'arch', []),
        ('Where the strings come from', None, [
            '§~18,900 — machine translation (Google, resourcepack/tools/mt.py):',
            '   §-codes, %s, {0} are masked before translating and put back after;',
            '   cached and resumable, batched strings, 4 threads, retries on errors.',
            '§~16,300 — translation with AI assistance (Claude, cl_*.json): quests, UI, main mods.',
            '§~1,700 — either of them after automatic fixes.',
            'No full proofreading: what the game shows often is checked better than rare mods.']),
        ('Not only lang files', None, [
            'Books in structures, loot, NPC dialogue and mini-boss names live in NBT and JSON in mods.',
            '',
            '§Our own NBT reader (scripts/lib/nbtio) and tree pairing (pair_tree)',
            '   by structural keys (pos, Slot), not by line order.',
            '§Only md5 hashes of English strings and our Russian text go into the repository.',
            '§The addon core builds a local datapack from the player\'s own mod files.']),
        ('Quality checks', None, [
            '§modnames.py — mod names stay in English',
            '   (Alloy Forgery, not a literal Russian "alloy forgery").',
            '§propernames.py — proper names are the same in every mod and quest.',
            '§lint_ru.py — Cyrillic Roman numerals, "%sword" glue, placeholders and % vs English (else "Format error").',
            '§count_mods.py — coverage numbers are recounted, not written by hand.',
            '§Before every release: a start to the main menu in Russian and in English.']),
        ('Careful with the player\'s install', None, [
            '§A setting changes only if the player still has the pack value;',
            '   the player\'s own changes stay, every decision is written to the log.',
            '§A copy of each file before the first change; --rollback / --uninstall undo it all.',
            '§Nothing is applied twice (state in state.json).',
            '§Error or no internet — the game still starts, just without the update.']),
        ('Reproducible builds', None, [
            '§scripts/build_tools.py: javac --release 17, UTF-8, no dependencies.',
            '§Fixed ZIP entry times and attributes, sorted files:',
            '   the same sources give the same jar bytes.',
            '§Jar hashes are checked against the packwiz entries and the GitHub release files.',
            '§Third-party assets (TaCZ textures) are never published: pictures are drawn locally.']),
        ('Found a broken line?', None, [
            'Open an issue in this repository — translations are fixed as the game is played.',
            '',
            'If you are a mod author and object to its translation — an issue too, it will be removed.',
            '',
            '§github.com/DoShyRaGg/prominence2-ru-addon/issues']),
    ],
}
ARCH = {
    'ru': [('Оригинальный Prominence II', 'исходный .mrpack'), ('Установка автора', 'перевод, квесты, настройки, контент'),
           ('gen_addon_data.py', 'сравнение, различия, патчи'),
           [('patches.json', 'правки настроек'), ('data_i18n.json', 'тексты данных по md5'),
            ('Prominence_RU', 'ru_ru.json всех модов'), ('свой контент', 'квесты, навыки, книги')],
           ('packwiz → ядро аддона у игрока', 'применяет поверх его копии сборки')],
    'en': [('Original Prominence II', 'the source .mrpack'), ("The author's install",'translation, quests, settings, content'),
           ('gen_addon_data.py', 'compare, extract differences, patches'),
           [('patches.json', 'setting changes'), ('data_i18n.json', 'data texts by md5'),
            ('Prominence_RU', 'ru_ru.json of every mod'), ('our content', 'quests, skills, books')],
           ("packwiz → the addon core", "applies it over the player's copy")],
}


def box(x, y, w, h, t, sub, accent=False):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{CARD}" stroke="{ACC if accent else "#2c3142"}" stroke-width="2"/>'
            f'<text x="{x + w / 2}" y="{y + 30}" text-anchor="middle" font-size="22" font-weight="700" fill="{FG}">{escape(t)}</text>'
            f'<text x="{x + w / 2}" y="{y + 54}" text-anchor="middle" font-size="16" fill="{DIM}">{escape(sub)}</text>')


def arrow(y):
    return f'<text x="{W / 2}" y="{y}" text-anchor="middle" font-size="26" fill="{DIM}">↓</text>'


def arch(lang):
    a = ARCH[lang]
    out = [box(30, 96, 355, 70, *a[0]), f'<text x="{W / 2}" y="140" text-anchor="middle" font-size="30" fill="{DIM}">+</text>',
           box(415, 96, 355, 70, *a[1]), arrow(200), box(170, 210, 460, 70, *a[2], accent=True), arrow(314)]
    for i, (t, sub) in enumerate(a[3]):
        out.append(box(30 + (i % 2) * 385, 320 + (i // 2) * 76, 355, 66, t, sub))
    out += [arrow(488), box(120, 496, 560, 66, *a[4], accent=True)]
    return ''.join(out)


def paragraphs(lines):
    """the data lines -> (kind, text): '§' bullet, '   ' continues the previous item, '' a gap, else plain"""
    out = []
    for ln in lines:
        if not ln:
            out.append(('gap', ''))
        elif ln.startswith('   ') and out and out[-1][0] != 'gap':
            out[-1] = (out[-1][0], out[-1][1] + ' ' + ln.strip())
        elif ln.startswith('§'):
            out.append(('bullet', ln[1:]))
        elif out and out[-1][0] == 'plain':
            out[-1] = ('plain', out[-1][1] + ' ' + ln)  # a plain paragraph split over data lines
        else:
            out.append(('plain', ln))
    return out


def wrap(text, width):
    rows, cur = [], ''
    for w in text.split(' '):
        if cur and len(cur) + 1 + len(w) > width:
            rows.append(cur)
            cur = w
        else:
            cur = (cur + ' ' + w) if cur else w
    return rows + ([cur] if cur else [])


def slide(lang, i, n, title, kind, lines):
    g = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="{FONT}">',
         f'<rect width="{W}" height="{H}" fill="{BG}"/>',
         f'<text x="30" y="60" font-size="34" font-weight="700" fill="{ACC}">{escape(title)}</text>']
    if kind == 'arch':
        g.append(arch(lang))
    else:
        y = 112
        for k, text in paragraphs(lines):
            if k == 'gap':
                y += 14
                continue
            x = 52 if k == 'bullet' else 30
            if k == 'bullet':
                g.append(f'<circle cx="36" cy="{y - 8}" r="5" fill="{ACC2}"/>')
            for row in wrap(text, 50 if k == 'bullet' else 52):
                g.append(f'<text x="{x}" y="{y}" font-size="25" fill="{FG}">{escape(row)}</text>')
                y += 34
            y += 8
        if y > H - 40:
            print(f'  !! {lang} slide {i + 1} overflows ({y}px)')
    for k in range(n):
        g.append(f'<circle cx="{W / 2 - (n - 1) * 12 + k * 24}" cy="{H - 18}" r="6" fill="{ACC if k == i else "#3a3f52"}"/>')
    g.append(f'<text x="{W - 24}" y="{H - 12}" text-anchor="end" font-size="16" fill="{DIM}">{i + 1} / {n}</text></svg>\n')
    return ''.join(g)


def edge():
    for p in [os.environ.get('EDGE', '')] + glob.glob('C:/Program Files*/Microsoft/Edge/Application/msedge.exe'):
        if p and os.path.isfile(p):
            return p
    raise SystemExit('no Edge/Chrome for the PNG slides: set EDGE to msedge.exe or a chrome binary')


def png(svg):
    """the SVG drawn at 2x by headless Edge into <name>.png next to it"""
    out = os.path.abspath(svg[:-4] + '.png')
    subprocess.run([edge(), '--headless=new', '--disable-gpu', '--hide-scrollbars', '--force-device-scale-factor=2',
                    f'--window-size={W},{H}', '--screenshot=' + out, 'file:///' + os.path.abspath(svg).replace('\\', '/')],
                   check=True, capture_output=True)
    if not os.path.isfile(out):
        raise SystemExit('Edge wrote no ' + out)


README = {'en': ('README.md', 'How the translation and the addon are made — 8 slides', 'open one by one; click a slide to see it full size'),
          'ru': ('README.ru.md', 'Как сделаны перевод и аддон — 8 слайдов', 'открывайте по одному; нажмите на слайд, чтобы открыть его целиком')}
os.makedirs(os.path.join(OUT, 'method'), exist_ok=True)
for lang, slides in S.items():
    n = len(slides)
    block = [f'<!-- slides:start (scripts/gen_slides.py) -->', '<details open>',
             f'<summary><b>{README[lang][1]}</b> ({README[lang][2]})</summary>', '']
    for i, s in enumerate(slides):
        rel = f'docs/images/method/{lang}_{i + 1}.svg'
        with open(os.path.join(HERE, '..', rel), 'w', encoding='utf-8', newline='\n') as f:
            f.write(slide(lang, i, n, *s))
        png(os.path.join(HERE, '..', rel))
        full = rel[:-4] + '.png'
        block += [f'<details{" open" if i == 0 else ""}><summary>{i + 1}. {escape(s[0])}</summary>', '',
                  f'<a href="{full}"><img src="{rel}" width="100%" alt="{escape(s[0])}"></a>', '', '</details>']
    block += ['', '</details>', '<!-- slides:end -->']
    p = os.path.join(HERE, '..', README[lang][0])
    t = open(p, encoding='utf-8').read()
    a, b = t.index('<!-- slides:start'), t.index('<!-- slides:end -->') + len('<!-- slides:end -->')
    with open(p, 'w', encoding='utf-8', newline='') as f:
        f.write(t[:a] + '\n'.join(block) + t[b:])
    print(lang, n, 'slides ->', README[lang][0])
