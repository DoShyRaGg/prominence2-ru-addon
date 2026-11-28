# export: chunks.py export <src.json> <prefix> [maxchars]   -> <prefix>_NN.txt  ("N|text", newlines as \n)
# import: chunks.py import <src.json> <prefix> <out cl_*.json>  reads <prefix>_NN.ru.txt
import json, sys, os, glob, re
S = os.path.dirname(os.path.abspath(__file__))
mode, src, prefix = sys.argv[1:4]
d = json.load(open(src, encoding='utf-8'))
vals = list(dict.fromkeys(v for v in (d.values() if not isinstance(next(iter(d.values())), dict) else [x for dd in d.values() for x in dd.values()]) if re.search('[A-Za-z]', v)))
if mode == 'export':
    mx = int(sys.argv[4]) if len(sys.argv) > 4 else 10000
    n, cur, size = 0, [], 0
    def flush():
        global n, cur, size
        open(f'{prefix}_{n:02d}.txt', 'w', encoding='utf-8').write('\n'.join(cur) + '\n'); n += 1; cur, size = [], 0
    for i, v in enumerate(vals):
        line = f'{i}|' + v.replace('\n', '\\n')
        if cur and size + len(line) > mx: flush()
        cur.append(line); size += len(line)
    if cur: flush()
    print('strings', len(vals), 'chunks', n)
else:
    out = {}
    for f in sorted(glob.glob(prefix + '_*.ru.txt')):
        for line in open(f, encoding='utf-8'):
            m = re.match(r'(\d+)\|(.*)$', line.rstrip('\n'))
            if m and m.group(2).strip():
                out[vals[int(m.group(1))]] = m.group(2).replace('\\n', '\n')
    json.dump(out, open(sys.argv[4], 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print('imported', len(out), 'of', len(vals))
