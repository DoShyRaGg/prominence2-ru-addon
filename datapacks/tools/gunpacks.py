"""gunpacks.py: every TACZ gun pack the game loads, for our generators (tacz_balance.py, tacz_scaling/gun_balance.py).

Sources: tacz/<folder>/ (the default pack is extracted there), tacz/*.zip, and packs bundled inside mod jars under
assets/<modid>/custom/<pack>/ (e.g. Elite X Quality Guns). Yields (label, names, read): names are paths inside the
pack ("data/<ns>/..."), read(name) -> bytes.
"""
import glob, os, zipfile

SKIP_PREFIXES = ('data/zeta_g/',)  # LR Tactical grenades/stims stripped from the Helldivers pack


def sources(mc='.'):
    seen = set()  # pack names already in tacz/: mods export their bundled pack there on launch (Elite X does)
    for p in sorted(glob.glob(os.path.join(mc, 'tacz', '*'))):
        seen.add(os.path.basename(p)[:-4] if p.endswith('.zip') else os.path.basename(p))
        if os.path.isdir(p):
            names = [os.path.relpath(f, p).replace(os.sep, '/') for f in glob.glob(os.path.join(p, '**', '*'), recursive=True)
                     if os.path.isfile(f)]
            yield os.path.basename(p), names, (lambda n, p=p: open(os.path.join(p, n), 'rb').read())
        elif p.endswith('.zip'):
            z = zipfile.ZipFile(p)
            yield os.path.basename(p), z.namelist(), z.read
    for j in sorted(glob.glob(os.path.join(mc, 'mods', '*.jar'))):
        try:
            z = zipfile.ZipFile(j)
        except Exception:
            continue
        packs = {}
        for n in z.namelist():
            parts = n.split('/')
            if len(parts) > 4 and parts[0] == 'assets' and parts[2] == 'custom' and not n.endswith('/'):
                prefix = '/'.join(parts[:4]) + '/'
                if parts[3] in seen:
                    continue  # already exported to tacz/ (incl. TACZ's own tacz_default_gun): that copy is what loads
                packs.setdefault(prefix, []).append(n[len(prefix):])
        for prefix, names in packs.items():
            yield os.path.basename(j) + '!' + prefix, names, (lambda n, z=z, prefix=prefix: z.read(prefix + n))


def data_files(mc='.'):
    """(path inside pack, bytes) of every pack's data/*.json, skipping SKIP_PREFIXES"""
    for label, names, read in sources(mc):
        for n in names:
            if n.startswith('data/') and n.endswith('.json') and not n.startswith(SKIP_PREFIXES):
                yield n, read(n)
