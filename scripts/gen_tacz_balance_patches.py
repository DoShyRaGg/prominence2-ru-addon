"""gen_tacz_balance_patches.py: Prominence_tacz_balance (made by datapacks/tools/tacz_balance.py) split into (a) our own recipes (ship as files) and (b) changes to other packs' gun smith
recipes, expressed as numbers only: per material (matched by its item/tag) the new count, materials we add, materials we
drop, the result count. Report whether every override fits; with --write, write pack/prominence-addon/tacz_balance.json
and the slim datapack."""
import glob, io, json, os, re, sys, zipfile
sys.stdout.reconfigure(encoding='utf-8')
# env: PROMINENCE_MC = minecraft/ of the instance (TaCZ and Elite X jars); GUNPACKS = folder with the ORIGINAL gun pack
# zips as players get them (CurseForge); FULL_BALANCE = the full datapack written by datapacks/tools/tacz_balance.py
MC = os.environ['PROMINENCE_MC'].rstrip('/') + '/'
H = os.path.dirname(os.path.abspath(__file__))
PACK = os.path.join(H, '..', 'pack')
SLIM = os.path.join(PACK, 'config', 'paxi', 'datapacks', 'Prominence_tacz_balance.zip')
if os.path.abspath(os.environ['FULL_BALANCE']) == os.path.abspath(SLIM):
    raise SystemExit('FULL_BALANCE must not be the pack file this script writes')
ours = zipfile.ZipFile(os.environ['FULL_BALANCE'])


def strip(t):
    out, i, s = [], 0, False
    while i < len(t):
        c = t[i]
        if s:
            out.append(c)
            if c == '\\':
                out.append(t[i + 1]); i += 1
            elif c == '"':
                s = False
        elif c == '"':
            s = True; out.append(c)
        elif t.startswith('//', i):
            while i < len(t) and t[i] != '\n':
                i += 1
            continue
        else:
            out.append(c)
        i += 1
    return ''.join(out)


def load(b):
    return json.loads(strip(b.decode('utf-8-sig')), strict=False)


# sources the player has: TaCZ jar default pack, Elite X jar pack, gun pack zips (CurseForge originals where we have them)
SOURCES = []
tz = zipfile.ZipFile(glob.glob(MC + 'mods/tacz-refabricated-*.jar')[0])
SOURCES.append(('jar', 'tacz', 'assets/tacz/custom/tacz_default_gun/', tz))
ex = zipfile.ZipFile(glob.glob(MC + 'mods/Elite X*.jar')[0])
SOURCES.append(('jar', 'elitex', 'assets/elitex/custom/elitex_quality_guns/', ex))
for f in sorted(glob.glob(os.path.join(os.environ['GUNPACKS'], '*.zip'))):
    SOURCES.append(('gunpack', os.path.basename(f), '', zipfile.ZipFile(f)))


def find(path):
    for kind, label, pre, z in SOURCES:
        if pre + path in z.NameToInfo:
            return kind, label, pre, z
    return None


def key(m):
    return json.dumps(m.get('item'), sort_keys=True)


own, patches, problems = [], [], []
stubs = {}
for n in sorted(ours.namelist()):
    if n.endswith('/') or n == 'pack.mcmeta':
        continue
    src = find(n)
    mine = load(ours.read(n))
    if src is None:
        own.append(n); continue
    orig = load(src[3].read(src[2] + n))
    if mine.get('fabric:load_conditions'):
        # a recipe we switch off (loot-only gun): a stub with the never-true condition is enough, nothing of theirs
        stubs[n] = {'type': mine.get('type'), 'fabric:load_conditions': mine['fabric:load_conditions']}
        own.append(n); continue
    if mine.get('type') != 'tacz:gun_smith_table_crafting' or orig.get('type') != 'tacz:gun_smith_table_crafting':
        if mine.get('type') == 'create:compacting' or n == 'data/zeta/recipes/terminal.json':  # terminal: our recipe (desh plates)
            own.append(n)  # our generated Create recipe that replaces theirs under the same id: no content of theirs
        else:
            problems.append((n, 'type', orig.get('type'), mine.get('type')))
        continue
    om = {key(m): m for m in orig.get('materials', [])}
    mm = {key(m): m for m in mine.get('materials', [])}
    op = {'path': n, 'source': src[1]}
    counts = {k: mm[k].get('count', 1) for k in mm if k in om and mm[k].get('count', 1) != om[k].get('count', 1)}
    if counts:
        op['counts'] = [[json.loads(k), v] for k, v in counts.items()]
    add = [m for k, m in mm.items() if k not in om]
    if add:
        op['add'] = add
    drop = [json.loads(k) for k in om if k not in mm]
    if drop:
        op['drop'] = drop
    # anything else must be unchanged
    o2 = {k: v for k, v in orig.items() if k not in ('materials',)}
    m2 = {k: v for k, v in mine.items() if k not in ('materials',)}
    if o2.get('result', {}).get('count') != m2.get('result', {}).get('count'):
        op['result_count'] = m2.get('result', {}).get('count')
        o2.get('result', {}).pop('count', None); m2.get('result', {}).pop('count', None)
    if o2 != m2:
        problems.append((n, 'other fields differ', [k for k in set(o2) | set(m2) if o2.get(k) != m2.get(k)]))
    for k in mm:
        if k in om and {a: b for a, b in mm[k].items() if a != 'count'} != {a: b for a, b in om[k].items() if a != 'count'}:
            problems.append((n, 'material fields beyond count differ', k))
    patches.append(op)
print('own recipes (files):', len(own), '(of them off-switch stubs:', len(stubs), ')', '| number patches:', len(patches), '| problems:', len(problems))
for p in problems[:8]:
    print('  ', p)
import collections
print('patch sources:', dict(collections.Counter(p['source'] for p in patches)))
if '--write' in sys.argv and not problems:
    json.dump({'version': 1, '_comment': 'Prominence TaCZ recipe balance: numbers only. The core reads each recipe from the player\'s own '
               'TaCZ / Elite X jar or gun pack zip, sets these counts, adds/drops the listed materials and writes '
               'config/paxi/datapacks/Prominence_tacz_balance_local.zip.',
               'sources': {'tacz': {'modid': 'tacz', 'prefix': 'assets/tacz/custom/tacz_default_gun/'},
                           'elitex': {'modid': 'elitex', 'prefix': 'assets/elitex/custom/elitex_quality_guns/'}},
               'recipes': patches}, open(os.path.join(PACK, 'prominence-addon', 'tacz_balance.json'), 'w', encoding='utf-8', newline='\n'),
              ensure_ascii=False, indent=0)
    with zipfile.ZipFile(os.path.join(PACK, 'config', 'paxi', 'datapacks', 'Prominence_tacz_balance.zip'), 'w', zipfile.ZIP_DEFLATED) as zw:
        for n in ['pack.mcmeta'] + own:
            info = zipfile.ZipInfo(n, date_time=(1980, 1, 1, 0, 0, 0)); info.compress_type = zipfile.ZIP_DEFLATED
            zw.writestr(info, json.dumps(stubs[n], indent=1).encode() if n in stubs else ours.read(n))
    print('written: tacz_balance.json + slim Prominence_tacz_balance.zip with', len(own), 'own recipes')
