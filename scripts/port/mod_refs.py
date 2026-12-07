"""mod_refs.py: a mod replaced or reworked in a new base (e.g. a fork) against everything of the addon that names it.

  python scripts/port/mod_refs.py OLD.jar NEW.jar [--out report.json]

Compares the two jars (fabric id, namespaces, en_us keys, data files, entity/item ids seen in lang keys and data paths)
and then searches the repository for the old namespaces: our Russian pack, data_i18n targets, patches, loot targets,
quest chapters, skill trees, scripts. Every reference whose key / file / id the new jar no longer has is listed as
"unmatched"; the rest as "matched". Read only."""
import argparse, io, json, os, re, sys, zipfile

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')


def jar(p):
    z = zipfile.ZipFile(p)
    fm = {}
    try:
        fm = json.loads(z.read('fabric.mod.json').decode('utf-8-sig'), strict=False)
    except Exception:
        pass
    names = [n for n in z.namelist() if not n.endswith('/')]
    ns = sorted({n.split('/')[1] for n in names if n.startswith(('assets/', 'data/')) and n.count('/') > 1})
    lang = {}
    for n in names:
        m = re.match(r'assets/([^/]+)/lang/en_us\.json$', n)
        if m:
            lang.update({(m.group(1), k): v for k, v in json.loads(z.read(n).decode('utf-8-sig'), strict=False).items()})
    data = {n for n in names if n.startswith('data/')}
    ids = set()
    for (n_, k) in lang:
        m = re.match(r'(?:entity|item|block)\.([a-z0-9_\-]+)\.([a-z0-9_/]+)$', k)
        if m:
            ids.add(m.group(1) + ':' + m.group(2))
    return dict(id=fm.get('id'), version=fm.get('version'), ns=ns, lang=lang, data=data, ids=ids)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('old')
    ap.add_argument('new')
    ap.add_argument('--out')
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding='utf-8')
    o, n = jar(a.old), jar(a.new)
    rep = {'old': {k: o[k] for k in ('id', 'version', 'ns')}, 'new': {k: n[k] for k in ('id', 'version', 'ns')},
           'lang': {'kept': len(set(o['lang']) & set(n['lang'])), 'removed': sorted('%s:%s' % k for k in set(o['lang']) - set(n['lang'])),
                    'added': sorted('%s:%s' % k for k in set(n['lang']) - set(o['lang'])),
                    'changed': sorted('%s:%s' % k for k in set(o['lang']) & set(n['lang']) if o['lang'][k] != n['lang'][k])},
           'data': {'kept': len(o['data'] & n['data']), 'removed': sorted(o['data'] - n['data']), 'added': sorted(n['data'] - o['data'])},
           'ids': {'removed': sorted(o['ids'] - n['ids']), 'added': sorted(n['ids'] - o['ids']), 'kept': sorted(o['ids'] & n['ids'])}}
    newkeys = {k for (_, k) in n['lang']}
    refs = []
    pat = re.compile('|'.join(re.escape(s) for s in o['ns'] + ([o['id']] if o['id'] else [])))
    for base, _, files in os.walk(ROOT):
        if any(x in base for x in ('.git', '.work', 'build', '__pycache__')):
            continue
        for f in files:
            p = os.path.join(base, f)
            rel = os.path.relpath(p, ROOT).replace('\\', '/')
            if os.path.getsize(p) > 30_000_000:
                continue
            if rel.endswith('.zip'):
                try:
                    zz = zipfile.ZipFile(p)
                    hits = [x for x in zz.namelist() if pat.search(x)]
                    if hits:
                        refs.append({'file': rel, 'kind': 'zip entries', 'items': hits[:20]})
                except Exception:
                    pass
                continue
            try:
                t = open(p, encoding='utf-8').read()
            except Exception:
                continue
            m = re.search(r'assets/([^/]+)/lang/ru_ru\.json$', rel)
            if m and m.group(1) in o['ns']:
                d = json.loads(t)
                gone = sorted(k for k in d if k not in newkeys)
                refs.append({'file': rel, 'kind': 'translation', 'keys': len(d), 'unmatched': gone})
                continue
            if not pat.search(t):
                continue
            ids_here = set(re.findall(r'(%s):([a-z0-9_/.\-]+)' % '|'.join(map(re.escape, o['ns'])), t))
            paths_here = set(re.findall(r'data/(?:%s)/[A-Za-z0-9_/.\-]+' % '|'.join(map(re.escape, o['ns'])), t))
            un = sorted({'%s:%s' % x for x in ids_here if '%s:%s' % x not in n['ids'] and not any(
                d.startswith('data/%s/' % x[0]) and x[1] in d for d in n['data'])} | {p_ for p_ in paths_here if p_ not in n['data']})
            refs.append({'file': rel, 'kind': 'mentions', 'ids': sorted('%s:%s' % x for x in ids_here)[:30],
                         'paths': sorted(paths_here)[:30], 'unmatched': un[:40]})
    rep['refs'] = refs
    if a.out:
        json.dump(rep, open(a.out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('old %(id)s %(version)s ns %(ns)s' % rep['old'])
    print('new %(id)s %(version)s ns %(ns)s' % rep['new'])
    print('lang: kept %d, removed %d, added %d, changed %d' % (rep['lang']['kept'], len(rep['lang']['removed']), len(rep['lang']['added']), len(rep['lang']['changed'])))
    print('data files: kept %d, removed %d, added %d' % (rep['data']['kept'], len(rep['data']['removed']), len(rep['data']['added'])))
    print('ids (from lang keys): kept %s\n  removed %s\n  added %s' % (rep['ids']['kept'], rep['ids']['removed'], rep['ids']['added']))
    for r in refs:
        if r['kind'] == 'translation':
            print('REF %s: %d keys, %d not in the new jar %s' % (r['file'], r['keys'], len(r['unmatched']), r['unmatched'][:12]))
        elif r['kind'] == 'zip entries':
            print('REF %s: zip entries %s' % (r['file'], r['items'][:5]))
        else:
            print('REF %s: ids %s paths %s UNMATCHED %s' % (r['file'], r['ids'][:6], r['paths'][:4], r['unmatched'][:10]))


if __name__ == '__main__':
    main()
