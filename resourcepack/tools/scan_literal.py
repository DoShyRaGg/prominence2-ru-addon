# Find literal (non-translatable) player-facing text in configs, datapacks and mod jars.
# usage: scan_literal.py <minecraft_dir>   -> prints a per-source summary
import json, re, os, sys, zipfile, io, glob, collections
mc = sys.argv[1]
KEYS = {'title', 'description', 'extra_description', 'name', 'lore', 'tooltip', 'text', 'subtitle'}
found = collections.defaultdict(list)

def walk(o, src, k=None):
    if isinstance(o, dict):
        for kk, v in o.items():
            walk(v, src, kk)
    elif isinstance(o, list):
        for v in o:
            walk(v, src, k)
    elif isinstance(o, str) and k in KEYS and re.search('[A-Za-z]{3}', o) and ' ' in o.strip():
        found[src].append(o)

def load(b):
    t = b.decode('utf-8-sig', 'replace')
    t = re.sub(r'^\s*//.*$', '', t, flags=re.M)
    try:
        return json.loads(t)
    except Exception:
        return None

def walk_zip(z, name, depth=0):
    for n in z.namelist():
        if n.endswith('.jar') and depth < 2:
            try:
                walk_zip(zipfile.ZipFile(io.BytesIO(z.read(n))), name + '!' + n, depth + 1)
            except Exception:
                pass
        elif n.startswith('data/') and n.endswith('.json') and '/lang/' not in n and '/recipes/' not in n and '/loot_tables/' not in n and '/tags/' not in n and '/advancements/' not in n:
            d = load(z.read(n))
            if d is not None:
                walk(d, name + ':' + n.split('/')[1] + '/' + n.split('/')[2])

for f in glob.glob(mc + '/config/**/*.json*', recursive=True):
    d = load(open(f, 'rb').read())
    if d is not None:
        walk(d, os.path.relpath(f, mc).replace('\\', '/').rsplit('/', 1)[0])
for f in glob.glob(mc + '/datapacks/*.zip') + glob.glob(mc + '/mods/*.jar'):
    try:
        walk_zip(zipfile.ZipFile(f), os.path.basename(f))
    except Exception:
        pass
rows = sorted(((len(v), k) for k, v in found.items()), reverse=True)
for n, k in rows[:40]:
    print(n, k, '|', found[k][0][:70])
json.dump(found, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'literal.json'), 'w', encoding='utf-8'), ensure_ascii=False)
