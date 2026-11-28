"""tierify_extra.py: let Tierify roll qualities on the modded weapons/tools nothing tags for it.

How Tierify picks items (verifiers in the quality files; the pack's tierify-prominence-tweaks zip overrides all 156):
  melee   c:swords, c:melee_weapons            tools  c:axes, c:pickaxes, c:shovels, c:hoes
  ranged  c:bows, c:crossbows, c:ranged_weapons shields c:shields
  staves  wizards/paladins staves+wands, bards_rpg:two_mode_instrument
AutoTag (standalone mod + bundled in Tierify) fills these tags at runtime BY JAVA CLASS: SwordItem -> c:swords and
c:melee_weapons, TridentItem -> c:melee_weapons, Pickaxe/Axe/Shovel/HoeItem -> c:pickaxes/axes/shovels/hoes,
Bow/CrossbowItem -> c:bows/crossbows, RangedWeaponItem -> c:ranged_weapons, ShieldItem -> c:shields.
So only items outside those classes are missing: spears/hammers/skillets that are plain Items with attack damage,
knives, Better End hammers, some excavators. This writes them into the same tags (no Tierify file is overridden):
  weapons and knives -> c:melee_weapons (the pack's own Tierify tag, nothing else reads it)
  *Excavator*        -> c:shovels (the tweaks pack already does this for 5 excavators)
  *Hammer* tools     -> c:pickaxes (they mine like pickaxes)
Output: config/paxi/datapacks/Prominence_tierify_extra.zip (entries required: false).

Item list: tierify_items.json, made from an item dump (logs/items_dump.tsv). To refresh after adding mods:
  1. python -X utf8 prominence_patches/tierify_extra/itemdump/build.py <minecraft dir>   (adds mods/zz-prominence-itemdump.jar)
  2. start the game to the main menu (writes logs/items_dump.tsv), close it, DELETE mods/zz-prominence-itemdump.jar
  3. python -X utf8 prominence_patches/tierify_extra/tierify_extra.py --scan   (rewrites tierify_items.json, builds the zip)
"""
import collections, glob, io, json, os, re, sys, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
MC = os.path.abspath(os.path.join(HERE, '..', '..'))
ITEMS = os.path.join(HERE, 'tierify_items.json')
OUT = os.path.join(MC, 'config', 'paxi', 'datapacks', 'Prominence_tierify_extra.zip')
WORLD = os.path.join(MC, 'saves', os.environ.get('PROMINENCE_WORLD', 'world'))  # a world save to check the tags in

VERIFIER_TAGS = ['c:swords', 'c:melee_weapons', 'c:axes', 'c:pickaxes', 'c:shovels', 'c:hoes', 'c:bows', 'c:crossbows',
                 'c:ranged_weapons', 'c:shields', 'wizards:staves', 'wizards:wands', 'paladins:staves', 'paladins:wands',
                 'bards_rpg:two_mode_instrument']
# AutoTag class rules (intermediary names): any of these in the class chain = already covered at runtime
AUTOTAG = {'net.minecraft.class_1829', 'net.minecraft.class_1835', 'net.minecraft.class_1810', 'net.minecraft.class_1743',
           'net.minecraft.class_1821', 'net.minecraft.class_1794', 'net.minecraft.class_1753', 'net.minecraft.class_1764',
           'net.minecraft.class_1811', 'net.minecraft.class_1819', 'net.minecraft.class_1738'}
MINING_TOOL = 'net.minecraft.class_1766'
EXCLUDE = {'supplementaries:wrench', 'herbalbrews:jug'}  # utility items that happen to carry attack damage
EXCLUDE_NS = {'tacz'}


def pack_sources():
    srcs = glob.glob(os.path.join(MC, 'mods', '*.jar')) + glob.glob(os.path.join(MC, 'config', 'paxi', 'datapacks', '*.zip')) \
        + glob.glob(os.path.join(WORLD, 'datapacks', '*.zip'))
    return [s for s in srcs if os.path.basename(s) != os.path.basename(OUT)]


def file_tags():
    files = collections.defaultdict(list)

    def scan(z):
        for n in z.namelist():
            if n.endswith('.jar') or n.endswith('.zip'):
                try:
                    scan(zipfile.ZipFile(io.BytesIO(z.read(n))))
                except Exception:
                    pass
                continue
            m = re.match(r'data/([^/]+)/tags/items?/(.+)\.json$', n)
            if m:
                try:
                    files[m.group(1) + ':' + m.group(2)].append(json.loads(z.read(n).decode('utf-8', 'replace')).get('values', []))
                except Exception:
                    pass
    for p in pack_sources():
        try:
            scan(zipfile.ZipFile(p))
        except Exception:
            pass
    memo = {}

    def resolve(tag):
        if tag in memo:
            return memo[tag]
        out = memo[tag] = set()
        for vals in files.get(tag, []):
            for v in vals:
                vid = v['id'] if isinstance(v, dict) else v
                out |= resolve(vid[1:]) if vid.startswith('#') else {vid}
        return out
    return set().union(*(resolve(t) for t in VERIFIER_TAGS))


def scan_dump():
    covered = file_tags()
    out = collections.defaultdict(list)
    for line in open(os.path.join(MC, 'logs', 'items_dump.tsv'), encoding='utf-8', errors='replace'):
        parts = line.rstrip('\n').split('\t')
        if len(parts) < 4:
            continue
        iid, dur, attrs, types = parts
        chain = types.split('>')
        if iid in covered or iid in EXCLUDE or iid.split(':')[0] in EXCLUDE_NS or AUTOTAG & set(chain):
            continue
        cls = chain[0].rsplit('.', 1)[-1]
        atk = sum(float(a.split('=')[1]) for a in attrs.split(',') if a.startswith('minecraft:generic.attack_damage='))
        if MINING_TOOL in chain:
            tag = 'c:shovels' if 'Excavator' in cls else 'c:pickaxes' if 'Hammer' in cls else 'c:melee_weapons' if 'Knife' in cls else None
        elif any(t.endswith('.StaffItem') for t in chain):
            tag = None  # spell staves/instruments: their own tags decide (not ours to widen)
        elif atk >= 2.0 and int(dur) > 0:
            tag = 'c:melee_weapons'
        else:
            continue
        out[tag or 'skipped'].append(iid + ('' if tag else ' (' + cls + ')'))
    doc = {'_comment': 'made by tierify_extra.py --scan: weapons/tools no tag or AutoTag rule gives to Tierify; key = tag they go to',
           **{k: sorted(v) for k, v in sorted(out.items())}}
    json.dump(doc, open(ITEMS, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    print('scan:', {k: len(v) for k, v in out.items()}, '->', ITEMS)


def build():
    items = json.load(open(ITEMS, encoding='utf-8'))
    with zipfile.ZipFile(OUT, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('pack.mcmeta', json.dumps({'pack': {'pack_format': 15, 'description':
                   'Prominence: Tierify qualities for modded weapons/tools outside AutoTag classes (tierify_extra.py)'}}))
        for tag, ids in items.items():
            if ':' not in tag or tag.startswith('_'):
                continue
            ns, path = tag.split(':', 1)
            vals = [{'id': i, 'required': False} for i in ids]
            z.writestr('data/%s/tags/items/%s.json' % (ns, path), json.dumps({'replace': False, 'values': vals}, indent=1))
    print('built', OUT, {k: len(v) for k, v in items.items() if ':' in k})


if __name__ == '__main__':
    if '--scan' in sys.argv:
        scan_dump()
    build()
