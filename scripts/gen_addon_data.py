"""gen_addon_data.py: build the data the addon core applies on the player's machine, from a translated instance
and the original Prominence II mrpack. Nothing of Prominence's own text goes into the output: only md5 hashes of
English strings, our Russian text, config hunks of the keys we change, and our own files.

  set PROMINENCE_MC=<instance>/minecraft      (translated instance, read only)
  set PROMINENCE_MRPACK=<path>/Prominence_v4.3.1.mrpack
  set PROMINENCE_MC_OVERLAY=<dir>               (optional, see OVERLAY below)
  python scripts/gen_addon_data.py

Writes into pack/:
  prominence-addon/patches.json      config hunks (old -> new lines), applied only where the old text is still there
  prominence-addon/data_i18n.json    direct Russian replacements for data files (structure/loot books, NPC dialogue,
                                     mini-boss names) + FancyMenu tips: {md5: ru}; targets: which mod files to read
  resourcepacks/Prominence_RU/assets/prominence_addon/lang/ru_ru.json   skill tree + menu keys
  resourcepacks/Prominence_RU/assets/prominence_quests/lang/en_us.json  only the keys of OUR quest chapters
  config/ftbquests/quests/chapters/<our chapters>, config/puffish_skills/categories/guns_*/  (our files)
  config/paxi/datapacks/Prominence_RU_data.zip   the 8 Patchouli book.json (approved as files)
Then run scripts/gen_lang_mode.py (language-mode data: Patchouli books to keys, which also removes that zip again,
English lore books, the Russian guides pack, yosbr lang retired) and `packwiz refresh` in pack/.
"""
import difflib, hashlib, io, json, os, re, shutil, sys, zipfile
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'lib'))
import nbtio  # noqa: E402
import icon_glyphs  # noqa: E402

MC = os.environ.get('PROMINENCE_MC')
MRPACK = os.environ.get('PROMINENCE_MRPACK')
if not MC or not MRPACK:
    raise SystemExit('set PROMINENCE_MC and PROMINENCE_MRPACK')
PACK = os.path.join(HERE, '..', 'pack')
ADDON = os.path.join(PACK, 'prominence-addon')
RUPACK = os.path.join(PACK, 'resourcepacks', 'Prominence_RU')
os.makedirs(ADDON, exist_ok=True)
Z = zipfile.ZipFile(MRPACK)
ORIG = {n[len('overrides/'):]: n for n in Z.namelist() if n.startswith('overrides/') and not n.endswith('/')}


def md5(s):
    return hashlib.md5(s.encode('utf-8')).hexdigest()[:12]


def orig_text(rel):
    return Z.read(ORIG[rel]).decode('utf-8').replace('\r\n', '\n')


OVERLAY = os.environ.get('PROMINENCE_MC_OVERLAY')  # optional: files that stand in for the instance's own while it is still on
# the previous base (a config the new base changed, merged with our keys by hand); same relative paths as under minecraft/


def mine_text(rel):
    p = os.path.join(OVERLAY, rel) if OVERLAY and os.path.exists(os.path.join(OVERLAY, rel)) else os.path.join(MC, rel)
    return open(p, encoding='utf-8').read().replace('\r\n', '\n')


report = {}

# ---------------------------------------------------------------- 1. config hunks
ALL = lambda old, new: True  # noqa: E731
PATCH_FILES = {
    'config/ae2/common.json': ALL,
    'config/blur.json': ALL,
    'config/custom_entity_attributes/advanced.json5': ALL,
    'config/emi_loot_config.toml': ALL,
    'config/entity_model_features.json': ALL,
    # LambDynLights until 4.2.0; 4.3.0 replaced it with its fork Sodium Dynamic Lights: the same choice (fast mode, no
    # first-person light) on the fork's file
    'config/sodiumdynamiclights-client.toml': lambda old, new: re.search(r'^\s*(self|mode|tnt)\s*=', '\n'.join(old + new), re.M),
    'config/presencefootsteps/userconfig.json': ALL,
    'config/resourcepackoverrides.json': ALL,
    'config/spark/config.json': ALL,
    'config/visuality.json': ALL,
    'config/xaero/world-map/profiles/default.cfg': ALL,
    'config/xaeroworldmap.txt': ALL,
    'config/yigd.json': ALL,
    'config/zenith/adventure.cfg': ALL,
}
RENAME = [('file/Prominence_RU.zip', 'file/Prominence_RU')]  # the pack ships as a folder


