"""Check the packwiz pack the way packwiz-installer will see it (CI and local, no network, no instance):
  1. pack.toml [index] hash = hash of index.toml
  2. every [[files]] entry of index.toml exists and its hash matches the committed bytes
  3. every file under pack/ is in the index (packwiz refresh was not forgotten)
  4. every metafile (*.pw.toml) has a download url, hash-format and hash
  5. --core <jar>: the freshly built addon-core.jar against the sha512 in pack/prominence-addon/addon-core.pw.toml
     (a warning only: on dev the core sources may be ahead of the last release)
  python scripts/check_pack.py [--core build/libs/addon-core.jar]
Exit code 1 on any error. Needs Python 3.11+ (tomllib)."""
import hashlib, os, sys, tomllib

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'pack')
SKIP = {'pack.toml', 'index.toml', '.packwizignore'}
errors = []


def digest(path, fmt):
    h = hashlib.new(fmt)
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


pack = tomllib.load(open(os.path.join(ROOT, 'pack.toml'), 'rb'))
idx = pack['index']
if digest(os.path.join(ROOT, idx['file']), idx['hash-format']) != idx['hash']:
    errors.append(f"pack.toml: hash of {idx['file']} does not match (run packwiz refresh)")

index = tomllib.load(open(os.path.join(ROOT, idx['file']), 'rb'))
default_fmt = index.get('hash-format', 'sha256')
listed = set()
metafiles = 0
for e in index.get('files', []):
    rel = e['file']
    listed.add(rel)
    p = os.path.join(ROOT, rel)
    if not os.path.isfile(p):
        errors.append(f'{rel}: in index.toml but missing')
        continue
    if digest(p, e.get('hash-format', default_fmt)) != e['hash']:
        errors.append(f'{rel}: hash differs from index.toml (run packwiz refresh)')
    if e.get('metafile'):
        metafiles += 1
        d = tomllib.load(open(p, 'rb')).get('download', {})
        if not (d.get('url') or d.get('mode')) or not d.get('hash') or not d.get('hash-format'):
            errors.append(f'{rel}: metafile without download url/hash')

on_disk = set()
for r, _, fs in os.walk(ROOT):
    for f in fs:
        rel = os.path.relpath(os.path.join(r, f), ROOT).replace(os.sep, '/')
        if rel not in SKIP:
            on_disk.add(rel)
for rel in sorted(on_disk - listed):
    errors.append(f'{rel}: not in index.toml (run packwiz refresh)')

if '--core' in sys.argv:
    jar = sys.argv[sys.argv.index('--core') + 1]
    meta = tomllib.load(open(os.path.join(ROOT, 'prominence-addon', 'addon-core.pw.toml'), 'rb'))['download']
    got = digest(jar, meta['hash-format'])
    if got == meta['hash']:
        print('core: the built addon-core.jar is byte-identical to the released one')
    else:
        print(f"::warning::the built addon-core.jar differs from {meta['url']} (sources changed since that release?)")

print(f'files: {len(listed)} ({metafiles} metafiles), errors: {len(errors)}')
for m in errors[:50]:
    print('::error::' + m)
sys.exit(1 if errors else 0)
