# glossary.py <guide> : item/block names (en_us -> ru_ru from mod jar or Prominence_RU.zip) that occur in the guide units
import sys, json, zipfile, re, os
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
g = sys.argv[1]
jars = {'things': [('things-0.3.3+1.20.jar', 'things')], 'extendedae': [('ExtendedAE-1.20-1.0.2-fabric.jar', 'extendedae'), ('appliedenergistics2-fabric-15.4.12.jar', 'ae2')],
        'ae2': [('appliedenergistics2-fabric-15.4.12.jar', 'ae2')]}[g]
pack = zipfile.ZipFile(os.path.join(HERE, '..', 'resourcepacks', 'Prominence_RU.zip'))
U = json.load(open(os.path.join(HERE, 'guides_units.json'), encoding='utf-8'))[g]
text = '\n'.join(u['en'] for u in U).lower()
pairs = {}
for j, ns in jars:
    z = zipfile.ZipFile(os.path.join(HERE, '..', 'mods', j)); nl = set(z.namelist())
    def ld(n):
        if n not in nl: return {}
        t = z.read(n).decode('utf-8-sig')
        try: return json.loads(t)
        except ValueError: return {a: json.loads('"%s"' % b) for a, b in re.findall(r'"((?:[^"\\]|\\.)*)"\s*:\s*"((?:[^"\\]|\\.)*)"', t)}
    en, ru = ld('assets/%s/lang/en_us.json' % ns), ld('assets/%s/lang/ru_ru.json' % ns)
    pn = 'assets/%s/lang/ru_ru.json' % ns
    pr = json.loads(pack.read(pn)) if pn in pack.namelist() else {}
    for k, v in en.items():
        if not k.startswith(('item.', 'block.', 'entity.', 'effect.', 'enchantment.', 'gui.ae2.', 'key.')) or len(v) < 4 or len(v) > 40: continue
        r = pr.get(k) or ru.get(k)
        if r and v.lower() in text and v != r: pairs.setdefault(v, r)
for v, r in sorted(pairs.items(), key=lambda x: -len(x[0])): print('%s = %s' % (v, r))
print(len(pairs), 'pairs')