def hunks(a, b, keep, rel):
    """minimal unique (old, new) line snippets turning a into b"""
    al, bl = a.split('\n'), b.split('\n')
    out = []
    sm = difflib.SequenceMatcher(None, al, bl, autojunk=False)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == 'equal':
            continue
        if not keep(al[i1:i2], bl[j1:j2]):
            continue
        for ctx in range(0, 6):
            s, e = max(0, i1 - ctx), min(len(al), i2 + ctx)
            if ctx == 0 and i1 == i2:
                continue  # pure insertion needs an anchor
            old = '\n'.join(al[s:e])
            new = '\n'.join(al[s:i1] + bl[j1:j2] + al[i2:e])
            if old and a.count(old) == 1 and b.count(new) >= 1:
                for x, y in RENAME:
                    new = new.replace(x, y)
                out.append({'old': old, 'new': new})
                break
        else:
            print('  !! no unique context for a hunk in', rel, al[i1:i2][:1], bl[j1:j2][:1])
    return out


patches = []
for rel, keep in PATCH_FILES.items():
    hs = hunks(orig_text(rel), mine_text(rel), keep, rel)
    patches.append({'file': rel, 'hunks': hs})
    report.setdefault('patch hunks', {})[rel] = len(hs)

# chapter_groups.snbt: our group line, applied after the quest key step (core runs quests first)
src = open(os.path.join(MC, 'ru_translation_tools', 'quests.py'), encoding='utf-8').read().split('for f in glob.glob(qdir')[0]
g = {}
exec(src.replace('qdir, out = sys.argv[1], sys.argv[2]', 'qdir, out = None, None')
     .replace("en = json.load(open(out, encoding='utf-8')) if os.path.exists(out) else {}", 'en = {}'), g)
# options.txt style (key:value per line): per-key ops, old value checked
def kv(text):
    d = {}
    for l in text.split('\n'):
        if ':' in l:
            k, v = l.split(':', 1)
            d[k] = v
    return d


for rel in ('config/yosbr/options.txt',):
    a, b = kv(orig_text(rel)), kv(mine_text(rel))
    ops = []
    for k in list(a) + [k for k in b if k not in a]:
        if k.startswith('key_'):
            continue  # key bindings: scripts/gen_keys.py -> keys.json (the yosbr file never reaches existing players)
        if a.get(k) != b.get(k):
            nv = b.get(k)
            for x, y in RENAME:
                nv = nv.replace(x, y) if nv else nv
            ops.append({'key': k, 'old': a.get(k), 'new': nv})
    patches.append({'file': rel, 'kv': ops})
    report.setdefault('patch hunks', {})[rel] = f'{len(ops)} keys'
pc = 'config/puffish_skills/config.json'
a_c, b_c = json.loads(orig_text(pc))['categories'], json.loads(mine_text(pc))['categories']
assert all(c in b_c for c in a_c), 'base categories removed?'
added = [c for c in b_c if c not in a_c]
patches.append({'file': pc, 'json_list_insert': {'path': ['categories'], 'after': b_c[b_c.index(added[0]) - 1], 'values': added}})
report.setdefault('patch hunks', {})[pc] = 'insert ' + ', '.join(added)
cg = 'config/ftbquests/quests/chapter_groups.snbt'
patches.append({'file': cg, 'after': 'quests', 'hunks': hunks(g['process'](orig_text(cg)), mine_text(cg), ALL, cg)})
# hand patches for files the pack does not ship (written by a mod at run time), so there is nothing to diff against.
# Issue #25: Essential's loader waits on a modal "Essential Mod Update!" window before the game loads when an update is
# pending and autoUpdate=with-prompt (its default); false = load the installed version, ask nothing. Only the default
# value is replaced (a player's own choice stays); a missing file (Essential not run once yet) is retried next launch.
ESSENTIAL_STAGE2 = 'essential/loader/stage1/fabric/stage2.fabric_1.20.1.properties'
# The loader itself has the same switch in its stage-2 file ("Essential Loader Update!" window, seen 2026-12-08 with 1.8.3).
HAND_PATCHES = [
    {'file': 'essential/essential-loader.properties', 'hunks': [{'old': 'autoUpdate=with-prompt', 'new': 'autoUpdate=false'}]},
    {'file': ESSENTIAL_STAGE2, 'hunks': [{'old': 'autoUpdate=with-prompt', 'new': 'autoUpdate=false'}]},
    # (4.1.12 only: doPopUpLogging = false in config/euphoria_patcher/settings.toml hid Euphoria Patcher 1.11.2's red
    # "FILE VERIFICATION FAILED" overlay; 4.2.0 ships Euphoria Patcher 1.11.7, which knows Complementary r5.10.1.)
]
patches += HAND_PATCHES
# the lite profile (pack/lite.json) applies only client-side patches; the core undoes the others when lite is chosen
LITE_PATCHES = {'config/blur.json', 'config/emi_loot_config.toml', 'config/entity_model_features.json', 'config/sodiumdynamiclights-client.toml',
                'config/presencefootsteps/userconfig.json', 'config/resourcepackoverrides.json', 'config/spark/config.json',
                'config/visuality.json', 'config/xaero/world-map/profiles/default.cfg', 'config/xaeroworldmap.txt',
                'config/yosbr/options.txt', 'essential/essential-loader.properties', ESSENTIAL_STAGE2}
