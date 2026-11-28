# lore_books.py: Russian lore books (structure books + loot-table books) from lore_books_ru.json
#   python lore_books.py                         -> config/paxi/datapacks/Prominence_RU_books.zip
#   python lore_books.py --world "saves/<world>"  -> dry run: English copies already placed in that world
#   python lore_books.py --world "saves/<world>" --apply   (GAME CLOSED; touched files are backed up first)
# Translation entry: {"title", "author", "pages": [str | raw-JSON str | null(keep original)] | null, "keep_layout", "replace": {en: ru}}
import sys, os, io, re, json, gzip, zipfile, hashlib, glob, shutil, time
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)); MC = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import nbtio, mcfont
from nbtio import STRING, LIST, COMPOUND
from snbt import lenient_json_loads, parse_snbt, dump_snbt, comp_text

TR = json.load(open(os.path.join(HERE, 'lore_books_ru.json'), encoding='utf-8'))
PAXI = os.path.join(MC, 'config', 'paxi', 'datapacks')
OUT = os.path.join(PAXI, 'Prominence_RU_books.zip')
BACKUP = os.environ.get('PROMINENCE_BACKUP', 'backup_lore_books')  # where --apply copies touched world files
LORE_EN, LORE_RU = 'Found in the ancient Stronghold', '"Найдено в древней крепости"'
SPECIAL_LOOT = {'data/spellbladenext/loot_tables/entities/magister.json': 'spellbladenext:magister'}
WRITABLE = 'minecraft:writable_book'


def md5id(texts, title):
    return hashlib.md5(('\x00'.join(texts) + '\x01' + (title or '')).encode('utf-8')).hexdigest()[:12]


def plain(page):
    s = page.strip()
    if s[:1] in '{["':
        for loader in (json.loads, lenient_json_loads):
            try: return comp_text(loader(page))
            except Exception: pass
    return page


def norm_key(pages, title):
    return md5id([plain(p) for p in pages], title)


def rep_comp(j, rep):
    if isinstance(j, str):
        for a, b in rep.items(): j = j.replace(a, b)
        return j
    if isinstance(j, list): return [rep_comp(x, rep) for x in j]
    if isinstance(j, dict): return {k: (rep_comp(v, rep) if k in ('text', 'extra') else v) for k, v in j.items()}
    return j


def legacy_flat(j, bold=False):
    """JSON text component -> legacy string with per-component reset (for width estimates)"""
    if isinstance(j, list):
        if not j: return ''
        fb = j[0].get('bold', bold) if isinstance(j[0], dict) else bold
        return legacy_flat(j[0], bold) + ''.join(legacy_flat(x, fb) for x in j[1:])
    if isinstance(j, dict):
        b = j.get('bold', bold)
        t = '{%s}' % j['translate'] if 'translate' in j else str(j.get('text', ''))
        return '§r' + ('§l' if b else '') + t + ''.join(legacy_flat(x, b) for x in j.get('extra', []))
    return '§r' + ('§l' if bold else '') + str(j)


def _is_json(p):
    try: return isinstance(json.loads(p), (dict, list))
    except ValueError: return False


class Stats:
    def __init__(self): self.split = 0; self.warn = []; self.rep_hits = {}


def build_pages(orig, entry, json_mode, comp_level, tid, st):
    """orig: original page strings; returns new page strings"""
    rep = entry.get('replace') or {}

    def keep(raw):
        if comp_level:  # loot pages: lenient JSON components -> compact valid JSON, replacements inside text only
            j = lenient_json_loads(raw)
            for a in rep: st.rep_hits[(tid, a)] = st.rep_hits.get((tid, a), 0) + json.dumps(j, ensure_ascii=False).count(a)
            return json.dumps(rep_comp(j, rep), ensure_ascii=False)
        for a, b in rep.items():
            st.rep_hits[(tid, a)] = st.rep_hits.get((tid, a), 0) + raw.count(a); raw = raw.replace(a, b)
        return raw

    tp = entry.get('pages')
    if tp is None: return [keep(p) for p in orig]
    out = []
    for i, p in enumerate(tp):
        if p is None:
            if i < len(orig): out.append(keep(orig[i]))
            continue
        if p[:1] in '{[' and _is_json(p):
            if not json_mode: st.warn.append('%s: JSON page in a writable book' % tid)
            if mcfont.line_count(legacy_flat(json.loads(p))) > mcfont.PAGE_LINES: st.warn.append('%s[%d]: raw JSON page may overflow' % (tid, i))
            out.append(p); continue
        chunks = [p] if entry.get('keep_layout') else mcfont.paginate(p)
        if len(chunks) > 1: st.split += len(chunks) - 1
        for c in chunks:
            if mcfont.line_count(c) > mcfont.PAGE_LINES: st.warn.append('%s[%d]: keep_layout page overflows' % (tid, i))
            out.append(json.dumps({'text': c}, ensure_ascii=False) if json_mode else c)
    return out


