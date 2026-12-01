"""check_overrides.py: resourcepack/overrides.json and overrides_files/ against the committed Russian pack (CI, issue #9).

build.py applies the overrides last, so after a build every override is in pack/resourcepacks/Prominence_RU as is.
A full rebuild needs the working data and the mod jars of an instance; without them this checks what it can:
  - the file's shape: groups with a reason ("why"), "lang" ru_ru or en_us (en_us: prominence_quests only), no key twice;
  - every override value is the one in the committed pack (a hand edit of the pack without the override, or an override
    that was never built, fails here);
  - every file of overrides_files/ is in the pack byte for byte.
Stale overrides (the build already gives the same value) are reported by build.py itself.
"""
import json
import os
import sys

sys.stdout.reconfigure(encoding='utf-8')
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
RP = os.path.join(ROOT, 'resourcepack')
PACKS = [os.path.join(ROOT, 'pack', 'resourcepacks', p) for p in ('Prominence_RU', 'Prominence_RU_guides')]
errors = []
ov = json.load(open(os.path.join(RP, 'overrides.json'), encoding='utf-8'))
seen = set()
lang_cache = {}
n = 0
for i, g in enumerate(ov['groups']):
    lang = g.get('lang', 'ru_ru')
    if not isinstance(g.get('why'), str) or not g['why'].strip():
        errors.append(f'group {i}: no "why"')
    if lang not in ('ru_ru', 'en_us'):
        errors.append(f'group {i}: lang {lang!r}')
        continue
    for ns, d in g['set'].items():
        if lang == 'en_us' and ns != 'prominence_quests':
            errors.append(f'group {i}: en_us only for prominence_quests, not {ns}')
            continue
        p = os.path.join(PACKS[0], 'assets', ns, 'lang', lang + '.json')
        if p not in lang_cache:
            lang_cache[p] = json.load(open(p, encoding='utf-8')) if os.path.exists(p) else None
        pack = lang_cache[p]
        for k, v in d.items():
            n += 1
            if (lang, ns, k) in seen:
                errors.append(f'{lang} {ns} {k}: in two groups')
            seen.add((lang, ns, k))
            if not isinstance(v, str):
                errors.append(f'{lang} {ns} {k}: not a string')
            elif pack is None:
                errors.append(f'{lang} {ns} {k}: the pack has no {ns}/lang/{lang}.json')
            elif pack.get(k) != v:
                errors.append(f'{lang} {ns} {k}: the pack has {pack.get(k)!r}, overrides.json {v!r} '
                              '(rebuild with build.py --pack, or put the hand edit into overrides.json)')
files = 0
base = os.path.join(RP, 'overrides_files')
for r, _, fs in os.walk(base):
    for f in fs:
        files += 1
        rel = os.path.relpath(os.path.join(r, f), base)
        mine = open(os.path.join(r, f), 'rb').read()
        if not any(os.path.exists(os.path.join(p, rel)) and open(os.path.join(p, rel), 'rb').read() == mine for p in PACKS):
            errors.append(f'overrides_files/{rel}: not in the pack as is')
for e in errors[:50]:
    print('::error::' + e if os.environ.get('GITHUB_ACTIONS') else 'ERROR ' + e)
print(f'overrides: {len(ov["groups"])} groups, {n} values, {files} files, {len(errors)} errors')
sys.exit(1 if errors else 0)
