# worldnames.py <out.json>: biome and dimension ids with no Russian name (biome.<ns>.<id>, travelerstitles.<ns>.<id>),
# with the English name if any mod or pack has one. Run from minecraft/.
import zipfile, glob, json, re, os, sys

biomes, dims = set(), set()
ru, en = {}, {}


def lang(z, n, d):
    try:
        d.update(json.loads(z.read(n).decode('utf-8-sig', 'replace'), strict=False))
    except Exception:
        pass


def walk(z, data_only=False):
    for n in z.namelist():
        m = re.match(r'data/([^/]+)/(worldgen/biome|dimension)/([^.]+)\.json$', n)
        if m:
            (biomes if m.group(2) == 'worldgen/biome' else dims).add(m.group(1) + ':' + m.group(3))
        elif not data_only and re.match(r'assets/[^/]+/lang/ru_ru\.json$', n):
            lang(z, n, ru)
        elif not data_only and re.match(r'assets/[^/]+/lang/en_us\.json$', n):
            lang(z, n, en)


for j in glob.glob('mods/*.jar'):
    try:
        walk(zipfile.ZipFile(j))
    except Exception:
        pass
for p in glob.glob('config/paxi/datapacks/*.zip') + glob.glob('saves/*/datapacks/*.zip'):
    try:
        walk(zipfile.ZipFile(p), data_only=True)
    except Exception:
        pass
for p in glob.glob('resourcepacks/*.zip'):
    try:
        walk(zipfile.ZipFile(p))
    except Exception:
        pass

out = {}
for b in sorted(biomes):
    ns, p = b.split(':')
    k = 'biome.%s.%s' % (ns, p.replace('/', '.'))
    if k not in ru:
        out[k] = en.get(k) or p.split('/')[-1].replace('_', ' ').title()
for d in sorted(dims):
    ns, p = d.split(':')
    k = 'travelerstitles.%s.%s' % (ns, p.replace('/', '.'))
    if k not in ru:
        out[k] = en.get(k) or p.split('/')[-1].replace('_', ' ').title()
json.dump(out, open(sys.argv[1], 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print('biomes', len(biomes), 'dims', len(dims), 'missing ru', len(out))
