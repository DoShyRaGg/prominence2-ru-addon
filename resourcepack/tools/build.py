# Build the Russian resource pack zip from the MT cache (machine translation, mt.py) + translations made with AI assistance
# (cl_*.json: {english: russian}; no full proofreading, fixed while playing); the cl_ ones win.
import json, re, os, sys, glob, zipfile, collections
S = os.path.dirname(os.path.abspath(__file__))
D = os.environ.get('RU_TOOLS_DATA', S)  # working data (cl_*.json, mt_cache.json, todo.json...): the instance's ru_translation_tools or here
out_zip = sys.argv[1]
mt = json.load(open(D + '/mt_cache.json', encoding='utf-8'))
cl = {}
for f in sorted(glob.glob(D + '/cl_*.json')):
    cl.update(json.load(open(f, encoding='utf-8')))
todo = json.load(open(D + '/todo.json', encoding='utf-8'))
quest_en = json.load(open(D + '/quest_en.json', encoding='utf-8'))
# lang values aren't run through FTB's &-escape handling, so drop the escaping backslash
quest_en_out = {k: v.replace('\\&', '&') for k, v in quest_en.items()}

# no space flag: "10% chance" must not count as a "% c" format specifier
PH = re.compile(r'%(?:\d+\$)?[-#+0,(]*\d*(?:\.\d+)?[sdfxXcbeEgGoh%]|\{\d*\}')
stat = collections.Counter()

# Terminology fixes applied to machine translations only (vanilla Russian names, terse UI wording)
GLOSSARY = [
    (r'[Яя]йцо (?:спавна|призывания|порождения|появления)', 'Яйцо призыва'),  # vanilla name for every spawn egg (2026-11-25 content mods)
    (r'[Щщ]елкните правой кнопкой мыши( по)?', 'Нажмите ПКМ по'),
    (r'[Щщ]елкните левой кнопкой мыши( по)?', 'Нажмите ЛКМ по'),
    (r'щелкнуть правой кнопкой мыши( по)?', 'нажать ПКМ по'),
    (r'[Щщ]елч\w* правой кнопкой мыши', 'ПКМ'),
    (r'[Щщ]елч\w* левой кнопкой мыши', 'ЛКМ'),
    (r'правой кнопкой мыши', 'ПКМ'),
    (r'левой кнопкой мыши', 'ЛКМ'),
    (r'[Жж]емчуг\w* Эндера|Эндер[ -]?[Пп]ерл\w*', 'жемчуг Края'),
    (r'[Оо]к[оа] Эндера|Глаз Эндера', 'око Края'),
    (r'[Сс]ундук(\w*) Эндера', r'сундук\1 Края'),
    (r'[Дд]ракон(\w*) Эндера', r'дракон\1 Края'),
    (r'Эндер[- ]', 'эндер-'),
    (r'\bЭндера\b', 'Края'),
    (r'(Резн\w+ тыкв\w+|тыкв\w+|Джек\w* О? ?Фонар\w*) Конца', r'\1 Энда'),
    (r'^Конец (\w)', r'Энд: \1'),
    (r'(Надземн|Поверхностн)\w* мир\w*', 'Верхний мир'),
    (r'[Кк]расн(ый|ого|ым|ом) камн?(ь|я|ем|е)\b', 'редстоун'),
    (r'\b[Бб]лейз\w*', 'ифрит'),
    (r'\bToggle ', 'Переключить: '),
]
GLOSSARY = [(re.compile(p), r) for p, r in GLOSSARY]

