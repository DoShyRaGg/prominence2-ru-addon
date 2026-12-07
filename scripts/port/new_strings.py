"""new_strings.py: lang strings that jars of a new base add or change, which neither our Russian pack nor the mod's own
ru_ru.json translates (step 4 of docs/PORTING.md). Read only.

  python scripts/port/new_strings.py OLD_MODS_DIR NEW_MODS_DIR --ru pack/resourcepacks/Prominence_RU [--out report.json]
         [--skip <modid,...>]   (mods the addon removes anyway, e.g. the remove-list)

Jars are paired by fabric.mod.json id (nested jars included); only jars whose bytes differ are compared."""
import argparse, collections, hashlib, io, json, os, sys, zipfile


def walk(z, acc, ru, ids):
    try:
        ids.append(json.loads(z.read('fabric.mod.json').decode('utf-8-sig'), strict=False).get('id'))
    except Exception:
        pass
    for n in z.namelist():
        p = n.split('/')
        if len(p) == 4 and p[0] == 'assets' and p[2] == 'lang' and p[3] in ('en_us.json', 'ru_ru.json'):
            try:
                d = json.loads(z.read(n).decode('utf-8-sig'), strict=False)
            except Exception:
                continue
            (acc if p[3] == 'en_us.json' else ru).setdefault(p[1], {}).update({k: v for k, v in d.items() if isinstance(v, str)})
        elif n.startswith('META-INF/jars/') and n.endswith('.jar'):
            try:
                walk(zipfile.ZipFile(io.BytesIO(z.read(n))), acc, ru, ids)
            except Exception:
                pass


def load(d):
    res = {}
    for f in os.listdir(d):
        if f.endswith('.jar'):
            p = os.path.join(d, f)
            acc, ru, ids = {}, {}, []
            try:
                walk(zipfile.ZipFile(p), acc, ru, ids)
            except Exception:
                continue
            res[f] = (hashlib.sha1(open(p, 'rb').read()).hexdigest(), ids[0] if ids else f, acc, ru)
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('old')
    ap.add_argument('new')
    ap.add_argument('--ru', required=True)
    ap.add_argument('--out')
    ap.add_argument('--skip', default='')
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding='utf-8')
    skip = set(filter(None, a.skip.split(',')))
    old, new = load(a.old), load(a.new)
    by_id = {v[1]: v for v in old.values()}
    hashes = {v[0] for v in old.values()}
    rep = collections.OrderedDict()
    for f, (h, mid, en, own_ru) in sorted(new.items()):
        if h in hashes or mid in skip:
            continue
        prev = by_id.get(mid, (None, None, {}, {}))[2]
        for ns, d in en.items():
            p = os.path.join(a.ru, 'assets', ns, 'lang', 'ru_ru.json')
            ours = json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {}
            for k, v in d.items():
                if prev.get(ns, {}).get(k) == v or not v.strip():
                    continue
                state = 'ours' if k in ours else 'mod' if own_ru.get(ns, {}).get(k, v) != v else 'missing'
                rep.setdefault(f, []).append({'ns': ns, 'key': k, 'en': v, 'old_en': prev.get(ns, {}).get(k), 'ru': ours.get(k), 'state': state})
    if a.out:
        json.dump(rep, open(a.out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    tot = collections.Counter()
    for f, items in rep.items():
        c = collections.Counter(i['state'] for i in items)
        changed = sum(1 for i in items if i['old_en'] is not None)
        tot.update(c)
        print('%-58s new %3d changed %3d | ours %3d, mod has ru %3d, MISSING %3d' % (f[:58], len(items) - changed, changed, c['ours'], c['mod'], c['missing']))
    print('total:', dict(tot))


if __name__ == '__main__':
    main()
