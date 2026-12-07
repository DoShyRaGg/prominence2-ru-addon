"""diff_base.py: what changed between two Prominence II .mrpack versions (step 1 of docs/PORTING.md), read only.

  python scripts/port/diff_base.py OLD.mrpack NEW.mrpack [--instance <minecraft dir>] [--out <dir>]

Writes <out>/diff_<old>_<new>.json (everything) and .md (the summary to read). With --instance (the translated
instance, still on OLD) every changed override is labelled: untouched (= OLD, can take NEW), local (changed by us:
merge by keys), already new, missing; local text configs get a 3-way key comparison (OLD pack / NEW pack / ours).
  - index files paired by Modrinth project id: added / removed / updated
  - files that moved between the index and overrides, and whether only the jar packaging changed
  - jars shipped in overrides paired by fabric.mod.json id: en_us strings added/changed/removed, mixin classes added/removed
  - zip datapacks/resource packs changed in overrides: entries added/removed/changed
  - FTB Quests chapters: quest ids added/removed, text lines changed
Nothing of the packs is copied anywhere; the report holds paths, names, keys and short values."""
import argparse, collections, hashlib, io, json, os, re, sys, zipfile

TEXT = ('.json', '.json5', '.toml', '.properties', '.txt', '.cfg', '.snbt', '.yml', '.yaml', '.ini', '.conf')
KV = re.compile(r'^\s*"?([\w.\-:/\[\] +]+?)"?\s*[:=]\s*(.*?),?\s*$')


def index(z):
    d = json.loads(z.read('modrinth.index.json'))
    out = {}
    for f in d['files']:
        m = re.search(r'/data/([^/]+)/versions/([^/]+)/', f['downloads'][0])
        out[f['path']] = dict(f, project=m.group(1) if m else None, vid=m.group(2) if m else None)
    return d, out


def overrides(z):
    res = {}
    for i in z.infolist():
        m = re.match(r'(?:client-)?overrides/(.+)', i.filename)
        if m and not i.is_dir():
            res[m.group(1)] = i
    return res


def crc_file(p):
    import zlib
    return zlib.crc32(open(p, 'rb').read()) & 0xffffffff


def kv(text):
    d = {}
    for l in text.splitlines():
        if l.strip().startswith(('#', '//')):
            continue
        m = KV.match(l)
        if m:
            d.setdefault(m.group(1), m.group(2))
    return d


def jar_info(data):
    """fabric id, en_us strings of every namespace, mixin class names (with package) of the jar's own mixin configs"""
    z = zipfile.ZipFile(io.BytesIO(data))
    fm = {}
    try:
        fm = json.loads(z.read('fabric.mod.json').decode('utf-8-sig'), strict=False)
    except Exception:
        pass
    lang = {}
    for n in z.namelist():
        m = re.match(r'assets/([^/]+)/lang/en_us\.json$', n)
        if m:
            try:
                lang.update({m.group(1) + ':' + k: v for k, v in json.loads(z.read(n).decode('utf-8-sig'), strict=False).items()})
            except Exception:
                pass
    mixins = set()
    for c in fm.get('mixins', []) or []:
        c = c if isinstance(c, str) else c.get('config')
        try:
            d = json.loads(z.read(c))
            for side in ('mixins', 'client', 'server'):
                mixins |= {d.get('package', '') + '.' + m for m in d.get(side) or []}
        except Exception:
            pass
    return fm.get('id'), fm.get('version'), lang, mixins, z


