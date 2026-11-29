"""gen_slides.py: docs/images/method_{en,ru}.svg - an animated SVG "slider" (GitHub runs no scripts in a README, but it
shows SVG animation) about how the translation and the addon are made. Each slide stays SEC seconds, loops forever.
  python scripts/gen_slides.py"""
import os
from xml.sax.saxutils import escape

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'docs', 'images')
W, H, SEC = 960, 460, 9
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
            '§Проверка % в строках меню и квестов (иначе в игре «Format error»).',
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
            '§% checks in menu and quest strings (otherwise the game shows "Format error").',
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
    'ru': [('Оригинальный Prominence II', 'исходный .mrpack'), ('Переведённая установка автора', 'перевод, квесты, настройки, контент'),
           ('gen_addon_data.py', 'сравнение, различия, патчи'),
           [('patches.json', 'правки настроек'), ('data_i18n.json', 'тексты данных по md5'),
            ('Prominence_RU', 'ru_ru.json всех модов'), ('свой контент', 'квесты, навыки, книги')],
           ('packwiz → ядро аддона у игрока', 'применяет поверх его копии сборки')],
    'en': [('Original Prominence II', 'the source .mrpack'), ("The author's translated install", 'translation, quests, settings, content'),
           ('gen_addon_data.py', 'compare, extract differences, patches'),
           [('patches.json', 'setting changes'), ('data_i18n.json', 'data texts by md5'),
            ('Prominence_RU', 'ru_ru.json of every mod'), ('our content', 'quests, skills, books')],
           ("packwiz → the addon core", "applies it over the player's copy")],
}


def box(x, y, w, h, t, sub, accent=False):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{CARD}" stroke="{ACC if accent else "#2c3142"}"/>'
            f'<text x="{x + w / 2}" y="{y + 24}" text-anchor="middle" font-size="17" font-weight="700" fill="{FG}">{escape(t)}</text>'
            f'<text x="{x + w / 2}" y="{y + 44}" text-anchor="middle" font-size="13" fill="{DIM}">{escape(sub)}</text>')


def arch(lang):
    a = ARCH[lang]
    out = [box(60, 78, 390, 56, *a[0]), f'<text x="480" y="113" text-anchor="middle" font-size="26" fill="{DIM}">+</text>',
           box(510, 78, 390, 56, *a[1]), f'<text x="480" y="160" text-anchor="middle" font-size="22" fill="{DIM}">↓</text>',
           box(280, 170, 400, 56, *a[2], accent=True), f'<text x="480" y="252" text-anchor="middle" font-size="22" fill="{DIM}">↓</text>']
    for i, (t, sub) in enumerate(a[3]):
        out.append(box(30 + i * 228, 262, 216, 56, t, sub))
    out += [f'<text x="480" y="344" text-anchor="middle" font-size="22" fill="{DIM}">↓</text>', box(230, 354, 500, 56, *a[4], accent=True)]
    return ''.join(out)


def slide(lang, i, n, title, kind, lines):
    g = [f'<g class="s" style="animation-delay:{i * SEC}s">',
         f'<text x="40" y="52" font-size="26" font-weight="700" fill="{ACC}">{escape(title)}</text>']
    if kind == 'arch':
        g.append(arch(lang))
    else:
        y = 104
        for ln in lines:
            if ln:
                bullet = ln.startswith('§')
                txt = ln[1:] if bullet else ln
                x = 40
                if bullet:
                    g.append(f'<circle cx="{x + 6}" cy="{y - 6}" r="4" fill="{ACC2}"/>')
                    x += 20
                g.append(f'<text x="{x}" y="{y}" font-size="18" fill="{FG if not txt.startswith("   ") else DIM}" '
                         f'xml:space="preserve">{escape(txt)}</text>')
            y += 44 if ln else 22
    for k in range(n):  # progress dots
        g.append(f'<circle cx="{W / 2 - (n - 1) * 11 + k * 22}" cy="{H - 22}" r="5" fill="{ACC if k == i else "#3a3f52"}"/>')
    g.append(f'<text x="{W - 30}" y="{H - 16}" text-anchor="end" font-size="13" fill="{DIM}">{i + 1} / {n}</text></g>')
    return ''.join(g)


for lang, slides in S.items():
    n = len(slides)
    win = 100 / n
    css = (f'.s{{opacity:0;animation:show {n * SEC}s linear infinite}}'
           f'@keyframes show{{0%{{opacity:0}}{win * 0.06:.2f}%{{opacity:1}}{win * 0.94:.2f}%{{opacity:1}}{win:.2f}%{{opacity:0}}100%{{opacity:0}}}}')
    body = ''.join(slide(lang, i, n, *s) for i, s in enumerate(slides))
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="{FONT}">'
           f'<style>{css}</style><rect width="{W}" height="{H}" rx="14" fill="{BG}"/>{body}</svg>\n')
    p = os.path.join(OUT, f'method_{lang}.svg')
    with open(p, 'w', encoding='utf-8', newline='\n') as f:
        f.write(svg)
    print(p, n, 'slides', len(svg), 'bytes')
