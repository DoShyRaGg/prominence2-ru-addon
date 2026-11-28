import re, json, sys, os
for f in sys.argv[1:]:
    if not os.path.exists(f):
        continue
    t = open(f, encoding='utf-8', newline='').read()
    m = re.search(r'^resourcePacks:(.*?)(\r?)$', t, re.M)
    packs = json.loads(m.group(1))
    if 'file/Prominence_RU.zip' not in packs:
        packs.append('file/Prominence_RU.zip')
    t = t[:m.start()] + 'resourcePacks:' + json.dumps(packs, ensure_ascii=False, separators=(',', ':')) + m.group(2) + t[m.end():]
    t = re.sub(r'^lang:.*?(\r?)$', r'lang:ru_ru\1', t, flags=re.M)
    open(f, 'w', encoding='utf-8', newline='').write(t)
    print('updated', f)
