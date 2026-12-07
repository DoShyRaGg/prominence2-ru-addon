"""emulate_base_update.py <instance folder> <old.mrpack> <new.mrpack> --prism <Prism folder> [--go]: what Prism's
"update modpack" does to an instance, for the player-update test (step 5 of docs/PORTING.md; a test instance only):
  - files of the old version (index files and overrides) that the new version no longer has are deleted;
  - index files of the new version are downloaded where missing or different (sha512 checked);
  - the new overrides are written over the instance's files (the player's configs go back to the pack's own);
  - the Fabric loader in mmc-pack.json becomes the one the new mrpack asks for.
Without --go only prints what it would do."""
import hashlib, json, os, sys, urllib.request, zipfile
sys.stdout.reconfigure(encoding='utf-8')
NAME, OLD, NEW = sys.argv[1:4]
GO = '--go' in sys.argv
PRISM = sys.argv[sys.argv.index('--prism') + 1]
INST = os.path.join(PRISM, 'instances', NAME) + '/'
if os.path.exists(INST + 'minecraft/saves') and any(not n.startswith('_') for n in os.listdir(INST + 'minecraft/saves')):
    raise SystemExit('this instance has real worlds: use a test instance')
MC = INST + 'minecraft/'
zo, zn = zipfile.ZipFile(OLD), zipfile.ZipFile(NEW)


def files(z):
    idx = json.loads(z.read('modrinth.index.json'))
    ix = {f['path']: f for f in idx['files'] if f.get('env', {}).get('client', 'required') != 'unsupported'}
    ov = {}
    for n in z.namelist():
        for pre in ('overrides/', 'client-overrides/'):
            if n.startswith(pre) and not n.endswith('/'):
                ov[n[len(pre):]] = n
    return idx, ix, ov


io_, ixo, ovo = files(zo)
in_, ixn, ovn = files(zn)
gone = sorted((set(ixo) | set(ovo)) - (set(ixn) | set(ovn)))
dele = [p for p in gone if os.path.exists(MC + p)]
print('old files the new version drops: %d, present in the instance: %d' % (len(gone), len(dele)))
for p in dele[:40]:
    print('  delete', p)
need = []
for p, f in ixn.items():
    lp = MC + p
    if not os.path.exists(lp) or hashlib.sha512(open(lp, 'rb').read()).hexdigest() != f['hashes']['sha512']:
        need.append(f)
print('index files to download: %d' % len(need), [f['path'] for f in need][:20])
print('overrides to write: %d' % len(ovn))
loader = in_['dependencies']['fabric-loader']
print('fabric loader ->', loader)
if not GO:
    raise SystemExit('dry run (add --go)')
for p in dele:
    os.remove(MC + p)
for f in need:
    req = urllib.request.Request(f['downloads'][0], headers={'User-Agent': 'prominence2-ru-addon port tools'})
    b = urllib.request.urlopen(req, timeout=120).read()
    if hashlib.sha512(b).hexdigest() != f['hashes']['sha512']:
        raise SystemExit('sha512 mismatch: ' + f['path'])
    os.makedirs(os.path.dirname(MC + f['path']), exist_ok=True)
    open(MC + f['path'], 'wb').write(b)
for rel, n in ovn.items():
    os.makedirs(os.path.dirname(MC + rel), exist_ok=True)
    data = zn.read(n)
    if os.path.exists(MC + rel):  # 'wb' cannot replace a hidden file on Windows (Euphoria's .data.json)
        with open(MC + rel, 'r+b') as f:
            f.write(data); f.truncate()
    else:
        open(MC + rel, 'wb').write(data)
mp = json.load(open(INST + 'mmc-pack.json', encoding='utf-8'))
for c in mp['components']:
    if c.get('uid') == 'net.fabricmc.fabric-loader':
        c['version'] = loader
        c.pop('cachedVersion', None)
json.dump(mp, open(INST + 'mmc-pack.json', 'w', encoding='utf-8'), indent=4)
print('done')
