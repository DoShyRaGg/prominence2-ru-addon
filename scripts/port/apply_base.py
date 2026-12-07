"""apply_base.py: move the translated instance to a new Prominence II version file by file (step 6 of docs/PORTING.md),
never with Prism's update button. Dry run by default: prints every change; --go applies them. Nothing is deleted:
whatever leaves the instance is moved under --backup/removed_by_<new>/.

  python scripts/port/apply_base.py --instance INST --old OLD.mrpack --new NEW.mrpack --diff diff_<old>_<new>.json
         --jars <mods dir of a test instance of the new base> --backup <dir> --version-id <Modrinth version id>
         [--decisions decisions.json] [--go]

--diff:  the report of diff_base.py made with --instance (gives the state of each changed override).
--jars:  index jars of the new base are taken from there (sha512 checked), else downloaded from the Modrinth CDN.
--decisions: {"<override path>": "keep" | "new" | {"set": {"<key>": "<value as written in the file>"}}} for configs we
         changed that the new base also changed (diff_base "3-way keys": pack changed > 0). Configs where the pack changed
         no key are kept; a local config the decisions do not cover stops the run.
Quest files (config/ftbquests/**): the old and new versions are keyed with the instance's ru_translation_tools/quests.py
in a temp folder; if keyed-old equals ours the keyed-new one is written and the new keys go into quest_en.json, else stop.
Index mods we removed ourselves (old file not installed) stay removed. Loader and ManagedPackVersion* are set in Prism's files."""
import argparse, hashlib, json, os, re, shutil, subprocess, sys, tempfile, urllib.parse, urllib.request, zipfile

UA = {'User-Agent': 'prominence2-ru-addon port tools'}