def entries(z):
    return {i.filename: i.CRC for i in z.infolist() if not i.is_dir()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('old')
    ap.add_argument('new')
    ap.add_argument('--instance')
    ap.add_argument('--out', default='.')
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding='utf-8')
    zo, zn = zipfile.ZipFile(a.old), zipfile.ZipFile(a.new)
    do, io_ = index(zo)
    dn, in_ = index(zn)
    oo, on = overrides(zo), overrides(zn)
    vo = do.get('versionId', os.path.basename(a.old))
    vn = dn.get('versionId', os.path.basename(a.new))
    inst = a.instance
    R = {'old': vo, 'new': vn, 'deps': [do.get('dependencies'), dn.get('dependencies')]}

    # ---- index, paired by project
    bo = {f['project']: p for p, f in io_.items()}
    bn = {f['project']: p for p, f in in_.items()}
    R['index_added'] = [dict(path=p, env=in_[p].get('env'), project=in_[p]['project']) for k, p in bn.items() if k not in bo]
    R['index_removed'] = [dict(path=p, project=io_[p]['project'], to_overrides=p in on) for k, p in bo.items() if k not in bn]
    R['index_updated'] = [dict(old=bo[k], new=p, project=k) for k, p in bn.items()
                          if k in bo and io_[bo[k]]['hashes']['sha512'] != in_[p]['hashes']['sha512']]

    # ---- moved between index and overrides
    moved = []
    for p in sorted(set(io_) & set(on)):
        if p in in_:
            continue
        new = zn.read(on[p].filename)
        same_sha1 = hashlib.sha1(new).hexdigest() == io_[p]['hashes']['sha1']
        note = 'identical' if same_sha1 else 'different bytes'
        if not same_sha1 and inst and os.path.exists(os.path.join(inst, p)) and p.endswith('.jar'):
            ea = entries(zipfile.ZipFile(os.path.join(inst, p)))
            eb = entries(zipfile.ZipFile(io.BytesIO(new)))
            d = sorted(k for k in set(ea) | set(eb) if ea.get(k) != eb.get(k))
            note = 'only META-INF/MANIFEST.MF' if d == ['META-INF/MANIFEST.MF'] else 'entries differ: ' + ', '.join(d[:4])
        moved.append({'path': p, 'way': 'index -> overrides', 'content': note})
    for p in sorted(set(in_) & set(oo)):
        if p not in io_:
            moved.append({'path': p, 'way': 'overrides -> index',
                          'content': 'identical' if hashlib.sha1(zo.read(oo[p].filename)).hexdigest() == in_[p]['hashes']['sha1'] else 'different bytes'})
    R['moved'] = moved

    # ---- overrides
    def local(rel, a_, b_):
        if not inst:
            return None
        p = os.path.join(inst, rel)
        if not os.path.exists(p):
            return 'missing'
        c = crc_file(p)
        return 'already new' if b_ and c == b_.CRC else 'untouched' if a_ and c == a_.CRC else 'local'

    ov = collections.defaultdict(list)
    for rel in sorted(set(oo) | set(on)):
        a_, b_ = oo.get(rel), on.get(rel)
        if a_ and b_ and a_.CRC == b_.CRC:
            continue
        if rel in in_ or rel in io_:
            continue  # reported as moved
        kind = 'added' if a_ is None else 'removed' if b_ is None else 'changed'
        ov[kind].append({'path': rel, 'local': local(rel, a_, b_)})
    R['overrides'] = ov

    # ---- 3-way keys of local text configs
    three = []
    for e in ov['changed']:
        rel = e['path']
        if e['local'] != 'local' or not rel.endswith(TEXT) or rel.startswith('config/ftbquests/'):
            continue
        A = kv(zo.read(oo[rel].filename).decode('utf-8', 'replace'))
        B = kv(zn.read(on[rel].filename).decode('utf-8', 'replace'))
        C = kv(open(os.path.join(inst, rel), encoding='utf-8', errors='replace').read())
        pack = {k: (A.get(k), B.get(k), C.get(k)) for k in set(A) | set(B) if A.get(k) != B.get(k)}
        ours = {k: (A.get(k), C.get(k)) for k in set(A) | set(C) if A.get(k) != C.get(k) and k not in pack}
        three.append({'path': rel, 'pack_changed': pack, 'ours_differs': ours})
    R['three_way'] = three

    # ---- jars in overrides: pair by fabric id
    def jars(z, ovs):
        out = {}
        for rel, i in ovs.items():
            if rel.startswith('mods/') and rel.endswith('.jar'):
                fid, ver, lang, mix, _ = jar_info(z.read(i.filename))
                out[fid or rel] = dict(path=rel, version=ver, lang=lang, mixins=mix, crc=i.CRC)
        return out
    jo, jn = jars(zo, oo), jars(zn, on)
    jr = []
    for fid in sorted(set(jo) | set(jn)):
        x, y = jo.get(fid), jn.get(fid)
        if x and y and x['crc'] == y['crc']:
            continue
        if not x or not y:
            jr.append({'id': fid, 'state': 'added' if y else 'removed', 'path': (y or x)['path']})
            continue
        la, lb = x['lang'], y['lang']
        jr.append({'id': fid, 'state': 'changed', 'old': x['path'], 'new': y['path'], 'version': [x['version'], y['version']],
                   'lang_added': {k: lb[k] for k in sorted(set(lb) - set(la))},
                   'lang_changed': {k: [la[k], lb[k]] for k in sorted(set(la) & set(lb)) if la[k] != lb[k]},
                   'lang_removed': sorted(set(la) - set(lb)),
                   'mixins_added': sorted(y['mixins'] - x['mixins']), 'mixins_removed': sorted(x['mixins'] - y['mixins'])})
    R['override_jars'] = jr

    # ---- changed zips (datapacks, resource packs) in overrides
    zr = []
    for e in ov['changed']:
        rel = e['path']
        if rel.endswith('.zip'):
            ea = entries(zipfile.ZipFile(io.BytesIO(zo.read(oo[rel].filename))))
            eb = entries(zipfile.ZipFile(io.BytesIO(zn.read(on[rel].filename))))
            zr.append({'path': rel, 'added': sorted(set(eb) - set(ea)), 'removed': sorted(set(ea) - set(eb)),
                       'changed': sorted(k for k in set(ea) & set(eb) if ea[k] != eb[k])})
    R['zips'] = zr

    # ---- quests
    qr = []
    for e in ov['changed'] + ov['added'] + ov['removed']:
        rel = e['path']
        if rel.startswith('config/ftbquests/quests/chapters/') and rel.endswith('.snbt'):
            ta = zo.read(oo[rel].filename).decode('utf-8', 'replace') if rel in oo else ''
            tb = zn.read(on[rel].filename).decode('utf-8', 'replace') if rel in on else ''
            ia = set(re.findall(r'^\t\t\tid: "([0-9A-F]{16})"', ta, re.M))
            ib = set(re.findall(r'^\t\t\tid: "([0-9A-F]{16})"', tb, re.M))
            la, lb = collections.Counter(ta.splitlines()), collections.Counter(tb.splitlines())
            txt = [l.strip()[:120] for l in (lb - la) if re.search(r'(title|subtitle|description|text)\s*:|^\s*"', l)]
            qr.append({'path': rel, 'quests_added': len(ib - ia), 'quests_removed': len(ia - ib), 'text_lines_new': txt[:15]})
    R['quests'] = qr

    os.makedirs(a.out, exist_ok=True)
    base = os.path.join(a.out, 'diff_%s_%s' % (vo, vn))
    json.dump(R, open(base + '.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=list)
    md = summary(R)
    open(base + '.md', 'w', encoding='utf-8', newline='\n').write(md)
    print(md)
    print('written:', base + '.json', base + '.md')


def summary(R):
    L = ['# Prominence II %s -> %s' % (R['old'], R['new']), '', 'Dependencies: %s -> %s' % tuple(R['deps']), '']
    L += ['## Index: %d added, %d removed, %d updated' % (len(R['index_added']), len(R['index_removed']), len(R['index_updated']))]
    L += ['- added: %s (%s)' % (x['path'], (x.get('env') or {}).get('server', '')) for x in R['index_added']]
    L += ['- removed: %s%s' % (x['path'], ' (now in overrides)' if x['to_overrides'] else '') for x in R['index_removed']]
    L += ['- updated: %s -> %s' % (os.path.basename(x['old']), os.path.basename(x['new'])) for x in R['index_updated']]
    L += ['', '## Moved between index and overrides: %d' % len(R['moved'])]
    L += ['- %s: %s (%s)' % (x['way'], x['path'], x['content']) for x in R['moved']]
    for k in ('added', 'removed', 'changed'):
        items = R['overrides'][k]
        L += ['', '## Overrides %s: %d' % (k, len(items))]
        groups = collections.Counter()
        for e in items:
            top = e['path'].split('/')
            key = '/'.join(top[:2]) if len(top) > 2 and top[0] in ('shaderpacks', 'modernfix') else e['path']
            groups[(key, e['local'])] += 1
        for (p, st), n in sorted(groups.items()):
            L.append('- %s%s%s' % (p, ' [%s]' % st if st else '', ' x%d' % n if n > 1 else ''))
    if R['three_way']:
        L += ['', '## 3-way keys of our changed configs']
        for t in R['three_way']:
            L.append('- %s: pack changed %d keys, ours differs in %d' % (t['path'], len(t['pack_changed']), len(t['ours_differs'])))
            for k, (o, n, c) in list(t['pack_changed'].items())[:6]:
                L.append('  - PACK %s: %s -> %s | ours %s' % (k, str(o)[:60], str(n)[:60], str(c)[:60]))
    L += ['', '## Jars in overrides']
    for j in R['override_jars']:
        if j['state'] != 'changed':
            L.append('- %s: %s (%s)' % (j['id'], j['state'], j['path']))
            continue
        L.append('- %s %s -> %s: en_us +%d ~%d -%d, mixins +%s -%s' % (j['id'], j['version'][0], j['version'][1], len(j['lang_added']),
                                                                       len(j['lang_changed']), len(j['lang_removed']), j['mixins_added'], j['mixins_removed']))
    if R['zips']:
        L += ['', '## Changed zips in overrides']
        L += ['- %s: +%d -%d ~%d' % (z['path'], len(z['added']), len(z['removed']), len(z['changed'])) for z in R['zips']]
    if R['quests']:
        L += ['', '## Quest chapters']
        L += ['- %s: +%d / -%d quests, %d new text lines' % (q['path'], q['quests_added'], q['quests_removed'], len(q['text_lines_new'])) for q in R['quests']]
    return '\n'.join(L) + '\n'


if __name__ == '__main__':
    main()
