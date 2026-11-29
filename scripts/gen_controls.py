"""gen_controls.py: docs/CONTROLS.md + docs/CONTROLS.ru.md from the key preset (pack/prominence-addon/keys.json).

  set PROMINENCE_MC=<instance>/minecraft    an instance with the pack's mods (action names come from their lang files)
  set MC_CLIENT_JAR=<path>/minecraft-1.20.1-client.jar   vanilla English names
  set MC_ASSETS=<path>/assets               vanilla Russian names (indexes/5.json + objects)
  python scripts/gen_controls.py
"""
import json, os, re, sys, zipfile
from collections import defaultdict

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..')
MC, CLIENT, ASSETS = (os.environ.get(v) for v in ('PROMINENCE_MC', 'MC_CLIENT_JAR', 'MC_ASSETS'))
if not (MC and CLIENT and ASSETS):
    raise SystemExit('set PROMINENCE_MC, MC_CLIENT_JAR and MC_ASSETS')
K = json.load(open(os.path.join(ROOT, 'pack', 'prominence-addon', 'keys.json'), encoding='utf-8'))
final = dict(K['defaults'])
changed = {e['key']: e for e in K['keys']}
final.update({k: e['to'] for k, e in changed.items()})
U = 'key.keyboard.unknown'

# ---------------------------------------------------------------- names
names = {'en': {}, 'ru': {}}


def load(z, rx):
    for n in z.namelist():
        m = rx.match(n)
        if m:
            try:
                names[m.group(1)].update(json.loads(z.read(n).decode('utf-8-sig')))
            except Exception:
                pass


LANG = re.compile(r'assets/[^/]+/lang/(en|ru)_(?:us|ru)\.json$')
load(zipfile.ZipFile(CLIENT), re.compile(r'assets/minecraft/lang/(en)_us\.json$'))
VANILLA = set(names['en'])
idx = json.load(open(os.path.join(ASSETS, 'indexes', '5.json'), encoding='utf-8'))['objects']
h = idx['minecraft/lang/ru_ru.json']['hash']
names['ru'].update(json.load(open(os.path.join(ASSETS, 'objects', h[:2], h), encoding='utf-8')))
for f in sorted(os.listdir(os.path.join(MC, 'mods'))):
    if f.endswith('.jar'):
        try:
            load(zipfile.ZipFile(os.path.join(MC, 'mods', f)), LANG)
        except zipfile.BadZipFile:
            pass
for r, _, fs in os.walk(os.path.join(ROOT, 'pack', 'resourcepacks', 'Prominence_RU', 'assets')):  # our translation wins
    for f in fs:
        if f == 'ru_ru.json':
            names['ru'].update(json.load(open(os.path.join(r, f), encoding='utf-8-sig')))


MANUAL = {  # registered without a lang entry
    'key.ponder.ponder': ('Ponder (hold over an item)', 'Обдумать (зажать над предметом)'),
    'key.smallships.cannon_barrel_enter': ('Ship cannon', 'Пушка корабля'),
    'keybind.name.EMOTE_WHEEL': ('Emote wheel', 'Колесо эмоций'),
}


def name(k, lang):
    if k in MANUAL:
        return MANUAL[k][lang == 'ru']
    v = names[lang].get(k) or names['en'].get(k) or k
    return re.sub(r'§.', '', v).strip()


KEYS_RU = {'left.alt': 'Левый Alt', 'left.control': 'Левый Ctrl', 'left.shift': 'Левый Shift', 'space': 'Пробел',
           'mouse.left': 'ЛКМ', 'mouse.right': 'ПКМ', 'mouse.middle': 'СКМ', 'mouse.4': 'Кнопка мыши 4',
           'mouse.5': 'Кнопка мыши 5', 'caps.lock': 'Caps Lock', 'tab': 'Tab', 'up': '↑', 'down': '↓', 'left': '←',
           'right': '→', 'right.alt': 'Правый Alt', 'right.shift': 'Правый Shift', 'keypad.subtract': 'Num −',
           'keypad.add': 'Num +', 'page.down': 'Page Down', 'page.up': 'Page Up', 'home': 'Home', 'end': 'End',
           'delete': 'Delete', 'backslash': '\\', 'left.bracket': '[', 'right.bracket': ']', 'comma': ',', 'period': '.',
           'apostrophe': "'", 'semicolon': ';', 'minus': '-', 'equal': '=', 'slash': '/', 'grave.accent': '`',
           'escape': 'Esc', 'enter': 'Enter'}
