# tacz_packs.py <antiques.zip> <gunpowder.zip> <helldivers.zip>
# Run from minecraft/. Writes cleaned TACZ gunpacks into tacz/. Recipe balance, Ad Astra gating and
# Create recipes are made from these cleaned packs by tacz_balance.py.
#
# Cleaning (TACZ: Refabricated on Fabric, no LR Tactical / GunsmithLib):
# - drop files whose path is not a valid resource location (spaces, capitals: "New folder", Effekseer
#   textures, "ar_laser copy.json") - strict loaders can crash on them;
# - Helldivers: drop the zeta_g namespace (grenades and stims are LR Tactical items) and the
#   lrtactical:* tabs of the Terminal workbench; effeks/ (only GunsmithLib uses them).
# - Gunpowder Revolution: drop the stray scripts.rar and the AI-agent notes (assets/*.md).
# - Helldivers zip holds two packs: "Escalation of Freedom" (zeta, kept) and Koei's "HellDivers2" (helldiver2,
#   removed 2026-11-05 - weaker quality). Only the helldiver2 animations/sounds that zeta's
#   SG-225SP borrows stay; helldiver2 entries are removed from the shared tacz attachment tags.
#   `python prominence_patches/tacz_packs.py --drop-hd2` applies just this step to the installed zip.
import json, os, re, sys, zipfile

VALID = re.compile(r'(assets|data)/[a-z0-9_.-]+/[a-z0-9/._-]+')


def strip_comments(t):
    # TACZ json allows // comments; skip "//" inside strings
    out, i, s = [], 0, False
    while i < len(t):
        c = t[i]
        if s:
            out.append(c)
            if c == '\\':
                out.append(t[i + 1]); i += 1
            elif c == '"':
                s = False
        elif c == '"':
            s = True; out.append(c)
        elif t.startswith('//', i):
            while i < len(t) and t[i] != '\n':
                i += 1
            continue
        else:
            out.append(c)
        i += 1
    return ''.join(out)


def keep(name, drop_ns=()):
    if name.endswith('/'):
        return False
    if re.match(r'(assets|data)/', name):
        if not VALID.fullmatch(name):
            return False
        if name.split('/')[1] in drop_ns or '/effeks/' in name or name.endswith('.rar'):
            return False
        return True
    return name == 'gunpack.meta.json' or name.startswith('gunpack')  # skip stray .md/.txt files


def fix_lang(text):
    # lang files with // comments or missing commas between entries (Antiques): the game skips them
    t = strip_comments(text.lstrip('﻿'))
    try:
        d = json.loads(t, strict=False)
    except ValueError:
        t = re.sub(r'"[ \t]*\r?\n(\s*")', r'",\n\1', t)
        t = re.sub(r',(\s*})', r'\1', t)
        d = json.loads(t, strict=False)
    return json.dumps(d, ensure_ascii=False, indent=1)


def clean(src, dst, drop_ns=(), patch=None):
    zin = zipfile.ZipFile(src)
    n_in = n_out = 0
    with zipfile.ZipFile(dst, 'w', zipfile.ZIP_DEFLATED) as zout:
        for info in zin.infolist():
            n_in += not info.filename.endswith('/')
            if not keep(info.filename, drop_ns):
                continue
            data = zin.read(info)
            if patch and info.filename in patch:
                data = patch[info.filename](data.decode('utf8')).encode('utf8')
            elif re.match(r'assets/[^/]+/lang/[a-z_]+\.json$', info.filename):
                try:
                    text = data.decode('utf-8-sig')
                except UnicodeDecodeError:  # Gunpowder's es_es.json is Latin-1
                    text = data.decode('cp1252')
                data = fix_lang(text).encode('utf8')
            zout.writestr(info.filename, data)
            n_out += 1
    print('%s: %d -> %d files' % (os.path.basename(dst), n_in, n_out))
    return zin


def drop_lr_tabs(text):
    # remove {"id": "lrtactical:...", ..., "icon": {...}} entries (one nested level) from the tab list
    return re.sub(r',\s*\{\s*"id"\s*:\s*"lrtactical:[a-z_]+"(?:[^{}]|\{(?:[^{}]|\{[^{}]*\})*\})*\}', '', text)


def drop_hd2(path):
    zin = zipfile.ZipFile(path)
    names = zin.namelist()
    # helldiver2 resources referenced from the kept namespaces
    used = set()
    for n in names:
        if n.endswith(('.json', '.lua')) and n.split('/')[1:2] != ['helldiver2']:
            used |= set(re.findall(r'helldiver2:([\w/.-]+)', zin.read(n).decode('utf-8', 'replace')))
    keep_prefix = tuple(sorted({'assets/helldiver2/%s/%s' % (d, u.split('/')[0]) for u in used if u != '.'
                                for d in ('animations', 'tacz_sounds')}))
    out, dropped = {}, 0
    for info in zin.infolist():
        n = info.filename
        if n.startswith(('assets/helldiver2/', 'data/helldiver2/')) and not n.startswith(keep_prefix):
            dropped += 1
            continue
        data = zin.read(info)
        if re.match(r'data/tacz/tacz_tags/attachments/.+\.json$', n):
            d = json.loads(strip_comments(data.decode('utf-8-sig')))
            if isinstance(d, list):
                d = [x for x in d if not str(x).startswith('helldiver2:')]
                data = json.dumps(d, indent=1).encode('utf8')
        out[n] = data
    zin.close()
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as zout:
        for n, data in out.items():
            zout.writestr(n, data)
    print('%s: dropped %d helldiver2 files, kept %s' % (os.path.basename(path), dropped, keep_prefix))


if sys.argv[1:2] == ['--drop-hd2']:
    drop_hd2('tacz/helldivers_eof_liberty_day_fabric.zip')
    sys.exit()
antiques, gunpowder, helldivers = sys.argv[1:4]
os.makedirs('tacz', exist_ok=True)
clean(antiques, 'tacz/antiques_gunpack_v0.2.3.1_fix.zip')
clean(gunpowder, 'tacz/GunpowderRevolution_gunpack_v1.5.4hf1.zip')
term = 'data/zeta/data/blocks/terminal_data.json'
hd = clean(helldivers, 'tacz/helldivers_eof_liberty_day_fabric.zip', drop_ns=('zeta_g',), patch={term: drop_lr_tabs})
json.loads(strip_comments(drop_lr_tabs(hd.read(term).decode('utf8'))))  # still valid json
drop_hd2('tacz/helldivers_eof_liberty_day_fabric.zip')
