"""Build the lite profile's packwiz entry point from pack/lite.json:
  pack/index-lite.toml  the index.toml entries matching lite.json "include" (fnmatch on the path) + the "extra" files
                        (lite-only, e.g. FTB in the server pack's versions), entries copied as they are
  pack/pack-lite.toml   pack.toml with the name, version and [versions] of the full pack, pointing at index-lite.toml
Run after every packwiz refresh (scripts/port and the release scripts do). --check: exit 1 when the files on disk
differ from what would be written (CI). Needs Python 3.11+.
  python scripts/gen_lite.py [--check] [--root=<pack folder>]  (--root: a copy of pack/, e.g. a local test pack)"""
import fnmatch, hashlib, json, os, re, sys, tomllib

ROOT = next((a[7:] for a in sys.argv if a.startswith('--root=')), os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'pack'))


def sha256(path):
    with open(path, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()


def build():
    lite = json.load(open(os.path.join(ROOT, 'lite.json'), encoding='utf-8'))
    text = open(os.path.join(ROOT, 'index.toml'), encoding='utf-8').read().replace('\r\n', '\n')
    head, *blocks = text.split('\n[[files]]\n')
    errors, out, used = [], [], set()
    for b in blocks:
        path = re.search(r'^file = "([^"]+)"', b, re.M).group(1)
        hit = [p for p in lite['include'] if fnmatch.fnmatchcase(path, p)]
        if hit:
            used.update(hit)
            out.append((path, b.rstrip('\n')))
    for p in lite['include']:
        if p not in used:
            errors.append(f'lite.json: "{p}" matches nothing in index.toml')
    for rel in lite.get('extra', []):
        full = os.path.join(ROOT, rel)
        if not os.path.isfile(full):
            errors.append(f'lite.json: extra file {rel} is missing')
            continue
        b = f'file = "{rel}"\nhash = "{sha256(full)}"' + ('\nmetafile = true' if rel.endswith('.pw.toml') else '')
        out.append((rel, b))
    out.sort(key=lambda e: e[0])
    index = head.rstrip('\n') + '\n' + ''.join('\n[[files]]\n' + b + '\n' for _, b in out)
    pack = open(os.path.join(ROOT, 'pack.toml'), encoding='utf-8').read().replace('\r\n', '\n')
    pack = re.sub(r'^name = "([^"]*)"', lambda m: f'name = "{m.group(1)} Lite"', pack, count=1, flags=re.M)
    pack = re.sub(r'(\[index\]\nfile = )"[^"]*"', r'\1"index-lite.toml"', pack)
    pack = re.sub(r'(\[index\][^\[]*?hash = )"[0-9a-f]+"', lambda m: m.group(1) + '"' + hashlib.sha256(index.encode()).hexdigest() + '"', pack)
    tomllib.loads(index), tomllib.loads(pack)  # both must stay valid TOML
    return index, pack, len(out), errors


def main():
    index, pack, n, errors = build()
    for e in errors:
        print('::error::' + e)
    if errors:
        sys.exit(1)
    files = {'index-lite.toml': index, 'pack-lite.toml': pack}
    if '--check' in sys.argv:
        stale = [f for f, t in files.items()
                 if not os.path.isfile(os.path.join(ROOT, f)) or open(os.path.join(ROOT, f), 'rb').read() != t.encode()]
        for f in stale:
            print(f'::error::pack/{f} is out of date: run python scripts/gen_lite.py')
        print(f'lite: {n} entries, ' + ('stale: ' + ', '.join(stale) if stale else 'up to date'))
        sys.exit(1 if stale else 0)
    for f, t in files.items():
        with open(os.path.join(ROOT, f), 'wb') as fh:
            fh.write(t.encode())
    print(f'lite: {n} entries written to pack/index-lite.toml, pack/pack-lite.toml')


if __name__ == '__main__':
    main()
