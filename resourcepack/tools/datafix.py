# Literal text in mod data files (book.json, NPC dialogue, miniboss names) -> Russian override datapack for Paxi.
# usage (from minecraft dir): datafix.py export <out.json> | datafix.py build <map.json> <out_datapack.zip>
import zipfile, io, json, re, sys
SOURCES = [  # (jar, inner jar or None, path regex)
    ('mods/enchanted-fabric-1.20.1-3.1.14.jar', None, r'data/enchanted/patchouli_books/[^/]+/book\.json$'),
    ('mods/mythic-mounts-1.20.1-7.2.jar', None, r'data/[^/]+/patchouli_books/[^/]+/book\.json$'),
    ('mods/adventurez-1.4.20.jar', None, r'data/[^/]+/patchouli_books/[^/]+/book\.json$'),
    ('mods/zenith_renewed-2.0.2.jar', None, r'data/zenith/minibosses/.+\.json$'),
    ('mods/Prominent-GLOBAL-MC1.20.1-4.1.5.jar', 'META-INF/jars/prominentbase-4.1.5.jar', r'data/prominent/prominent/dialogue/.+\.json$'),
]
KEYS = {'name', 'landing_text', 'subtitle', 'text', 'label'}

def files():
    for jar, inner, pat in SOURCES:
        z = zipfile.ZipFile(jar)
        if inner:
            z = zipfile.ZipFile(io.BytesIO(z.read(inner)))
        for n in z.namelist():
            if re.match(pat, n):
                yield n, json.loads(z.read(n).decode('utf-8-sig'))

def walk(o, fn, k=None):
    if isinstance(o, dict):
        return {kk: walk(v, fn, kk) for kk, v in o.items()}
    if isinstance(o, list):
        return [walk(v, fn, k) for v in o]
    if isinstance(o, str) and k in KEYS and re.search('[A-Za-z]{2}', o) and not re.fullmatch(r'[a-z0-9_.:]+', o):
        return fn(o)
    return o

if sys.argv[1] == 'export':
    seen = {}
    for n, d in files():
        walk(d, lambda s: seen.setdefault(s, s))
    json.dump({'d': seen}, open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('strings', len(seen))
else:
    tr = json.load(open(sys.argv[2], encoding='utf-8'))
    with zipfile.ZipFile(sys.argv[3], 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('pack.mcmeta', json.dumps({'pack': {'pack_format': 15, 'description': 'Prominence II — русские данные модов'}}, ensure_ascii=False))
        for n, d in files():
            z.writestr(n, json.dumps(walk(d, lambda s: tr.get(s, s)), ensure_ascii=False, indent=1))
    print('written', sys.argv[3])