def sha512(p):
    return hashlib.sha512(open(p, 'rb').read()).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    for a in ('--instance', '--old', '--new', '--diff', '--jars', '--backup', '--version-id'):
        ap.add_argument(a, required=True)
    ap.add_argument('--decisions')
    ap.add_argument('--go', action='store_true')
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding='utf-8')
    MC = a.instance.rstrip('/\\') + '/'
    INST = os.path.dirname(os.path.normpath(MC)) + '/'
    zo, zn = zipfile.ZipFile(a.old), zipfile.ZipFile(a.new)
    R = json.load(open(a.diff, encoding='utf-8'))
    dec = json.load(open(a.decisions, encoding='utf-8')) if a.decisions else {}
    newidx = json.loads(zn.read('modrinth.index.json'))
    ixo = {f['path']: f for f in json.loads(zo.read('modrinth.index.json'))['files']}
    ixn = {f['path']: f for f in newidx['files']}
    BAK = os.path.join(a.backup, 'removed_by_' + newidx.get('versionId', 'new')) + '/'
    plan, stop = [], []

    def act(group, text, fn=None):
        plan.append((group, text, fn))

    def move_out(rel):
        def f():
            os.makedirs(os.path.dirname(BAK + rel), exist_ok=True)
            shutil.move(MC + rel, BAK + rel)
        return f

    def write_bytes(rel, data):
        def f():
            os.makedirs(os.path.dirname(MC + rel), exist_ok=True)
            if os.path.exists(MC + rel):  # 'wb' cannot replace a hidden file on Windows
                with open(MC + rel, 'r+b') as h:
                    h.write(data)
                    h.truncate()
            else:
                open(MC + rel, 'wb').write(data)
        return f

    def index_file(path):
        f = ixn[path]
        local = os.path.join(a.jars, os.path.basename(path))
        if os.path.exists(local) and sha512(local) == f['hashes']['sha512']:
            return open(local, 'rb').read()
        b = urllib.request.urlopen(urllib.request.Request(f['downloads'][0], headers=UA), timeout=300).read()
        if hashlib.sha512(b).hexdigest() != f['hashes']['sha512']:
            raise SystemExit('sha512 mismatch: ' + path)
        return b

    # ---- .index tomls (Prism's mod metadata)
    IDX = MC + 'mods/.index/'
    tomls = {}
    if os.path.isdir(IDX):
        for t in os.listdir(IDX):
            m = re.search(r"^filename = '(.*)'$", open(IDX + t, encoding='utf-8').read(), re.M)
            if m:
                tomls[m.group(1)] = t
    ids = lambda u: re.search(r'/data/([^/]+)/versions/([^/]+)/', u).groups()

    def api(path):
        return json.loads(urllib.request.urlopen(urllib.request.Request('https://api.modrinth.com/v2/' + path, headers=UA), timeout=60).read())

    need = [x['new'] for x in R['index_updated']] + [x['path'] for x in R['index_added']]
    vers = {v['id']: v for v in api('versions?ids=' + urllib.parse.quote(json.dumps([ids(ixn[p]['downloads'][0])[1] for p in need])))} if need else {}
    projs = {p['id']: p for p in api('projects?ids=' + urllib.parse.quote(json.dumps([ids(ixn[p]['downloads'][0])[0] for p in need])))} if need else {}

    def toml(path, old_toml=None):
        f = ixn[path]
        pid, vid = ids(f['downloads'][0])
        v, p = vers[vid], projs[pid]
        fn = os.path.basename(path)
        if old_toml:
            body = open(IDX + old_toml, encoding='utf-8').read()
            for k, val in (('filename', fn), ('hash', f['hashes']['sha512']), ('url', f['downloads'][0]), ('version', vid),
                           ('x-prismlauncher-version-number', v['version_number']), ('x-prismlauncher-release-type', v['version_type'])):
                body = re.sub(r"^%s = '.*'$" % re.escape(k), "%s = '%s'" % (k, val), body, flags=re.M)
            return old_toml, body
        side = 'client' if p['server_side'] == 'unsupported' else ('server' if p['client_side'] == 'unsupported' else 'both')
        return p['slug'] + '.pw.toml', ("filename = '%s'\nname = '%s'\nside = '%s'\nx-prismlauncher-loaders = [ 'fabric' ]\n"
            "x-prismlauncher-mc-versions = [ '%s' ]\nx-prismlauncher-release-type = '%s'\nx-prismlauncher-version-number = '%s'\n\n"
            "[download]\nhash = '%s'\nhash-format = 'sha512'\nmode = 'url'\nurl = '%s'\n\n[update.modrinth]\nmod-id = '%s'\nversion = '%s'\n") % (
            fn, p['title'].replace("'", ''), side, newidx['dependencies']['minecraft'], v['version_type'], v['version_number'],
            f['hashes']['sha512'], f['downloads'][0], pid, vid)

    def put_toml(name, body):
        def f():
            open(IDX + name, 'w', encoding='utf-8', newline='\n').write(body)
        return f

    # ---- index
    for x in R['index_updated']:
        o, n = x['old'], x['new']
        G = 'index: updated'
        if not os.path.exists(MC + o):
            act(G, '%s: not installed (removed by us), stays out' % os.path.basename(o))
            continue
        act(G, '%s -> %s' % (os.path.basename(o), os.path.basename(n)), move_out(o))
        act(G, '  + ' + n, write_bytes(n, index_file(n)))
        t = tomls.get(os.path.basename(o))
        if t:
            name, body = toml(n, t)
            act(G, '  .index/%s updated' % name, put_toml(name, body))
    for x in R['index_added']:
        p = x['path']
        if os.path.exists(MC + p) and sha512(MC + p) == ixn[p]['hashes']['sha512']:
            act('index: added', '%s already installed' % p)
        else:
            act('index: added', '+ ' + p, write_bytes(p, index_file(p)))
        if p.startswith('mods/') and os.path.basename(p) not in tomls:
            name, body = toml(p)
            act('index: added', '  .index/%s new' % name, put_toml(name, body))
    for x in R['index_removed']:
        p = x['path']
        if x['to_overrides']:
            continue  # handled with the moved files
        if os.path.exists(MC + p):
            act('index: removed by the new base', p, move_out(p))
        t = tomls.get(os.path.basename(p))
        if t:
            act('index: removed by the new base', '  .index/%s out' % t, move_out('mods/.index/' + t))
    for x in R['moved']:
        p = x['path']
        if x['way'] == 'index -> overrides':
            if os.path.exists(MC + p):
                act('moved: index -> overrides', '%s (%s): the pack\'s copy' % (p, x['content']), write_bytes(p, zn.read('overrides/' + p)))
            t = tomls.get(os.path.basename(p))
            if t:
                act('moved: index -> overrides', '  .index/%s out' % t, move_out('mods/.index/' + t))

    # ---- overrides
    def quest(rel):
        return rel.startswith('config/ftbquests/')
    qfiles = []
    for e in R['overrides']['added']:
        rel = e['path']
        if rel.startswith('modernfix/'):
            continue  # ModernFix structure cache: the game rebuilds it
        if quest(rel):
            qfiles.append(('added', rel))
            continue
        act('overrides: added', rel, write_bytes(rel, zn.read('overrides/' + rel)))
    for e in R['overrides']['removed']:
        rel = e['path']
        if os.path.exists(MC + rel):
            act('overrides: removed by the new base', rel, move_out(rel))
    three = {t['path']: t for t in R.get('three_way', [])}
    for e in R['overrides']['changed']:
        rel, st = e['path'], e['local']
        if quest(rel):
            qfiles.append(('changed', rel))
            continue
        if st == 'already new':
            continue
        d = dec.get(rel)
        if st == 'untouched' or d == 'new':
            act('overrides: changed -> new file' + (' (decision)' if d == 'new' else ''), rel, write_bytes(rel, zn.read('overrides/' + rel)))
        elif st == 'missing':
            act('overrides: changed but not in the instance (removed by us)', rel)
        elif d == 'keep' or (d is None and rel in three and not three[rel]['pack_changed']):
            act('overrides: kept ours' + (' (decision)' if d == 'keep' else ' (the new base changed no key)'), rel)
        elif isinstance(d, dict) and 'set' in d:
            def f(rel=rel, kv=d['set']):
                t = open(MC + rel, encoding='utf-8', newline='').read()
                for k, v in kv.items():
                    t2 = re.sub(r'(?m)^(\s*"?%s"?\s*[=:]\s*).*?(,?)\s*$' % re.escape(k), lambda m: m.group(1) + v + m.group(2), t, count=1)
                    assert t2 != t, (rel, k)
                    t = t2
                open(MC + rel, 'w', encoding='utf-8', newline='').write(t)
            act('overrides: ours + keys of the new base (decision)', '%s: %s' % (rel, d['set']), f)
        else:
            stop.append('%s: changed by the new base and by us; add a decision' % rel)

    # ---- quests: key old and new with the instance's quests.py, compare keyed-old with ours
    if qfiles:
        tool = os.path.join(MC, 'ru_translation_tools', 'quests.py')
        tmp = tempfile.mkdtemp(prefix='apply_base_q_')
        for side, z in (('old', zo), ('new', zn)):
            for kind, rel in qfiles:
                if side == 'old' and kind == 'added':
                    continue
                dst = os.path.join(tmp, side, rel)
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                open(dst, 'wb').write(z.read('overrides/' + rel))
            shutil.copy2(os.path.join(MC, 'ru_translation_tools', 'quest_en.json'), os.path.join(tmp, side + '.json'))
            subprocess.run([sys.executable, '-I', '-X', 'utf8', tool, os.path.join(tmp, side), os.path.join(tmp, side + '.json')],
                           check=True, capture_output=True)
        for kind, rel in qfiles:
            if kind == 'changed':
                if not os.path.exists(MC + rel):
                    act('quests', '%s: not in the instance, skipped' % rel)
                    continue
                if open(os.path.join(tmp, 'old', rel), 'rb').read() != open(MC + rel, 'rb').read():
                    stop.append('%s: keyed old chapter differs from ours (merge by hand)' % rel)
                    continue
            act('quests', '%s: %s, keyed' % (rel, kind), write_bytes(rel, open(os.path.join(tmp, 'new', rel), 'rb').read()))
        qn = json.load(open(os.path.join(tmp, 'new.json'), encoding='utf-8'))
        qo = json.load(open(os.path.join(MC, 'ru_translation_tools', 'quest_en.json'), encoding='utf-8'))
        added = sorted(set(qn) - set(qo))
        act('quests', 'quest_en.json: +%d keys' % len(added), write_bytes('ru_translation_tools/quest_en.json',
                                                                       json.dumps(dict(qo, **{k: qn[k] for k in added}), ensure_ascii=False, indent=1).encode('utf-8')))

    # ---- Prism's files
    def set_loader():
        mp = json.load(open(INST + 'mmc-pack.json', encoding='utf-8'))
        for c in mp['components']:
            if c.get('uid') == 'net.fabricmc.fabric-loader':
                c['version'] = newidx['dependencies']['fabric-loader']
                c.pop('cachedVersion', None)
        json.dump(mp, open(INST + 'mmc-pack.json', 'w', encoding='utf-8'), indent=4)

    def set_cfg():
        t = open(INST + 'instance.cfg', encoding='utf-8', newline='').read()
        name = re.search(r'(?m)^ManagedPackVersionName=(.*)$', t)
        base = re.sub(r'\s*v?[\d.]+\w*$', '', name.group(1).strip()) if name else 'Prominence™ II: Hasturian Era'
        t = re.sub(r'(?m)^ManagedPackVersionID=.*$', 'ManagedPackVersionID=' + a.version_id, t)
        t = re.sub(r'(?m)^ManagedPackVersionName=.*$', 'ManagedPackVersionName=%s %s' % (base, newidx.get('versionId', '')), t)
        open(INST + 'instance.cfg', 'w', encoding='utf-8', newline='').write(t)

    act('instance', 'mmc-pack.json: Fabric Loader -> ' + newidx['dependencies']['fabric-loader'], set_loader)
    act('instance', 'instance.cfg: ManagedPackVersionID %s, name ... %s' % (a.version_id, newidx.get('versionId')), set_cfg)

    group = None
    for g, text, fn in plan:
        if g != group:
            print('\n== ' + g)
            group = g
        print('  ' + text)
    if stop:
        print('\nSTOP, decide first:')
        for s in stop:
            print('  ' + s)
        raise SystemExit(1)
    n = sum(1 for p in plan if p[2])
    if not a.go:
        print('\nDRY RUN: %d actions (add --go)' % n)
        return
    for g, text, fn in plan:
        if fn:
            fn()
    print('\nAPPLIED %d actions; moved-out files are in %s' % (n, BAK))


if __name__ == '__main__':
    main()