patches = [dict([('file', p['file'])] + ([('lite', True)] if p['file'] in LITE_PATCHES else []) + [(k, v) for k, v in p.items() if k != 'file'])
           for p in patches]
report.setdefault('patch hunks', {}).update({p['file']: '%d (hand)' % len(p['hunks']) for p in HAND_PATCHES})
json.dump({'version': 1, 'patches': patches}, open(os.path.join(ADDON, 'patches.json'), 'w', encoding='utf-8', newline='\n'),
          ensure_ascii=False, indent=1)

# ---------------------------------------------------------------- 2. skill trees + FancyMenu -> keys
addon_ru = {}


def pair_json(a, b, path, out):
    if isinstance(a, str) and isinstance(b, str):
        if a != b:
            out.append((path, a, b))
    elif isinstance(a, dict) and isinstance(b, dict):
        for k in a:
            if k in b:
                pair_json(a[k], b[k], path + '.' + k, out)
    elif isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        for i, (x, y) in enumerate(zip(a, b)):
            pair_json(x, y, path + f'[{i}]', out)
    elif a != b:
        out.append((path, a, b))


nonstr = []
n_sk = 0
for rel in sorted(r for r in ORIG if r.startswith('config/puffish_skills/categories/') and r.endswith('.json')):
    if not os.path.exists(os.path.join(MC, rel)):
        continue
    pairs = []
    pair_json(json.loads(orig_text(rel)), json.loads(mine_text(rel)), '', pairs)
    for p, a, b in pairs:
        if isinstance(a, str) and isinstance(b, str):
            addon_ru['prominence.skill.' + md5(a)] = b
            n_sk += 1
        else:
            nonstr.append((rel, p, a, b))
report['skill strings'] = n_sk
report['skill non-text differences'] = nonstr[:10]

# Since 4.1.12 the base keys most skill-tree texts ({"translate": "prominence.skills.<tree>.<node>.title"}) with the
# English in its Paxi pack config/paxi/resourcepacks/Prominence Skill Trees.zip. Each of those keys gets our Russian:
# the hash key of the same English made above (instance with literal texts), else the value this script wrote last time
# (the committed ru_ru.json), else the old hash key there. Texts we keep in English (names) fall back to the base.
SKILL_PACK = 'config/paxi/resourcepacks/Prominence Skill Trees.zip'
n_sk_keys, sk_missing = 0, []
SKILL_KEYS = set()  # the base's skill-tree keys and the hash keys of their English: overrides.json may set these
if SKILL_PACK in ORIG:
    sk_en = json.loads(zipfile.ZipFile(io.BytesIO(Z.read(ORIG[SKILL_PACK]))).read('assets/prominence/lang/en_us.json')
                       .decode('utf-8-sig'))
    prev_p = os.path.join(RUPACK, 'assets', 'prominence_addon', 'lang', 'ru_ru.json')
    prev = json.load(open(prev_p, encoding='utf-8')) if os.path.exists(prev_p) else {}
    for k, en in sk_en.items():
        h = 'prominence.skill.' + md5(en)
        SKILL_KEYS.update((k, h))
        ru = addon_ru.get(h) or prev.get(k) or prev.get(h)
        if ru and ru != en:
            addon_ru[k] = ru
            n_sk_keys += 1
        else:
            sk_missing.append(k)