def set_key(comp, key, tv):
    for i, (n, _) in enumerate(comp):
        if n == key: comp[i] = (key, tv); return
    comp.append((key, tv))


# ---------------------------------------------------------------- structure books (NBT item tags)
def iter_book_items(tv, cb):
    t, v = tv
    if t == COMPOUND:
        tag, iid = nbtio.cget(v, 'tag'), nbtio.cget(v, 'id')
        if tag and tag[0] == COMPOUND and iid and iid[0] == STRING:
            pg = nbtio.cget(tag[1], 'pages')
            if pg and pg[0] == LIST and (pg[1][0] == STRING or not pg[1][1]):
                cb(v, tag[1], iid[1])
        for _, ctv in v: iter_book_items(ctv, cb)
    elif t == LIST and v[0] in (COMPOUND, LIST):
        for it in v[1]: iter_book_items((v[0], it), cb)


def tag_pages_title(tag):
    pages = list(nbtio.cget(tag, 'pages')[1][1])
    t = nbtio.cget(tag, 'title'); a = nbtio.cget(tag, 'author')
    return pages, (t[1] if t and t[0] == STRING else None), (a[1] if a and a[0] == STRING else None)


def translate_item(tag, item_id, entry, tid, st, comp_level=False):
    pages, title, author = tag_pages_title(tag)
    json_mode = item_id != WRITABLE
    new = build_pages(pages, entry, json_mode, comp_level, tid, st)
    set_key(tag, 'pages', (LIST, (STRING, new)))
    if entry.get('title') and title is not None:
        if len(entry['title']) > 32: st.warn.append('%s: title > 32 chars' % tid)
        set_key(tag, 'title', (STRING, entry['title']))
    if entry.get('author') and author is not None: set_key(tag, 'author', (STRING, entry['author']))
    return new


def sources():
    """(label, ZipFile) in priority order low -> high: mod jars (+ nested), then paxi datapacks (alphabetical)"""
    out = []
    for j in sorted(glob.glob(os.path.join(MC, 'mods', '*.jar'))):
        z = zipfile.ZipFile(j); out.append((os.path.basename(j), z))
        for n in z.namelist():
            if n.startswith('META-INF/jars/') and n.endswith('.jar'):
                try: out.append((os.path.basename(j) + '!' + n.split('/')[-1], zipfile.ZipFile(io.BytesIO(z.read(n)))))
                except zipfile.BadZipFile: pass
    for p in sorted(glob.glob(os.path.join(PAXI, '*.zip')), key=lambda s: os.path.basename(s).lower()):
        if os.path.abspath(p) != os.path.abspath(OUT): out.append(('paxi/' + os.path.basename(p), zipfile.ZipFile(p)))
    return out


