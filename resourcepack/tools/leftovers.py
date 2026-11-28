# leftovers.py [out.json]: strings the pack still leaves in English, grouped by namespace (same lookup as build.py).
import json, glob, os, re, sys, collections
S = os.path.dirname(os.path.abspath(__file__))
PH = re.compile(r'%(?:\d+\$)?[-#+0,(]*\d*(?:\.\d+)?[sdfxXcbeEgGoh%]|\{\d*\}')
mt = json.load(open(S + '/mt_cache.json', encoding='utf-8'))
cl = {}
for f in sorted(glob.glob(S + '/cl_*.json')):
    cl.update(json.load(open(f, encoding='utf-8')))
todo = json.load(open(S + '/todo.json', encoding='utf-8'))
left = collections.defaultdict(dict)
for ns, d in todo.items():
    for k, v in d.items():
        ok = any(t.get(v) and sorted(PH.findall(t[v])) == sorted(PH.findall(v)) for t in (cl, mt))
        if not ok and re.search('[A-Za-z]{2}', v):
            left[ns][k] = v
for ns, d in sorted(left.items(), key=lambda x: -len(x[1])):
    print(len(d), ns)
if len(sys.argv) > 1:
    json.dump(left, open(sys.argv[1], 'w', encoding='utf8'), ensure_ascii=False, indent=1)
