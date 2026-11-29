"""count_mods.py: the numbers in README "What the addon does".

  python resourcepack/tools/count_mods.py <minecraft folder of an instance with the pack and the addon>

A mod = a jar in mods/ with an assets/<ns>/lang/en_us.json (a namespace is counted once, for the first jar that has it).
Its state before the addon = its own ru_ru.json; after = own + the addon's pack/resourcepacks/Prominence_RU.
  no own Russian -> "translated from scratch"; own Russian missing some keys -> "missing strings added";
  own Russian for every English key -> "kept".
"""
import json, os, re, sys, zipfile

sys.stdout.reconfigure(encoding='utf-8')
MODS = os.path.join(sys.argv[1], 'mods')
RU = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'pack', 'resourcepacks', 'Prominence_RU', 'assets')
LANG = re.compile(r'^assets/([^/]+)/lang/(en_us|ru_ru)\.json$', re.I)


def jl(b):
    try:
        d = json.loads(b.decode('utf-8-sig'), strict=False)
        return {k: v for k, v in d.items() if isinstance(v, str)} if isinstance(d, dict) else {}
    except Exception:
        return {}


ours = {}
for ns in os.listdir(RU):
    p = os.path.join(RU, ns, 'lang', 'ru_ru.json')
    if os.path.exists(p):
        ours[ns] = jl(open(p, 'rb').read())
cats, total, shown, seen = {}, 0, 0, set()
for f in sorted(os.listdir(MODS)):
    if not f.endswith('.jar'):
        continue
    try:
        z = zipfile.ZipFile(os.path.join(MODS, f))
    except zipfile.BadZipFile:
        continue
    lang = {}
    for n in z.namelist():
        m = LANG.match(n)
        if m:
            lang.setdefault(m.group(1), {}).setdefault(m.group(2).lower(), {}).update(jl(z.read(n)))
    lang = {ns: d for ns, d in lang.items() if d.get('en_us') and ns not in seen}
    if not lang:
        continue
    seen |= set(lang)
    en = sum(len(d['en_us']) for d in lang.values())
    own = sum(len(set(d.get('ru_ru', {})) & set(d['en_us'])) for d in lang.values())
    added = sum(len(set(d['en_us']) & set(ours.get(ns, {})) - set(d.get('ru_ru', {}))) for ns, d in lang.items())
    total += en
    shown += sum(len(set(d['en_us']) & (set(d.get('ru_ru', {})) | set(ours.get(ns, {})))) for ns, d in lang.items())
    cat = ('translated from scratch' if added else 'no Russian, untouched') if own == 0 else \
        'kept' if own >= en else ('missing strings added' if added else 'Russian with gaps, untouched')
    cats.setdefault(cat, []).append(f)
print(f'{sum(len(v) for v in cats.values())} mods with text:', {k: len(v) for k, v in cats.items()})
print(f'strings {total:,}, in Russian after the addon {shown:,} ({100 * shown / total:.1f}%)')
for k in ('no Russian, untouched', 'Russian with gaps, untouched'):
    if cats.get(k):
        print(k + ':', cats[k])