# hash keys of literal skill-tree texts from the bases before 4.1.12 (the core turned those texts into
# {"translate": "prominence.skill.<md5>"} in the instance): no base text gives them any more, they stay for such files
if SKILL_PACK in ORIG:
    for h, v in prev.items():
        if h.startswith('prominence.skill.') and h not in addon_ru:
            addon_ru[h] = v
report['skill tree keys (base Paxi pack)'] = n_sk_keys
report['skill tree keys left in English'] = sk_missing[:20]

KV = re.compile(r'^(\s*)([A-Za-z0-9_.\-]+)\s*=\s?(.*)$')
tips = {}
n_fm = 0
for rel in sorted(r for r in ORIG if r.startswith('config/fancymenu/') and r.endswith('.txt')):
    if not os.path.exists(os.path.join(MC, rel)):
        continue
    a, b = orig_text(rel).split('\n'), mine_text(rel).split('\n')
    if a == b:
        continue
    if len(a) != len(b):
        print('  !! line count differs', rel); continue
    for x, y in zip(a, b):
        if x == y:
            continue
        if rel.endswith('assets/tips.txt'):
            tips[md5(x)] = y; continue
        mx, my = KV.match(x), KV.match(y)
        if mx and my and mx.group(2) == my.group(2):
            # FancyMenu's "local" placeholder goes through I18n.get = String.format: '%' (also in its %n% line breaks) must be '%%'
            addon_ru['prominence.menu.' + md5(mx.group(3))] = my.group(3).replace('%', '%%')
            n_fm += 1
        else:
            print('  !! not a key = value pair', rel, x[:60])
report['fancymenu strings'] = n_fm
report['fancymenu tips'] = len(tips)
# tips the base still shows although they are out of date: the core removes them in both languages; the md5 of our old
# Russian goes along, for tips.txt files already translated. (Until 4.2.0: the Halloween lines left in since 2024, "Have a
# Spooky Season!" and "Boo!"; 4.3.0 rewrote the tips without them.)
TIPS_DROP = []
tips_drop = []
for e in TIPS_DROP:
    tips_drop.append(md5(e))
    if md5(e) in tips:
        tips_drop.append(md5(tips.pop(md5(e))))
    else:
        print('  !! TIPS_DROP: no such tip in the base', e)
report['fancymenu tips dropped'] = len(TIPS_DROP)
# shorter Russian for buttons where the full translation doesn't fit (seen on screenshots, v1.1.1); key = the English text
MENU_SHORT = {
    'Issue Report & Feedback': 'Ошибки и отзывы',
    'Performance Guide': 'Гайд по FPS',
    'Accesibility': 'Доступность',
    'Report an Issue or Bug': 'Сообщить об ошибке',
    'Report an Issue': 'Сообщить об ошибке',
    'CurseForge Page': 'На CurseForge',
    'Join our discord!': 'Наш Discord!',
    'Support us on Patreon': 'Поддержать на Patreon',
    'Teleport to The Timekeep': 'В Хранилище времени',
    'Listen to the Original Soundtrack': 'Саундтрек',
}
for e, r in MENU_SHORT.items():
    if 'prominence.menu.' + md5(e) in addon_ru:
        addon_ru['prominence.menu.' + md5(e)] = r
    else:
        print('  !! MENU_SHORT: no such menu text', e)
# hand fixes kept in the repository (resourcepack/overrides.json, namespace prominence_addon; build.py skips it): e.g. the
# translated instance still has the old Russian for a text the new base changed. A key that no English text of the base
# gives any more is reported, not written.
n_ov = 0
for g_ov in json.load(open(os.path.join(HERE, '..', 'resourcepack', 'overrides.json'), encoding='utf-8'))['groups']:
    for k, v in g_ov['set'].get('prominence_addon', {}).items():
        if k in addon_ru or k in SKILL_KEYS:
            addon_ru[k] = v
            n_ov += 1
        else:
            print('  !! overrides.json: no such skill/menu text in the base any more:', k)