# Vanilla Russian names for block words that MT renders word by word (mostly Chipped/Stoneworks variants).
# A rule fires only when the English source has the term, so "Пустота" for a real void or "чёрный камень"
# for black stone elsewhere stay untouched. (english regex, [(russian regex, replacement)]), case-insensitive
# on the first letter: the replacement keeps the matched word's capital.
CONTEXT = [
    (r'Nether ?[Ww]art', [(r'[Бб]ородавка Пустоты', 'незерский нарост'), (r'[Бб]ородав(ок|ки) Пустоты', 'незерского нароста')]),
    (r'Netherrack', [(r'[Пп]устот\w*рек\w*', 'незерак')]),
    (r'^(?!.*\bNether\b).*Netherrack', [(r'Пустоты\b', 'незерака'), (r'Пустота\b', 'Незерак'), (r'Пустоте\b', 'незераке'), (r'Пустотой\b', 'незераком')]),
    (r'Red Nether', [(r'[Кк]расн(?:ой|ая) Пустот[ыа]\b', 'красного Незера')]),
    (r'Nether', [(r'Пустоты\b', 'Незера'), (r'Пустота\b', 'Незер'), (r'Пустоте\b', 'Незере'), (r'Пустотой\b', 'Незером')]),
    (r'Warped', [(r'[Ии]скривл[её]нн', 'искажённ'), (r'[Дд]еформированн', 'искажённ'), (r'[Ии]скаженн', 'искажённ')]),
    (r'Crimson', [(r'[Мм]алинов', 'багров')]),
    (r'Stripped', [(r'[Пп]олосат', 'обтёсанн'), (r'[Оо]бнаж[её]нн', 'обтёсанн'), (r'[Рр]аздет', 'обтёсанн'), (r'[Оо]бодранн', 'обтёсанн')]),
    (r'Mossy', [(r'[Мм]шист', 'замшел')]),
    (r'Ancient Debris', [(r'[Дд]ревний мусор', 'древние обломки'), (r'[Дд]ревнего мусора', 'древних обломков')]),
    (r'End Stone', [(r'(?:[Тт]орцев|[Кк]райн)(?:ой|ий) камень', 'камень Края'), (r'(?:[Тт]орцев|[Кк]райн)(?:ого|его) камня', 'камня Края'),
                    (r'(?:[Тт]орцев|[Кк]райн)(?:ые|ие) каменные (\w+)', r'\1 из камня Края'),
                    (r'(?:[Тт]орцев|[Кк]райн)(?:ой|ий) каменный (\w+)', r'\1 из камня Края'),
                    (r'(?:[Тт]орцев|[Кк]райн)(?:ая|яя) каменная (\w+)', r'\1 из камня Края'),
                    (r'(?:[Тт]орцев|[Кк]райн)(?:ого|его) каменного (\w+)', r'\1 из камня Края')]),
    (r'Deepslate', [(r'[Дд]ипслейт(?=\b)', 'глубинный сланец'), (r'[Дд]ипслейта\b', 'глубинного сланца'), (r'[Дд]ипслейтом\b', 'глубинным сланцем'),
                    (r'[Гг]лубок(?:ой|ая) плит[ыа]\b', 'глубинного сланца'), (r'[Гг]лубокого сланца', 'глубинного сланца'),
                    (r'[Гг]лубокий сланец', 'глубинный сланец'), (r'[Гг]лубокой плите\b', 'глубинному сланцу')]),
    (r'Blackstone', [(r'[Бб]лэкстоуна\b', 'чернита'), (r'[Бб]лэкстоуном\b', 'чернитом'), (r'[Бб]лэкстоун\b', 'чернит'),
                     (r'[Чч][её]рного камня', 'чернита'), (r'[Чч][её]рному камню', 'черниту'), (r'[Чч][её]рным камнем', 'чернитом'),
                     (r'[Чч][её]рный камень', 'чернит'), (r' Blackstone', ' из чернита')]),
]
CONTEXT = [(re.compile(e), [(re.compile(p), r) for p, r in rules]) for e, rules in CONTEXT]


def context_fix(t, src):
    for en_rx, rules in CONTEXT:
        if en_rx.search(src):
            for p, r in rules:
                t = p.sub(lambda m, r=r: (lambda s: s[:1].upper() + s[1:] if m.group(0)[:1].isupper() else s)(m.expand(r)), t)
    if src.startswith('Cut ') and t.startswith('Вырезать '):
        t = cut_name(t[len('Вырезать '):])
    if re.search(r'(?i)\bdraw(ing)? (speed|time)', src):
        t = re.sub(r'[Рр]исовани', lambda m: 'Натяжени' if m.group(0)[0] == 'Р' else 'натяжени', t)
    return t


