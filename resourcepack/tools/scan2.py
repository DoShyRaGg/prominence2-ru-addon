# Adds enabled-resourcepack en_us overrides and vanilla ru_ru exclusion to scan.json -> todo.json
import json, zipfile, re, sys, os
S = os.path.dirname(os.path.abspath(__file__))
mc = sys.argv[1]
d = json.load(open(S + '/scan.json', encoding='utf-8'))
en, ru = d['en'], d['ru']
van = json.load(open(os.path.join(os.environ.get('PRISM_ASSETS', '../../../assets'), 'objects', '9d', '9d91452322bb46c366215d6ac17c0ca1a06a168b'), encoding='utf-8'))  # vanilla ru_ru from the launcher's assets (PRISM_ASSETS)
ru.setdefault('minecraft', {}).update(van)

opts = open(mc + '/config/yosbr/options.txt', encoding='utf-8').read()
packs = json.loads(re.search(r'^resourcePacks:(.*)$', opts, re.M).group(1))
for p in packs:
    if not p.startswith('file/') or p == 'file/Prominence_RU.zip':
        continue
    f = mc + '/resourcepacks/' + p[5:]
    if not f.endswith('.zip') or not os.path.exists(f):
        continue
    z = zipfile.ZipFile(f)
    for n in z.namelist():
        m = re.match(r'assets/([^/]+)/lang/en_us\.json$', n, re.I)
        if m:
            try:
                j = json.loads(z.read(n).decode('utf-8-sig'))
            except Exception:
                continue
            add = {k: v for k, v in j.items() if isinstance(v, str)}
            en.setdefault(m.group(1), {}).update(add)
            print('override', p, m.group(1), len(add))

missing = {}
tot = chars = 0
for ns, dd in en.items():
    r = ru.get(ns, {})
    # a "translation" that is just the English text copied over counts as missing
    mk = {k: v for k, v in dd.items() if v.strip() and re.search('[A-Za-z]', v)
          and (k not in r or (r[k] == v and re.search('[A-Za-z]{3}', v) and not re.search('[А-Яа-яЁё]', r[k])))}
    if mk:
        missing[ns] = mk
        tot += len(mk)
        chars += sum(map(len, mk.values()))
print('ns', len(missing), 'keys', tot, 'chars', chars)
json.dump(missing, open(S + '/todo.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