report['overrides.json applied'] = n_ov
os.makedirs(os.path.join(RUPACK, 'assets', 'prominence_addon', 'lang'), exist_ok=True)
addon_ru = icon_glyphs.restore_tree(addon_ru)  # font icons the machine translation turned into common characters
json.dump(addon_ru, open(os.path.join(RUPACK, 'assets', 'prominence_addon', 'lang', 'ru_ru.json'), 'w', encoding='utf-8', newline='\n'),
          ensure_ascii=False, indent=1, sort_keys=True)

# ---------------------------------------------------------------- 3. data files: books in structures/loot, dialogue, mini-bosses
DP = os.path.join(MC, 'config', 'paxi', 'datapacks')
# while the instance is still on the previous base, OVERLAY/mods (the new base's jars, e.g. a test instance's mods folder)
# and OVERLAY/config/paxi/datapacks/<our zip> (rebuilt against those jars) stand in for the instance's own
MODS_DIR = os.path.join(OVERLAY, 'mods') if OVERLAY and os.path.isdir(os.path.join(OVERLAY, 'mods')) else os.path.join(MC, 'mods')


def dp_zip(name):
    o = os.path.join(OVERLAY, 'config', 'paxi', 'datapacks', name) if OVERLAY else None
    return o if o and os.path.exists(o) else os.path.join(DP, name)


mods = {}
for f in os.listdir(MODS_DIR):
    if f.endswith('.jar'):
        try:
            zz = zipfile.ZipFile(os.path.join(MODS_DIR, f))
            m = re.search(r'"id"\s*:\s*"([^"]+)"', zz.read('fabric.mod.json').decode('utf-8', 'replace'))
            mods[f] = (m.group(1) if m else None, zz)
        except Exception:
            pass


_nested = None  # {path inside a nested jar: [(mod file, nested jar name)]}, built once: reopening every nested jar per path took minutes
_inner = {}


def _nested_index():
    idx = {}
    for f, (mid, zz) in mods.items():
        if f.startswith('prominence-'):
            continue
        for n in zz.namelist():  # jar-in-jar
            if n.startswith('META-INF/jars/') and n.endswith('.jar'):
                for path in zipfile.ZipFile(io.BytesIO(zz.read(n))).NameToInfo:
                    if path.startswith(('data/', 'assets/')):
                        idx.setdefault(path, {}).setdefault(f, []).append(n)
    return idx


def find_in_mods(path):
    global _nested
    if _nested is None:
        _nested = _nested_index()
    out = []
    for f, (mid, zz) in sorted(mods.items()):
        if f.startswith('prominence-'):
            continue
        if path in zz.NameToInfo:
            out.append((mid, zz)); continue
        for n in _nested.get(path, {}).get(f, ()):
            if (f, n) not in _inner:
                inner = zipfile.ZipFile(io.BytesIO(zz.read(n)))
                m = re.search(r'"id"\s*:\s*"([^"]+)"', inner.read('fabric.mod.json').decode('utf-8', 'replace'))
                _inner[(f, n)] = (m.group(1) if m else mid, inner)
            out.append(_inner[(f, n)])
    return out


direct = {}
PAIRS = [0]
targets = []
unpaired = []
dropped_puts = [0]
puts = []      # our additions (lore books placed in empty lecterns/chests, new fields): applied on the player's copy


def enc(tv):
    """nbtio (type, payload) -> JSON-able [type, payload]"""
    t, v = tv
    if t == nbtio.COMPOUND:
        return [t, [[n, enc(c)] for n, c in v]]
    if t == nbtio.LIST:
        et, items = v
        return [t, [et, [enc((et, i))[1] for i in items]]]
    return [t, list(v) if isinstance(v, (list, tuple)) else v]


KEYED = {'blocks': ('pos',), 'entities': ('blockPos', 'pos'), 'Items': ('Slot',)}


def key_of(c, names):
    for nm in names:
        v = nbtio.cget(c, nm)
        if v is not None:
            return nm, (list(v[1][1]) if v[0] == nbtio.LIST else v[1])
    return None


IDENT = re.compile(r'[a-z0-9_:./\-]*')