KEEP_CAPS = {'Края', 'Незера', 'Энда', 'Нижнего'}


def cut_name(rest):
    """"Вырезать Черную Терракоту" (MT read Cut as a verb) -> "Тёсаная чёрная терракота"."""
    words = rest.split(' ')
    # feminine accusative left by the verb reading: adjective -ую/-юю or a noun -у/-ю (лестницу, колонну)
    fem = bool(re.search(r'(ую|юю)$', words[0])) or (len(words[0]) > 3 and bool(re.search(r'[^ую][ую]$', words[0])))
    out = []
    for w in words:
        if fem and re.search(r'[а-яё]', w):
            w = re.sub(r'ую$', 'ая', w)
            w = re.sub(r'юю$', 'яя', w)
            if not re.search(r'(ая|яя)$', w):
                w = re.sub(r'у$', 'а', w)
                w = re.sub(r'ю$', 'я', w)
        out.append(w if w in KEEP_CAPS or not w[:1].isupper() or not re.match(r'[А-ЯЁ]', w) else w[:1].lower() + w[1:])
    head = out[0]
    if re.search(r'(ая|яя|а|я)$', head):
        adj = 'Тёсаная'
    elif re.search(r'(ые|ие|ы|и)$', head):
        adj = 'Тёсаные'
    elif re.search(r'(ое|ее|о|е)$', head):
        adj = 'Тёсаное'
    else:
        adj = 'Тёсаный'
    return ' '.join([adj] + out)


def fix(t, src):
    t = context_fix(t, src)
    for p, r in GLOSSARY:
        t = p.sub(r, t)
    # keep the source's leading capital (glossary swaps can lowercase the first word)
    return t[:1].upper() + t[1:] if src[:1].isupper() and t[:1].islower() else t

def tr(src):
    for kind, table in (('curated', cl), ('mt', mt)):
        t = table.get(src)
        if t and kind == 'mt':
            t = fix(t, src)
        if t and sorted(PH.findall(t)) == sorted(PH.findall(src)):
            stat[kind] += 1
            return t
    stat['english'] += 1
    return src

langs = collections.defaultdict(dict)
for ns, d in todo.items():
    for k, v in d.items():
        langs[ns][k] = tr(v)
for k, v in quest_en.items():
    langs['prominence_quests'][k] = tr(v)
# advancement keys used by the Paxi override datapack (advancements.py)
adv_en = json.load(open(D + '/adv_en.json', encoding='utf-8')) if os.path.exists(D + '/adv_en.json') else {}
for k, v in adv_en.items():
    langs['prominence_quests'][k] = tr(v)
quest_en_out.update(adv_en)
# mods whose own Russian file the game skips (ru_RU.json name case, broken JSON): carry it in the pack;
# scan.py counts those files as existing, so their keys are not in todo.json
root = os.path.dirname(D)
for j in glob.glob(root + '/mods/*.jar'):
    try:
        z = zipfile.ZipFile(j)
    except Exception:
        continue
    for n in z.namelist():
        m = re.match(r'assets/([^/]+)/lang/(ru_ru)\.json$', n, re.I)
        if not m:
            continue
        t = z.read(n).decode('utf-8-sig', 'replace')
        try:
            d = json.loads(t)
            if m.group(2) == 'ru_ru':
                continue
        except Exception:
            # usually a missing comma between entries
            try:
                d = json.loads(re.sub(r'"[ \t]*\n(\s*")', r'",\n\1', t), strict=False)
            except Exception:
                continue
        for k, v in d.items():
            langs[m.group(1).lower()].setdefault(k, v)
