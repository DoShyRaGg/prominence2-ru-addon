"""gen_lang_mode.py: the language-mode data (v1.2.0), run after gen_addon_data.py. Idempotent.

  set PROMINENCE_MC=<instance>/minecraft      (translated instance, read only: mod jars, Prominence_RU_data.zip)
  python scripts/gen_lang_mode.py

1. Patchouli book descriptions -> translation keys: the 8 book.json of Prominence_RU_data.zip were whole Russian files
   (Russian for every language). Now each changed string of the player's own book.json becomes a key
   ("keys" of a data_i18n target, applied by the core in both modes; the English goes to the local en_us), the Russian
   goes to prominence_addon ru_ru.json, and Prominence_RU_data.zip leaves the pack.
2. Lore books in English: data_i18n "lore_en" {md5 of a Russian string: English} from scripts/lore_en.json (translated
   with AI assistance); the core places them in the English mode.
3. AE2 / ExtendedAE / AE2 Things guide pages (AE2 15 has no language folders for them) move from Prominence_RU into
   their own resource pack Prominence_RU_guides, which the core turns on only in the Russian mode.
4. The yosbr default "lang:ru_ru" is no longer set: that kv op is marked "retire" (the core puts en_us back where it
   set ru_ru itself).
5. Our firearms skill trees (Russian only) -> {"translate": key, "fallback": English} (scripts/guns_en.json).
6. Issue #8: firearms chapter icons without the manual Gunpowder Revolution gun pack (Antiques revolver, gunpowder
   icons and a note on the two quests that need that pack).
Afterwards: `packwiz refresh` in pack/.
"""
import hashlib, json, os, re, shutil, sys, zipfile
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
PACK = os.path.join(HERE, '..', 'pack')
ADDON = os.path.join(PACK, 'prominence-addon')
RUPACK = os.path.join(PACK, 'resourcepacks', 'Prominence_RU')
GUIDES = os.path.join(PACK, 'resourcepacks', 'Prominence_RU_guides')
DATA_ZIP = os.path.join(PACK, 'config', 'paxi', 'datapacks', 'Prominence_RU_data.zip')
MC = os.environ.get('PROMINENCE_MC')
CYR = re.compile('[Ѐ-ӿ]')


def md5(s):
    return hashlib.md5(s.encode('utf-8')).hexdigest()[:12]


def load(p):
    return json.load(open(p, encoding='utf-8'))


data_path = os.path.join(ADDON, 'data_i18n.json')
data = load(data_path)
targets = data['targets']
report = {}