def ident_pair(x, y):
    """records pairs where both sides look like identifiers (a jigsaw joint, an item or entity id). Some are our own
    edits (kept), but a NEW one after a base update usually means the base changed a structure or file under our
    translated copy (4.1.12: Integrated Villages 1.4.0 changed joints "rollable" -> "aligned" under our lore books): the
    report lists those so the copy gets rebuilt (lore_books.py) instead of the replacement undoing the base's change."""
    if IDENT.fullmatch(x) and IDENT.fullmatch(y):
        ident_pairs.append((x, y))
    return False


ident_pairs = []
try:
    _prev_direct = json.load(open(os.path.join(ADDON, 'data_i18n.json'), encoding='utf-8')).get('direct', {})
except Exception:
    _prev_direct = {}


def pair_tree(a, b, segs):
    """a/b: nbtio (type, payload) or json values; segs: path segments (str key, int index, {name: value} match)"""
    if isinstance(a, tuple) and isinstance(b, tuple):  # NBT
        ta, va = a
        tb, vb = b
        if ta != tb:
            unpaired.append(segs); return
        if ta == nbtio.STRING:
            if va != vb and not ident_pair(va, vb):
                direct[md5(va)] = vb
                PAIRS[0] += 1
        elif ta == nbtio.LIST:
            (ea, ia), (eb, ib) = va, vb
            last = segs[-1] if segs else None
            if ea == nbtio.STRING and (len(ia) != len(ib) or last == 'pages'):
                if ia != ib:
                    direct['L' + md5('\x00'.join(ia))] = ib
                    PAIRS[0] += 1
            elif eb == nbtio.COMPOUND and last in KEYED and (ea == nbtio.COMPOUND or not ia):
                ka = {repr(key_of(c, KEYED[last])): c for c in ia}
                for c in ib:
                    k = key_of(c, KEYED[last])
                    if k is None:
                        continue
                    if repr(k) in ka:
                        pair_tree((ea, ka[repr(k)]), (eb, c), segs + [{k[0]: k[1]}])
                    else:
                        puts.append({'path': segs, 'match': {k[0]: k[1]}, 'nbt': enc((eb, c))}); PAIRS[0] += 1
            elif len(ia) == len(ib):
                for i, (x, y) in enumerate(zip(ia, ib)):
                    pair_tree((ea, x), (eb, y), segs + [i])
            else:
                unpaired.append(segs)
        elif ta == nbtio.COMPOUND:
            da = dict(va)
            for n, tv in vb:
                if n in ('palette', 'palettes', 'DataVersion'):
                    continue
                if n in da:
                    pair_tree(da[n], tv, segs + [n])
                else:
                    puts.append({'path': segs + [n], 'nbt': enc(tv)}); PAIRS[0] += 1
        elif va != vb:
            unpaired.append(segs)
        return
    if isinstance(a, str) and isinstance(b, str):
        if a != b and not ident_pair(a, b):
            direct[md5(a)] = b
            PAIRS[0] += 1
    elif isinstance(a, dict) and isinstance(b, dict):
        for k in b:
            if k in a:
                pair_tree(a[k], b[k], segs + [k])
            else:
                puts.append({'path': segs + [k], 'json': b[k]}); PAIRS[0] += 1
    elif isinstance(a, list) and isinstance(b, list):
        if all(isinstance(x, str) for x in a + b) and len(a) != len(b):
            direct['L' + md5('\x00'.join(a))] = b
            PAIRS[0] += 1
        elif len(a) == len(b):
            for i, (x, y) in enumerate(zip(a, b)):
                pair_tree(x, y, segs + [i])
        else:
            unpaired.append(segs)
    elif a != b:
        unpaired.append(segs)


LOCAL = [('Prominence_RU_books.zip', None),
         ('Prominence_RU_data.zip', re.compile(r'^data/(prominent/prominent/dialogue|zenith/minibosses)/'))]