KEYS_EN = dict(KEYS_RU, **{'left.alt': 'Left Alt', 'left.control': 'Left Ctrl', 'left.shift': 'Left Shift',
                          'space': 'Space', 'mouse.left': 'LMB', 'mouse.right': 'RMB', 'mouse.middle': 'MMB',
                          'mouse.4': 'Mouse 4', 'mouse.5': 'Mouse 5', 'right.alt': 'Right Alt',
                          'right.shift': 'Right Shift'})


def keyname(v, lang):
    s = v.split('.', 2)[2] if v.count('.') >= 2 else v
    if v.startswith('key.mouse.'):
        s = 'mouse.' + s
    if s.startswith('keypad.') and s[7:].isdigit():
        return 'Num ' + s[7:]
    m = KEYS_RU if lang == 'ru' else KEYS_EN
    return m.get(s, s.upper() if len(s) <= 3 else s.replace('.', ' ').title())


# ---------------------------------------------------------------- groups: (match on the key name, en, ru); first wins
GROUPS = [
    (r'^key\.(forward|back|left|right|jump|sneak|sprint|attack|use|pickItem|drop|swapOffhand|inventory|hotbar\.\d)$'
     r'|combatroll|leawind|key\.do_a_barrel_roll|parcool|key\.estrogen',
     'Movement and basics', 'Движение и основное'),
    (r'key\.tacz\.', 'Guns (TaCZ)', 'Оружие (TaCZ)'),
    (r'simplyskills|puffish|spell_engine|archon|soulsweapons|mcda|key\.wizards|key\.paladins|rogues',
     'Skills, abilities and special weapons', 'Навыки, способности и особое оружие'),
    (r'xaero|ftbchunks|ftbquests|justenoughstructures|pingwheel|opacui|key\.(chat|command|playerlist|advancements)$',
     'Map, quests and multiplayer', 'Карта, квесты и игра с друзьями'),
    (r'immersive_aircraft|smallships|the_bumblezone|adventurez|key\.(extend|retract)$|mythicmounts|createbigcannons',
     'Transport and mounts', 'Транспорт и маунты'),
    (r'travelersbackpack|supplementaries|accessories|things\.|craftingtweaks|trashslot|inventoryprofiles|'
     r'customtooltips|smart_tooltip|trade_cycling|emote|key\.(saveToolbar|loadToolbar)Activator|tierify',
     'Inventory, items and screens', 'Инвентарь, предметы и экраны'),
    (r'create\.|ponder|copycats|railways|wands|ae2|epp|botania|modern_industrialization|techreborn|ad_astra|deeperdarker',
     'Tech, building and magic gear', 'Техника, строительство и снаряжение'),
    (r'.', 'Interface, graphics and system', 'Интерфейс, графика и система'),
]


def group(k):
    for i, (rx, _, _) in enumerate(GROUPS):
        if re.search(rx, k):
            return i