def build():
    st = Stats(); outfiles = {}; built = {}; used = set(); conflicts = []
    srcs = sources()
    providers = {}
    for label, z in srcs:
        for n in z.namelist():
            if n.startswith('data/') and (n.endswith('.nbt') and '/structures/' in n or '/loot_tables/' in n and n.endswith('.json')):
                providers.setdefault(n, []).append((label, z))
    # structure files
    n_struct = 0
    for path, provs in providers.items():
        if not path.endswith('.nbt'): continue
        label, z = provs[-1]
        raw = z.read(path)
        try:
            dec = gzip.decompress(raw) if raw[:2] == b'\x1f\x8b' else raw
        except Exception:
            continue
        if b'pages' not in dec: continue
        name, tv, gz = nbtio.loads(raw)
        changed = []

        def cb(item, tag, iid):
            pages, title, author = tag_pages_title(tag)
            tid = md5id(pages, title)
            entry = TR.get(tid)
            if entry is None: return
            nk = norm_key(pages, title)
            new = translate_item(tag, iid, entry, tid, st)
            built[nk] = {'id': tid, 'pages': new, 'title': entry.get('title'), 'author': entry.get('author'), 'writable': iid == WRITABLE}
            used.add(tid); changed.append(tid)
        iter_book_items(tv, cb)
        if changed:
            outfiles[path] = nbtio.dumps(name, tv, gz=gz)
            n_struct += 1
            if len(provs) > 1: conflicts.append((path, [l for l, _ in provs]))
    # loot tables with book NBT
    n_loot = 0
    for path, provs in providers.items():
        if not path.endswith('.json'): continue
        label, z = provs[-1]
        txt = z.read(path).decode('utf-8-sig', 'replace')
        if 'pages' not in txt or 'set_nbt' not in txt: continue
        try:
            data = lenient_json_loads(txt)
        except Exception:
            continue
        hits = []

        def walk(o):
            if isinstance(o, dict):
                if str(o.get('function', '')).endswith('set_nbt') and 'pages' in str(o.get('tag', '')):
                    hits.append(o)
                for v in o.values(): walk(v)
            elif isinstance(o, list):
                for v in o: walk(v)
        walk(data)
        changed = 0
        for fn in hits:
            kv = parse_snbt(fn['tag'])[1]
            d = dict(kv)
            pages = [p[1] for p in d['pages'][1]]
            title = d.get('title', ('str', ''))[1]
            tid = SPECIAL_LOOT.get(path) or md5id([comp_text(lenient_json_loads(p)) for p in pages], title)
            entry = TR.get(tid)
            if entry is None: continue
            new = build_pages(pages, entry, True, tid not in SPECIAL_LOOT.values(), tid, st)
            out = []
            for k, v in kv:
                if k == 'pages': v = ('list', [('str', p) for p in new])
                elif k == 'title' and entry.get('title'): v = ('str', entry['title'])
                elif k == 'author' and entry.get('author'): v = ('str', entry['author'])
                elif k == 'display' and v[0] == 'compound':
                    v = ('compound', [(dk, ('list', [('str', LORE_RU if e[1] == LORE_EN else e[1]) for e in dv[1]]) if dk == 'Lore' else dv) for dk, dv in v[1]])
                out.append((k, v))
            fn['tag'] = dump_snbt(('compound', out))
            built[norm_key(pages, title)] = {'id': tid, 'pages': new, 'title': entry.get('title'), 'author': entry.get('author'), 'writable': False, 'lore': True}
            used.add(tid); changed += 1
        if changed:
            outfiles[path] = json.dumps(data, ensure_ascii=False, indent=2).encode('utf-8')
            n_loot += 1
            if len(provs) > 1: conflicts.append((path, [l for l, _ in provs]))
    # validation
    for path, b in outfiles.items():
        if path.endswith('.json'):
            d = json.loads(b.decode('utf-8'))
            def chk(o):
                if isinstance(o, dict):
                    if 'pages' in str(o.get('tag', '')):
                        kv = dict(parse_snbt(o['tag'])[1])
                        for p in kv['pages'][1]: json.loads(p[1])
                        assert len(kv['title'][1]) <= 32, path
                    for v in o.values(): chk(v)
                elif isinstance(o, list):
                    for v in o: chk(v)
            chk(d)
        else:
            nbtio.loads(b)
    with zipfile.ZipFile(OUT + '.tmp', 'w', zipfile.ZIP_DEFLATED) as zo:
        zo.writestr('pack.mcmeta', json.dumps({'pack': {'pack_format': 15, 'description': 'Prominence RU: lore books'}}, ensure_ascii=False, indent=1))
        for path in sorted(outfiles): zo.writestr(path, outfiles[path])
    os.replace(OUT + '.tmp', OUT)
    json.dump(built, open(os.path.join(HERE, 'lore_books_built.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    print('structure files %d, loot tables %d, books used %d of %d, extra pages from re-pagination %d' % (n_struct, n_loot, len(used), len(TR), st.split))
    for (tid, a), n in sorted(st.rep_hits.items()):
        if n == 0: print('  replace miss %s %r' % (tid, a))
    for w in st.warn: print('  WARN', w)
    unused = [k for k in TR if k not in used]
    if unused: print('  translations not found in current sources:', unused)
    for p, ls in conflicts: print('  CONFLICT (built from the last):', p, ls)
    if mcfont.missing: print('  glyphs missing in font:', sorted(mcfont.missing))
    print('written', OUT, os.path.getsize(OUT), 'bytes')


# ---------------------------------------------------------------- world conversion
def convert_tv(tv, built, found):
    """replace English book copies anywhere inside an NBT value; returns number of books changed"""
    n = [0]

    def cb(item, tag, iid):
        pages, title, author = tag_pages_title(tag)
        b = built.get(norm_key(pages, title))
        if not b: return
        new = b['pages'] if (iid == WRITABLE) == b['writable'] else None
        if new is None: return
        set_key(tag, 'pages', (LIST, (STRING, list(new))))
        if b.get('title') and title is not None: set_key(tag, 'title', (STRING, b['title']))
        if b.get('author') and author is not None: set_key(tag, 'author', (STRING, b['author']))
        for k in ('filtered_pages', 'filtered_title'):
            tag[:] = [(kk, vv) for kk, vv in tag if kk != k]
        if b.get('lore'):
            disp = nbtio.cget(tag, 'display')
            if disp and disp[0] == COMPOUND:
                lore = nbtio.cget(disp[1], 'Lore')
                if lore and lore[0] == LIST and lore[1][0] == STRING:
                    set_key(disp[1], 'Lore', (LIST, (STRING, [LORE_RU if s == LORE_EN else s for s in lore[1][1]])))
        found.append(b['id']); n[0] += 1
    iter_book_items(tv, cb)
    return n[0]


def world(wdir, apply):
    sys.path.insert(0, os.path.join(MC, 'prominence_patches', 'seam_blend'))
    import mark_blend
    built = json.load(open(os.path.join(HERE, 'lore_books_built.json'), encoding='utf-8'))
    wdir = os.path.join(MC, wdir) if not os.path.isabs(wdir) else wdir
    if apply and os.path.exists(os.path.join(wdir, 'session.lock')):
        try:
            with open(os.path.join(wdir, 'session.lock'), 'rb') as f:
                f.read(1)  # MC holds an exclusive lock on the whole file while the world is open
        except OSError:
            sys.exit('world is open in the game - close Minecraft first')
    t0 = time.time(); total = 0; files = 0
    for root, dirs, fs in os.walk(wdir):
        dirs[:] = [d for d in dirs if d not in ('Distant_Horizons_server_data',) and not d.startswith('backup')]
        for f in fs:
            p = os.path.join(root, f); rel = os.path.relpath(p, wdir)
            if f.endswith('.mca'):
                if os.path.getsize(p) < 8192: continue
                chunks, _ = mark_blend.read_region(p)
                nchg = 0; found = []
                for i, c in chunks.items():
                    try: raw = mark_blend.decompress(c['ct'], c['payload'])
                    except Exception: continue
                    if b'pages' not in raw: continue
                    name, tv, gz = nbtio.loads(raw)
                    if convert_tv(tv, built, found):
                        c['new_raw'] = nbtio.dumps(name, tv, gz=False); nchg += 1
                if nchg:
                    print('  %s: %d chunks, books %s' % (rel, nchg, found)); total += len(found); files += 1
                    if apply:
                        bk = os.path.join(BACKUP, rel); os.makedirs(os.path.dirname(bk), exist_ok=True)
                        if not os.path.exists(bk): shutil.copy2(p, bk)
                        mark_blend.write_region(p, chunks)
            elif f.endswith('.dat') and not f.endswith('_old.dat'):
                try:
                    b = open(p, 'rb').read()
                    dec = gzip.decompress(b) if b[:2] == b'\x1f\x8b' else b
                    if b'pages' not in dec: continue
                    name, tv, gz = nbtio.loads(b)
                except Exception:
                    continue
                found = []
                if convert_tv(tv, built, found):
                    print('  %s: books %s' % (rel, found)); total += len(found); files += 1
                    if apply:
                        bk = os.path.join(BACKUP, rel); os.makedirs(os.path.dirname(bk), exist_ok=True)
                        if not os.path.exists(bk): shutil.copy2(p, bk)
                        tmp = p + '.tmp'
                        open(tmp, 'wb').write(nbtio.dumps(name, tv, gz=gz)); os.replace(tmp, p)
    print('%s: %d books in %d files, %.0fs' % ('APPLIED' if apply else 'dry run', total, files, time.time() - t0))


if __name__ == '__main__':
    if '--world' in sys.argv:
        world(sys.argv[sys.argv.index('--world') + 1], '--apply' in sys.argv)
    else:
        build()