# TACZ gunpacks (tacz/*.zip) load as resource packs below ours, so their Russian goes into this pack too
# (hand translations in cl_tacz.json; tacz_packs.py has already turned their lang files into strict JSON)
for g in glob.glob(root + '/tacz/*.zip'):
    gz = zipfile.ZipFile(g)
    for n in gz.namelist():
        m = re.match(r'assets/([^/]+)/lang/en_us\.json$', n)
        if m:
            for k, v in json.loads(gz.read(n).decode('utf-8-sig'), strict=False).items():
                langs[m.group(1)].setdefault(k, tr(v))
# gun packs exported to tacz/<folder>/ by their mods (Elite X Quality Guns); TACZ's own default pack ships ru_ru and is
# skipped. User's wish (2026-11-18): descriptions in Russian, gun/item names (*.name) stay as the author wrote them.
for g in glob.glob(root + '/tacz/*/assets/*/lang/en_us.json'):
    if os.path.exists(os.path.join(os.path.dirname(g), 'ru_ru.json')):
        continue
    ns = os.path.basename(os.path.dirname(os.path.dirname(g)))
    for k, v in json.loads(open(g, encoding='utf-8-sig').read(), strict=False).items():
        langs[ns].setdefault(k, v if k.endswith('.name') else tr(v))
# keys no mod ships in English (biome and Traveler's Titles dimension names), written directly in Russian
extra = json.load(open(D + '/extra_ru.json', encoding='utf-8')) if os.path.exists(D + '/extra_ru.json') else {}
for ns, d in extra.items():
    langs[ns].update(d)

# Quest and advancement text is shown through Text.translatable, which accepts only %s and %%: a bare '%' ("15% chance",
# "(5%)") makes Minecraft print "Format error: <text>" instead. These strings take no arguments, so every bare '%' is doubled.
def mc_percent(t):
    return re.sub(r'%%|%', '%%', t) if isinstance(t, str) else t

langs['prominence_quests'] = {k: mc_percent(v) for k, v in langs['prominence_quests'].items()}
# the safe fixes of lint_ru.py on every string, whatever its source (MT cache, cl_*.json, carried mod files)
sys.path.insert(0, S)
import ru_rules  # noqa: E402
for ns in langs:
    langs[ns] = {k: ru_rules.autofix(v, k) for k, v in langs[ns].items()}
quest_en_out = {k: mc_percent(v) for k, v in quest_en_out.items()}

with zipfile.ZipFile(out_zip, 'w', zipfile.ZIP_DEFLATED) as z:
    z.writestr('pack.mcmeta', json.dumps({'pack': {'pack_format': 15, 'description': '§6Prominence II §f— русский перевод модов и квестов'}}, ensure_ascii=False, indent=2))
    for ns, d in sorted(langs.items()):
        z.writestr(f'assets/{ns}/lang/ru_ru.json', json.dumps(d, ensure_ascii=False, indent=1, sort_keys=True))
    # English fallback for quest keys, so the quests still read fine in English
    z.writestr('assets/prominence_quests/lang/en_us.json', json.dumps(quest_en_out, ensure_ascii=False, indent=1, sort_keys=True))
    # Patchouli guide books generated by books.py
    for f in glob.glob(D + '/books_out/**/*.json', recursive=True):
        z.write(f, os.path.relpath(f, D + '/books_out').replace('\\', '/'))
    # in-game guides generated by guides.py (Patchouli gaps, AE2/ExtendedAE guide pages, Things almanac)
    for f in glob.glob(D + '/guides_out/**/*', recursive=True):
        if os.path.isfile(f):
            z.write(f, os.path.relpath(f, D + '/guides_out').replace('\\', '/'))
    # pictures for quest descriptions drawn by quest_images.py
    for f in glob.glob(D + '/quest_images/**/*.png', recursive=True):
        z.write(f, os.path.relpath(f, D + '/quest_images').replace('\\', '/'))
    if os.path.exists(D + '/pack.png'):
        z.write(D + '/pack.png', 'pack.png')
print(dict(stat), 'namespaces', len(langs))