T = {
    'en': {
        'title': '# Controls',
        'intro': ('Key bindings of Prominence II with the addon: the pack\'s defaults plus the addon preset. '
                  '★ = set by the addon (its key preset). Unbound actions are not listed; see Options → Controls.'),
        'how': ('## How the addon sets keys\n\n'
                '- Once per key, at the next start after installing or updating the addon. A key is changed only if it '
                'still has the pack default; keys you rebound yourself are left alone, and so is a preset key whose '
                'new binding you already use for something else.\n'
                '- Every change and every skipped key is written to `logs/prominence-addon.log` (lines `keys:`).\n'
                '- To undo one key: Options → Controls → Reset next to it (the pack default comes back; the addon does '
                'not set it again).'),
        'shared': ('## Keys shared on purpose\n\n'
                   'Many keys carry several actions that never fire together: one works only with a gun in hand '
                   '(TaCZ), another only with a building wand, a Soulslike weapon, in a vehicle, while gliding, in a '
                   'screen (EMI, inventory tooltips) or with Ctrl/Shift/Alt (GGTU). The addon moved only real clashes, '
                   'where a screen, a skill or a roll fired together with an item or armour action:'),
        'cols': '| Key | Action | Mod |\n|---|---|---|',
        'fixcols': '| Action | Was | Now | Clashed with |\n|---|---|---|---|',
        'fn': 'On laptops F4–F9 may need the Fn key (Fn+F6 and so on).',
        'author': 'The other ★ keys are the author\'s layout (TaCZ keys off V/R/H/O/T, Xaero map on M instead of FTB, '
                  'quests on L, roll on Left Alt, aircraft and ship controls).',
        'other': '[Русская версия](CONTROLS.ru.md)',
    },
    'ru': {
        'title': '# Управление',
        'intro': ('Клавиши Prominence II с аддоном: умолчания сборки плюс пресет аддона. ★ = задано аддоном. '
                  'Действия без клавиши не показаны, их видно в «Настройки → Управление».'),
        'how': ('## Как аддон ставит клавиши\n\n'
                '- Один раз на каждую клавишу, при следующем запуске после установки или обновления аддона. Клавиша '
                'меняется, только если у вас стоит умолчание сборки; переназначенные вами не трогаются, как и клавиша '
                'пресета, чью новую кнопку вы уже заняли чем-то своим.\n'
                '- Каждое изменение и каждый пропуск пишутся в `logs/prominence-addon.log` (строки `keys:`).\n'
                '- Вернуть одну клавишу: «Настройки → Управление» → «Сброс» рядом с ней (вернётся умолчание сборки, '
                'аддон повторно её не меняет).'),
        'shared': ('## Клавиши, общие намеренно\n\n'
                   'На многих кнопках по несколько действий, которые не срабатывают вместе: одно работает только с '
                   'пушкой в руке (TaCZ), другое — только с жезлом строителя, оружием Soulslike, в транспорте, в полёте '
                   'на элитрах, в окне (EMI, подсказки в инвентаре) или с Ctrl/Shift/Alt (GGTU). Аддон перенёс только '
                   'настоящие столкновения, где окно, навык или перекат срабатывали вместе с действием предмета или брони:'),
        'cols': '| Клавиша | Действие | Мод |\n|---|---|---|',
        'fixcols': '| Действие | Было | Стало | Мешало |\n|---|---|---|---|',
        'fn': 'На ноутбуках F4–F9 могут требовать Fn (Fn+F6 и т.д.).',
        'author': 'Остальные ★ — раскладка автора (клавиши TaCZ убраны с V/R/H/O/T, карта Xaero на M вместо FTB, квесты '
                  'на L, перекат на левый Alt, управление самолётами и кораблями).',
        'other': '[English version](CONTROLS.md)',
    },
}
CLASH_RU = {'Alt = combat roll': 'Alt = перекат', 'N = skill tree screen': 'N = окно навыков',
            'H = accessories screen': 'H = окно аксессуаров', 'B = backpack screen': 'B = окно рюкзака',
            'B = backpack screen (opened mid-flight)': 'B = окно рюкзака (открывалось в полёте)',
            'V = Simply Skills ability 1': 'V = способность 1 Simply Skills', 'R = gun reload': 'R = перезарядка',
            'G = gun fire mode / aircraft dismount': 'G = режим огня / высадка из самолёта'}

SHORT = {'tacz': 'TaCZ'}
MODNAME = {}
for f in os.listdir(os.path.join(MC, 'mods')):
    if not f.endswith('.jar'):
        continue
    try:
        z = zipfile.ZipFile(os.path.join(MC, 'mods', f))
        j = json.loads(z.read('fabric.mod.json').decode('utf-8-sig'), strict=False)
        MODNAME[j['id']] = SHORT.get(j['id'], j.get('name', j['id']))
    except Exception:
        pass
