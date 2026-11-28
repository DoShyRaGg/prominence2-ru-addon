# deps.py: would removing the given jars leave any fabric "depends" unsatisfied? Walks jar-in-jar recursively.
import zipfile, json, glob, os, io, sys
M = os.path.join(os.environ.get('PROMINENCE_MC', '.'), 'mods')  # mods/ of the instance (PROMINENCE_MC = its minecraft folder)
REMOVE = sys.argv[1:]
BUILTIN = {'minecraft', 'java', 'fabricloader', 'fabric', 'mixinextras'}

def walk(data, owner, out):
    try: z = zipfile.ZipFile(io.BytesIO(data))
    except Exception: return
    try: m = json.loads(z.read('fabric.mod.json').decode('utf-8', 'ignore'), strict=False)
    except Exception: m = None
    if m:
        out.append((owner, m))
    for n in z.namelist():
        if n.startswith('META-INF/jars/') and n.endswith('.jar'):
            walk(z.read(n), owner, out)

def collect(skip):
    mods = []
    for j in glob.glob(M + '/*.jar'):
        b = os.path.basename(j)
        if any(b.startswith(r) for r in skip): continue
        walk(open(j, 'rb').read(), b, mods)
    prov = {}
    for owner, m in mods:
        for i in [m.get('id')] + list(m.get('provides') or []):
            prov.setdefault(i, set()).add((str(m.get('version')), owner))
    return mods, prov

_, before = collect([])
mods, after = collect(REMOVE)
lost = sorted(set(before) - set(after))
print('ids lost:', lost)
for i in sorted(before):
    if i in after and before[i] != after[i]:
        vb = sorted(v for v, _ in before[i]); va = sorted(v for v, _ in after[i])
        if vb[-1] != va[-1]: print('version drop', i, vb[-1], '->', va[-1])
bad = 0
for owner, m in mods:
    for d in (m.get('depends') or {}):
        if d not in after and d not in BUILTIN and not d.startswith('fabric-'):
            if d in lost: print('BROKEN', owner, m.get('id'), 'needs', d); bad += 1
print('broken deps:', bad)
