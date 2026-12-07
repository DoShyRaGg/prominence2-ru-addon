"""fetch_base.py: list the Prominence II versions on Modrinth, or download one .mrpack and check its sha512.
The addon's base is always the Modrinth build (the CurseForge archive of the same version differs).

  python scripts/port/fetch_base.py --list                       newest versions (number, id, date, size)
  python scripts/port/fetch_base.py 4.1.11 --out <dir>           -> <dir>/Prominence_v4.1.11.mrpack (sha512 checked)

A version is matched by its number with or without the leading "v" ("4.1.11", "v4.1.11") or by its Modrinth id.
Downloading again over an existing file with the right sha512 does nothing."""
import argparse, hashlib, json, os, sys, urllib.request

PROJECT = 'EGs3lC8D'  # Prominence II: Hasturian Era on Modrinth
UA = {'User-Agent': 'prominence2-ru-addon port tools'}


def api(path):
    return json.loads(urllib.request.urlopen(urllib.request.Request('https://api.modrinth.com/v2/' + path, headers=UA), timeout=60).read())


def primary(v):
    return next((f for f in v['files'] if f.get('primary')), v['files'][0])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('version', nargs='?')
    ap.add_argument('--out', default='.')
    ap.add_argument('--list', action='store_true')
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding='utf-8')
    versions = api(f'project/{PROJECT}/version')
    if a.list or not a.version:
        for v in versions[:8]:
            f = primary(v)
            print('%-10s %s  %s  %s  %.1f MB  loader %s' % (v['version_number'], v['id'], v['date_published'][:10], v['version_type'],
                                                       f['size'] / 1e6, v.get('loaders')))
        return
    want = a.version.lstrip('v')
    v = next((x for x in versions if x['id'] == a.version or x['version_number'].lstrip('v') == want), None)
    if not v:
        raise SystemExit('no such version on Modrinth: ' + a.version)
    f = primary(v)
    os.makedirs(a.out, exist_ok=True)
    dst = os.path.join(a.out, 'Prominence_v%s.mrpack' % want)
    sha = f['hashes']['sha512']
    if os.path.exists(dst) and hashlib.sha512(open(dst, 'rb').read()).hexdigest() == sha:
        print('already there, sha512 ok:', dst)
        return
    print('downloading', f['filename'], '%.1f MB' % (f['size'] / 1e6), 'from', f['url'])
    data = urllib.request.urlopen(urllib.request.Request(f['url'], headers=UA), timeout=600).read()
    if hashlib.sha512(data).hexdigest() != sha:
        raise SystemExit('sha512 mismatch, nothing written')
    open(dst, 'wb').write(data)
    print('saved, sha512 ok:', dst, '| version id', v['id'], '| published', v['date_published'][:10])


if __name__ == '__main__':
    main()