for dpname, only in LOCAL:
    zr = zipfile.ZipFile(dp_zip(dpname))
    for n in sorted(zr.namelist()):
        if n.endswith('/') or n == 'pack.mcmeta' or (only and not only.match(n)):
            continue
        src = find_in_mods(n)
        if not src:
            print('  !! no mod has', n); continue
        mid, zz = src[0]
        raw_o, raw_r = zz.read(n), zr.read(n)
        if n.endswith('.nbt'):
            a, b = nbtio.loads(raw_o)[1], nbtio.loads(raw_r)[1]
            kind = 'nbt'
        else:
            a, b = json.loads(raw_o.decode('utf-8-sig'), strict=False), json.loads(raw_r.decode('utf-8-sig'), strict=False)
            kind = 'json'
        before, nput = PAIRS[0], len(puts)
        pair_tree(a, b, [])
        t = {'modid': mid, 'path': n, 'kind': kind}
        # keep only our lore books (a put holding "pages", or a lectern Book/Page); other extra tags come from another mod version
        mine = [x for x in puts[nput:] if 'nbt' in x and ('"pages"' in json.dumps(x['nbt']) or x['path'][-1:] in (['Book'], ['Page']))]
        dropped_puts[0] += len(puts) - nput - len(mine)
        if mine:
            t['puts'] = mine
            del puts[nput:]
        if PAIRS[0] == before:
            print('  .. unchanged, skipped:', n)
        else:
            targets.append(t)
report['data targets'] = len(targets)
report['data replacements'] = len(direct)
new_ids = sorted({p for p in ident_pairs if md5(p[0]) not in _prev_direct})
report['data: NEW identifier replacements (base changed data under our copy? check before release)'] = new_ids[:10]
for x, y in new_ids:
    print('  !! new identifier replacement in data_i18n:', x, '->', y)
report['data additions (our books/fields)'] = sum(len(t.get('puts', [])) for t in targets)
report['data structural mismatches (ignored)'] = len(unpaired)
report['extra tags of other mod versions (ignored)'] = dropped_puts[0]
json.dump({'version': 1, 'direct': direct, 'tips': tips, 'tips_drop': tips_drop, 'targets': targets},
          open(os.path.join(ADDON, 'data_i18n.json'), 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=0)

# ---------------------------------------------------------------- 4. our own files
own_keys = set(json.load(open(os.path.join(HERE, '..', '.work', 'own_quest_keys.json')))) \
    if os.path.exists(os.path.join(HERE, '..', '.work', 'own_quest_keys.json')) else None
qdir = os.path.join(MC, 'config', 'ftbquests', 'quests', 'chapters')
ours = [f for f in sorted(os.listdir(qdir)) if 'config/ftbquests/quests/chapters/' + f not in ORIG]
dst = os.path.join(PACK, 'config', 'ftbquests', 'quests', 'chapters')
os.makedirs(dst, exist_ok=True)
used = set()
for f in ours:
    shutil.copy2(os.path.join(qdir, f), os.path.join(dst, f))
    used |= set(re.findall(r'\{(prominence\.quest\.[0-9a-f]{12})\}', open(os.path.join(qdir, f), encoding='utf-8').read()))
report['our chapters'] = ours
en_all = json.loads(open(os.path.join(RUPACK, 'assets', 'prominence_quests', 'lang', 'en_us.json'), encoding='utf-8').read())
en_own = {k: v for k, v in en_all.items() if k in used}
json.dump(en_own, open(os.path.join(RUPACK, 'assets', 'prominence_quests', 'lang', 'en_us.json'), 'w', encoding='utf-8', newline='\n'),
          ensure_ascii=False, indent=1, sort_keys=True)
report['en_us kept (our chapters) / dropped (generated locally or fallback)'] = (len(en_own), len(en_all) - len(en_own))
sdir = os.path.join(MC, 'config', 'puffish_skills', 'categories')
for d in sorted(os.listdir(sdir)):
    if d.startswith('guns_'):
        t = os.path.join(PACK, 'config', 'puffish_skills', 'categories', d)
        if os.path.exists(t):
            shutil.rmtree(t)
        shutil.copytree(os.path.join(sdir, d), t)
report['our skill trees'] = sorted(d for d in os.listdir(sdir) if d.startswith('guns_'))
zr = zipfile.ZipFile(dp_zip('Prominence_RU_data.zip'))
with zipfile.ZipFile(os.path.join(PACK, 'config', 'paxi', 'datapacks', 'Prominence_RU_data.zip'), 'w', zipfile.ZIP_DEFLATED) as zw:
    for n in zr.namelist():
        if n == 'pack.mcmeta' or re.match(r'^data/[^/]+/patchouli_books/[^/]+/book\.json$', n):
            zw.writestr(n, zr.read(n))
for k, v in report.items():
    print(f'{k}: {v}')
