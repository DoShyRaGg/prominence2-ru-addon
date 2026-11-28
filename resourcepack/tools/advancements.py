# Advancements with literal title/description text -> override datapack using translate keys.
# usage (from minecraft dir): advancements.py <out_datapack.zip> <out_adv_en.json>
import zipfile, io, json, re, os, sys, glob, hashlib
out_zip, out_en = sys.argv[1], sys.argv[2]
OWN = os.path.basename(out_zip)
eff = {}  # data path -> (source, raw json text); later sources override earlier ones

def walk(z, src, depth=0):
    for n in z.namelist():
        if n.endswith('.jar') and depth < 2:
            try:
                walk(zipfile.ZipFile(io.BytesIO(z.read(n))), src + '!' + n, depth + 1)
            except Exception:
                pass
        elif re.match(r'^data/[^/]+/advancements/.+\.json$', n):
            eff[n] = (src, z.read(n).decode('utf-8-sig', 'ignore'))

for f in sorted(glob.glob('mods/*.jar')):
    try:
        walk(zipfile.ZipFile(f), os.path.basename(f))
    except Exception:
        pass
order = json.load(open('config/paxi/datapack_load_order.json', encoding='utf-8')).get('loadOrder', []) \
    if os.path.exists('config/paxi/datapack_load_order.json') else []
packs = sorted(p for p in os.listdir('config/paxi/datapacks') if p != OWN and p not in order) + [p for p in order if p != OWN]
for p in packs:
    full = os.path.join('config/paxi/datapacks', p)
    if p.endswith('.zip') and os.path.exists(full):
        walk(zipfile.ZipFile(full), p)

en = {}
def keyed(s):
    k = 'prominence.adv.' + hashlib.md5(s.encode('utf-8')).hexdigest()[:12]
    en[k] = s
    return {'translate': k, 'fallback': s}

def fix(comp):
    """Return a translatable replacement for a literal text component, or None."""
    if isinstance(comp, str) and re.search('[A-Za-z]{2}', comp):
        return keyed(comp)
    if isinstance(comp, dict) and 'text' in comp and 'translate' not in comp and 'extra' not in comp \
            and isinstance(comp['text'], str) and re.search('[A-Za-z]{2}', comp['text']):
        new = {k: v for k, v in comp.items() if k != 'text'}
        new.update(keyed(comp['text']))
        return new
    return None

written = 0
with zipfile.ZipFile(out_zip, 'w', zipfile.ZIP_DEFLATED) as z:
    z.writestr('pack.mcmeta', json.dumps({'pack': {'pack_format': 15, 'description': 'Prominence II — русские достижения'}}, ensure_ascii=False))
    for path, (src, raw) in sorted(eff.items()):
        try:
            d = json.loads(raw)
        except Exception:
            continue
        disp = d.get('display') if isinstance(d, dict) else None
        if not isinstance(disp, dict):
            continue
        changed = False
        for field in ('title', 'description'):
            r = fix(disp.get(field))
            if r is not None:
                disp[field] = r
                changed = True
        if changed:
            z.writestr(path, json.dumps(d, ensure_ascii=False, indent=1))
            written += 1
json.dump(en, open(out_en, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('advancements overridden', written, 'strings', len(en))
