# Replace literal FancyMenu labels/descriptions with Russian (originals backed up once).
# usage (from minecraft dir): fancymenu.py
import glob, json, os, re, shutil
TR = {
    'Grab': 'Взять', 'Quit Game': 'Выйти из игры', 'Language': 'Язык', 'Accesibility': 'Специальные возможности',
    'Choose A Realm': 'Выберите мир', 'Character Customization': 'Настройка персонажа', 'Video Tutorial': 'Видеообучение',
    'Teleport to The Timekeep': 'Телепорт в Хранилище времени', 'Start Journey': 'Начать путешествие',
    'Singleplayer': 'Одиночная игра', 'Share World': 'Открыть для сети', 'Multiplayer': 'Сетевая игра',
    'Get 25% OFF with Bisect Hosting': 'Скидка 25% на Bisect Hosting', 'Disconnect': 'Отключиться',
    'Create Server': 'Создать сервер', 'Cosmetics': 'Косметика', 'Continue': 'Продолжить',
    '&e★&r Official Wiki': '&e★&r Официальная вики', 'Settings': 'Настройки', 'Report an Issue or Bug': 'Сообщить о проблеме или ошибке',
    'Report an Issue': 'Сообщить о проблеме', 'Quest Book': 'Книга квестов', 'Join our discord!': 'Заходите в наш Discord!',
    'Get 25% OFF!': 'Скидка 25%!', 'Discord Server': 'Discord-сервер', 'CurseForge Page': 'Страница на CurseForge',
    'Boost Your FPS': 'Повысить FPS',
    'Support us on Patreon': 'Поддержите нас на Patreon',  # 4.1.8
}
BACKUP = 'config/fancymenu_backup_original'
if not os.path.exists(BACKUP):
    shutil.copytree('config/fancymenu', BACKUP)
pat = re.compile(r'^(\s*(?:label|description|title|tooltip|text) = )(.*?)(\r?)$', re.M)
# Text blocks (source = ...) and whole lines (assets/tips.txt) translated by hand earlier, collected 2026-11-13 from
# the translated layouts vs their originals: [[key or "line", english, russian], ...]. Without them a rerun turned
# them back into English.
PAIRS = {}
if os.path.exists('ru_translation_tools/fancymenu_pairs.json'):
    for kind, en, ru in json.load(open('ru_translation_tools/fancymenu_pairs.json', encoding='utf-8')):
        PAIRS[(kind, en)] = ru
anykey = re.compile(r'^(\s*(\w+) = )(.*?)(\r?)$')


def line_tr(l):
    m = anykey.match(l)
    if m:
        v = PAIRS.get((m.group(2) + ' =', m.group(3)))
        if v is None and m.group(2) in ('label', 'description', 'title', 'tooltip', 'text'):
            v = TR.get(m.group(3))
        return m.group(1) + v + m.group(4) if v is not None else l
    cr = '\r' if l.endswith('\r') else ''
    v = PAIRS.get(('line', l.rstrip('\r')))
    return v + cr if v is not None else l


n = 0
for f in glob.glob(os.path.join(BACKUP, '**', '*.txt'), recursive=True):
    t = open(f, encoding='utf-8', newline='').read()
    new = '\n'.join(line_tr(l) for l in t.split('\n'))
    dst = os.path.join('config/fancymenu', os.path.relpath(f, BACKUP))
    if new != open(dst, encoding='utf-8', newline='').read():
        open(dst, 'w', encoding='utf-8', newline='').write(new)
        n += 1
print('layouts updated', n)
