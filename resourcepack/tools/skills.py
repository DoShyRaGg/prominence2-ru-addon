# Pufferfish Skills configs hold literal text. export: dump unique strings; apply: replace them using a translation map.
# usage: skills.py export <out.json> | skills.py apply <map.json>   (run from the minecraft dir; originals backed up once)
import json, glob, sys, os, shutil, re
KEYS = ('title', 'description', 'extra_description')
FILES = glob.glob('config/puffish_skills/**/*.json', recursive=True)
BACKUP = 'config/puffish_skills_backup_original'

def walk(o, fn, k=None):
    if isinstance(o, dict):
        return {kk: walk(v, fn, kk) for kk, v in o.items()}
    if isinstance(o, list):
        return [walk(v, fn, k) for v in o]
    if isinstance(o, str) and k in KEYS and re.search('[A-Za-z]', o):
        return fn(o)
    return o

mode, path = sys.argv[1], sys.argv[2]
if mode == 'export':
    seen = {}
    for f in FILES:
        walk(json.load(open(f, encoding='utf-8')), lambda s: seen.setdefault(s, s))
    json.dump({'skills': seen}, open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('strings', len(seen))
else:
    tr = json.load(open(path, encoding='utf-8'))
    if not os.path.exists(BACKUP):
        shutil.copytree('config/puffish_skills', BACKUP)
    n = 0
    for f in FILES:
        src = os.path.join(BACKUP, os.path.relpath(f, 'config/puffish_skills'))
        d = json.load(open(src, encoding='utf-8'))
        out = walk(d, lambda s: tr.get(s, s))
        json.dump(out, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
        n += 1
    print('files written', n)
