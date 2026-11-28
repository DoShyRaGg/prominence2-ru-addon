# Patchouli books (use_resource_pack) -> ru_ru copies inside the resource pack.
# export: books.py export <out.json> ; build: books.py build <map.json> <out_dir>   (run from minecraft dir)
import zipfile, json, re, sys, os, glob
JARS = ['enchanted-fabric-1.20.1-3.1.14.jar', 'mythic-mounts-1.20.1-7.2.jar', 'adventurez-1.4.20.jar', 'better-end-4.0.11.jar']
KEYS = {'name', 'text', 'title', 'description', 'header', 'subtitle', 'landing_text', 'link_text'}
PAT = re.compile(r'^assets/([^/]+)/patchouli_books/([^/]+)/en_us/(.+\.json)$')

def files():
    for j in JARS:
        z = zipfile.ZipFile('mods/' + j)
        for n in z.namelist():
            m = PAT.match(n)
            if m:
                yield z, n, m

def walk(o, fn, k=None):
    if isinstance(o, dict):
        return {kk: walk(v, fn, kk) for kk, v in o.items()}
    if isinstance(o, list):
        return [walk(v, fn, k) for v in o]
    if isinstance(o, str) and k in KEYS and re.search('[A-Za-z]{2}', o) and ':' not in o.split(' ')[0][:-1]:
        return fn(o)
    return o

mode = sys.argv[1]
if mode == 'export':
    seen = {}
    for z, n, m in files():
        try:
            walk(json.loads(z.read(n).decode('utf-8-sig')), lambda s: seen.setdefault(s, s))
        except Exception as e:
            print('skip', n, e)
    json.dump({'books': seen}, open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False)
    print('strings', len(seen), 'chars', sum(map(len, seen)))
else:
    tr = json.load(open(sys.argv[2], encoding='utf-8'))
    out = sys.argv[3]
    cnt = 0
    for z, n, m in files():
        try:
            d = json.loads(z.read(n).decode('utf-8-sig'))
        except Exception:
            continue
        d = walk(d, lambda s: tr.get(s, s))
        p = os.path.join(out, 'assets', m.group(1), 'patchouli_books', m.group(2), 'ru_ru', m.group(3))
        os.makedirs(os.path.dirname(p), exist_ok=True)
        json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        cnt += 1
    print('book files', cnt)