NS_MOD = {'key': None, 'keybinds.combatroll': 'combatroll', 'gui.xaero': 'xaerominimap', 'create.keyinfo': 'create',
          'railways.keyinfo': 'railways', 'keyinfo.copycats': 'copycats', 'accessories.key': 'accessories',
          'supplementaries.keybind': 'supplementaries', 'keybindings.spell_engine': 'spell_engine',
          'iris.keybind': 'iris', 'keybind.name.EMOTE_WHEEL': 'emotecraft', 'fakerlib': 'fakerlib'}
ALIAS = {'tacz': 'tacz', 'ftbchunks': 'ftbchunks', 'ftbquests': 'ftbquests', 'xaero_pac': 'openpartiesandclaims',
         'opacui': 'openpartiesandclaims', 'smart_tooltip_scroll': 'smarttooltipscroll', 'botania_corporea_request': 'botania',
         'epp': 'expandedae', 'leawind_third_person': 'leawind_third_person', 'resolutionscaler': 'ggtu',
         'the_bumblezone': 'the_bumblezone', 'puffish_skills': 'puffish_skills'}


EXACT = {'key.extend': 'Species', 'key.retract': 'Species', 'key.botania_corporea_request': 'Botania',
         'gui.xaero_open_map': "Xaero's World Map", 'key.resolutionscaler.upscale': 'GGTU',
         'key.resolutionscaler.frameGen': 'GGTU', 'keybind.name.EMOTE_WHEEL': 'Emotecraft',
         'key.smart_tooltip_scroll.bypass_scroll': 'Smart Tooltip Scroll', 'key.epp.viewpattern': 'ExtendedAE'}


def mod_of(k):
    if k in EXACT:
        return EXACT[k]
    if k in VANILLA:
        return 'Minecraft'
    if k.startswith('gui.xaero_pac'):
        return MODNAME.get('openpartiesandclaims', 'Open Parties and Claims')
    for pre, mid in NS_MOD.items():
        if pre != 'key' and k.startswith(pre):
            return MODNAME.get(mid, mid)
    m = re.match(r'key\.([a-z0-9_]+)\.', k)
    if not m:
        return 'Minecraft'
    ns = ALIAS.get(m.group(1), m.group(1))
    return MODNAME.get(ns, ns.replace('_', ' ').title())


def write(lang):
    t = T[lang]
    rows = defaultdict(list)
    for k, v in final.items():
        if v == U:
            continue
        rows[group(k)].append((keyname(v, lang), name(k, lang) + (' ★' if k in changed else ''), mod_of(k), v, k))
    out = [t['title'], '', t['other'], '', t['intro'], '']
    for i, (_, en, ru) in enumerate(GROUPS):
        if not rows[i]:
            continue
        out += ['## ' + (ru if lang == 'ru' else en), '', t['cols']]
        for kn, nm, mod, _, _ in sorted(rows[i], key=lambda r: (r[0].lower(), r[1].lower())):
            out.append(f'| {kn} | {nm.replace("|", "/")} | {mod} |')
        out.append('')
    out += [t['how'], '', t['shared'], '', t['fixcols']]
    for k, e in changed.items():
        if e['why'].startswith('conflict: '):
            why = e['why'][len('conflict: '):]
            out.append(f'| {name(k, lang)} | {keyname(e["from"], lang)} | {keyname(e["to"], lang)} | '
                       f'{CLASH_RU.get(why, why) if lang == "ru" else why} |')
    out += ['', t['fn'], '', t['author'], '']
    fn = os.path.join(ROOT, 'docs', 'CONTROLS.ru.md' if lang == 'ru' else 'CONTROLS.md')
    with open(fn, 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(out))
    unnamed = [k for k, v in final.items() if v != U and name(k, lang) == k]
    print(fn, sum(len(r) for r in rows.values()), 'keys', '| without a name:', unnamed)


write('en')
write('ru')