# ---------------------------------------------------------------- 1. Patchouli books -> keys
ru_lang_path = os.path.join(RUPACK, 'assets', 'prominence_addon', 'lang', 'ru_ru.json')
ru_lang = load(ru_lang_path)
src_zip = DATA_ZIP if os.path.exists(DATA_ZIP) else (os.path.join(MC, 'config', 'paxi', 'datapacks', 'Prominence_RU_data.zip') if MC else None)
have_keyed = [t for t in targets if t.get('keys')]
if src_zip and os.path.exists(src_zip):
    if not MC:
        raise SystemExit('set PROMINENCE_MC (the mod jars hold the English book.json)')
    jars = {}
    for f in sorted(os.listdir(os.path.join(MC, 'mods'))):
        if not f.endswith('.jar'):
            continue
        try:
            z = zipfile.ZipFile(os.path.join(MC, 'mods', f))
            m = re.search(r'"id"\s*:\s*"([^"]+)"', z.read('fabric.mod.json').decode('utf-8', 'replace'))
            jars[f] = (m.group(1) if m else None, z)
        except (KeyError, zipfile.BadZipFile):
            pass
    zr = zipfile.ZipFile(src_zip)
    n_keys = 0
    for n in sorted(zr.namelist()):
        m = re.match(r'^data/([^/]+)/patchouli_books/([^/]+)/book\.json$', n)
        if not m:
            continue
        ru = json.loads(zr.read(n).decode('utf-8-sig'), strict=False)
        src = [(mid, z) for mid, z in jars.values() if mid and n in z.namelist()]
        if not src:
            print('  !! no mod has', n)
            continue
        mid, z = src[0]
        en = json.loads(z.read(n).decode('utf-8-sig'), strict=False)
        keys = {}
        for field, rv in ru.items():
            ev = en.get(field)
            if isinstance(rv, str) and isinstance(ev, str) and rv != ev and CYR.search(rv):
                key = f'prominence.book.{m.group(1)}.{m.group(2)}.{field}'
                keys[md5(ev)] = key
                ru_lang[key] = rv
                n_keys += 1
        targets[:] = [t for t in targets if t['path'] != n]
        targets.append({'modid': mid, 'path': n, 'kind': 'json', 'keys': keys})
    zr.close()
    json.dump(dict(sorted(ru_lang.items())), open(ru_lang_path, 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=1)
    if os.path.exists(DATA_ZIP):
        os.remove(DATA_ZIP)
    report['Patchouli books -> keys'] = f'{sum(1 for t in targets if t.get("keys"))} books, {n_keys} strings'
else:
    report['Patchouli books -> keys'] = f'already done ({len(have_keyed)} books)'

# ---------------------------------------------------------------- 2. lore books in English
lore = load(os.path.join(HERE, 'lore_en.json'))['books']
in_puts = set()


def walk(o):
    if isinstance(o, str):
        if CYR.search(o):
            in_puts.add(md5(o))
    elif isinstance(o, list):
        for x in o:
            walk(x)
    elif isinstance(o, dict):
        for x in o.values():
            walk(x)


for t in targets:
    for p in t.get('puts', []):
        walk(p)
lore_en = {}
for b in lore:
    if md5(b['ru']) != b['id']:
        raise SystemExit(f'lore_en.json: id {b["id"]} does not match its Russian text')
    if CYR.search(b['en']):
        raise SystemExit(f'lore_en.json: {b["id"]} has Cyrillic in the English text')
    lore_en[b['id']] = b['en']
data['lore_en'] = {k: lore_en[k] for k in sorted(lore_en)}
report['lore books: strings with English / without'] = (len(in_puts & set(lore_en)), sorted(in_puts - set(lore_en)))
report['lore_en entries not used by the books'] = sorted(set(lore_en) - in_puts)
json.dump(data, open(data_path, 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=0)

# ---------------------------------------------------------------- 3. guides into their own pack
moved = 0
for ns in ('ae2', 'extendedae', 'ae2things'):
    src = os.path.join(RUPACK, 'assets', ns, 'ae2guide')
    if os.path.isdir(src):
        dst = os.path.join(GUIDES, 'assets', ns, 'ae2guide')
        if os.path.exists(dst):
            shutil.rmtree(dst)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        moved += sum(len(fs) for _, _, fs in os.walk(src))
        shutil.move(src, dst)
os.makedirs(GUIDES, exist_ok=True)
with open(os.path.join(GUIDES, 'pack.mcmeta'), 'w', encoding='utf-8', newline='\n') as f:
    f.write(json.dumps({'pack': {'pack_format': 15, 'description':
                                 '§6Prominence II §f— русские гайды AE2 и ExtendedAE (включается аддоном в русском режиме)'}},
                       ensure_ascii=False, indent=2) + '\n')
report['guide pages moved to Prominence_RU_guides'] = moved

# ---------------------------------------------------------------- 4. yosbr lang:ru_ru retired
pp = os.path.join(ADDON, 'patches.json')
patches = load(pp)
retired = 0
for p in patches['patches']:
    for kv in p.get('kv', []):
        if p['file'] == 'config/yosbr/options.txt' and kv['key'] == 'lang' and not kv.get('retire'):
            kv['retire'] = True
            retired += 1
if retired:
    json.dump(patches, open(pp, 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=1)
report['yosbr lang op retired'] = retired

# ---------------------------------------------------------------- 5. firearms skill trees: keys + English fallback
G = load(os.path.join(HERE, 'guns_en.json'))
STAT = re.compile(r'^(§f\S+ )(§[0-9a-f])([+-]?\d+(?:\.\d+)?%?) §7(.+)$')
missing = []


def en_title(s):
    m = re.match(r'^((?:§[0-9a-fk-or]|[^§Ѐ-ӿ])*)([^§]+)$', s)
    t = G['titles'].get(m.group(2)) if m else None
    if t is None:
        missing.append(s)
        return None
    return m.group(1) + t


def en_line(line):
    m = re.match(r'^(§f\S+ )(.+)$', line)
    if m and m.group(2) in G['lines']:
        return m.group(1) + G['lines'][m.group(2)]
    m = STAT.match(line)
    if m and m.group(4) in G['effects']:
        return f'{m.group(1)}{m.group(2)}{m.group(3)} §7{G["effects"][m.group(4)]}'
    missing.append(line)
    return None


def en_desc(s):
    parts = s.split('\n \n')
    head = parts[0]
    if not head.startswith('§7') or head[2:] not in G['sentences']:
        missing.append(head)
        return None
    out = ['§7' + G['sentences'][head[2:]]]
    for p in parts[1:]:
        lines = [en_line(x) for x in p.split('\n')]
        if None in lines:
            return None
        out.append('\n'.join(lines))
    return '\n \n'.join(out)


def conv(o, k=None):
    if isinstance(o, str) and k in ('title', 'description') and CYR.search(o):
        en = en_title(o) if k == 'title' else en_desc(o)
        if en is None:
            return o
        key = 'prominence.guns.' + md5(o)
        ru_lang[key] = o
        conv.n += 1
        return {'translate': key, 'fallback': en}
    if isinstance(o, list):
        return [conv(x, k) for x in o]
    if isinstance(o, dict):
        return {kk: conv(v, kk) for kk, v in o.items()}
    return o


conv.n = 0
sk = os.path.join(PACK, 'config', 'puffish_skills', 'categories')
for d in sorted(os.listdir(sk)):
    if not d.startswith('guns_'):
        continue
    for f in sorted(os.listdir(os.path.join(sk, d))):
        p = os.path.join(sk, d, f)
        raw = open(p, 'rb').read()
        j = json.loads(raw.decode('utf-8'))
        before = conv.n
        out = conv(j)
        if conv.n != before:
            text = json.dumps(out, ensure_ascii=False, indent=2) + ('\n' if raw.endswith(b'\n') else '')
            open(p, 'wb').write(text.replace('\n', '\r\n').encode('utf-8') if b'\r\n' in raw else text.encode('utf-8'))
json.dump(dict(sorted(ru_lang.items())), open(ru_lang_path, 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=1)
report['firearms trees: strings to keys this run'] = conv.n
if missing:
    raise SystemExit('firearms trees: no English for ' + repr(missing[:5]))

# ---------------------------------------------------------------- 6. issue #8: firearms quests without Gunpowder Revolution
# That gun pack is a manual download (excluded from the CurseForge API). The chapter and its first quest show a gun of
# the always-installed Antiques pack; the two quests about Gunpowder Revolution itself get a gunpowder icon and a note.
CH = os.path.join(PACK, 'config', 'ftbquests', 'quests', 'chapters', 'firearms.snbt')
QL = os.path.join(RUPACK, 'assets', 'prominence_quests', 'lang')
NOTE_EN = '§cNeeds the optional Gunpowder Revolution gun pack: download it by hand, see the addon README.'
NOTE_RU = '§cНужен необязательный ганпак Gunpowder Revolution: его скачивают вручную, см. README аддона.'
note_key = 'prominence.quest.' + md5(NOTE_EN)
ch = open(CH, encoding='utf-8').read()
before = ch
GUN = '\t{ind}icon: {{\n\t{ind}\tCount: 1\n\t{ind}\tid: "tacz:modern_kinetic_gun"\n\t{ind}\ttag: {{\n\t{ind}\t\tGunId: "{gun}"\n\t{ind}\t}}\n\t{ind}}}\n'
# the chapter icon (one tab) and the first quest's icon (three tabs)
for ind in ('', '\t\t'):
    ch = ch.replace(GUN.format(ind=ind, gun='hamster:colt1873'), GUN.format(ind=ind, gun='antiques:reichs79'), 1)
for qid, desc_key in (('6F80EFD0E4BC0BAB', 'f4b1db4f4e2a'), ('3258C3D0BEA6CD55', 'ef73977a6176')):
    i = ch.index(f'id: "{qid}"')
    s = ch.rindex('\t\t{\n', 0, i)
    e = ch.index('\n\t\t}', i)
    block = ch[s:e]
    nb = block.replace(f'description: ["{{prominence.quest.{desc_key}}}"]',
                       f'description: [\n\t\t\t\t"{{prominence.quest.{desc_key}}}"\n\t\t\t\t""\n\t\t\t\t"{{{note_key}}}"\n\t\t\t]')
    nb = re.sub(r'(\n\t\t\ticon: \{\n\t\t\t\tCount: 1\n\t\t\t\tid: )"tacz:modern_kinetic_gun"\n\t\t\t\ttag: \{\n\t\t\t\t\tGunId: "hamster:[a-z0-9_]+"\n\t\t\t\t\}\n',
                r'\1"minecraft:gunpowder"\n', nb)
    ch = ch[:s] + nb + ch[e:]
if ch != before:
    open(CH, 'w', encoding='utf-8', newline='\n').write(ch)
for lang, text in (('en_us', NOTE_EN), ('ru_ru', NOTE_RU)):
    p = os.path.join(QL, lang + '.json')
    j = load(p)
    if j.get(note_key) != text:
        j[note_key] = text
        json.dump(dict(sorted(j.items())), open(p, 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=1)
report['#8 firearms quests changed'] = ch != before
report['#8 hamster guns left in the chapter (only quest tasks)'] = ch.count('GunId: "hamster:')

for k, v in report.items():
    print(f'{k}: {v}')
