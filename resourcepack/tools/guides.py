# guides.py: Russian copies of in-game guides -> ru_translation_tools/guides_out (packed by build.py)
#   python guides.py extract            -> guides_units.json (translatable paragraphs of AE2 / ExtendedAE / Things guides)
#   python guides.py show <guide> <from> <n> [--todo]   print units (tags/links replaced by ⟦n⟧ placeholders)
#   python guides.py build              -> guides_out/** (Patchouli ru_ru pages, AE2 guide overrides, Lavender ru_ru)
# Translations: guides_<guide>_ru.json {unit_id: text with the same ⟦n⟧ placeholders}; guides_patchouli_ru.json {index: text}
import sys, os, re, json, zipfile, hashlib, shutil
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)); MC = os.path.dirname(HERE)
OUT = os.path.join(HERE, 'guides_out')
MODS = os.path.join(MC, 'mods')
GUIDES = {  # guide: (jar, path regex, kind)
    'ae2': ('appliedenergistics2-fabric-15.4.12.jar', r'^assets/ae2/ae2guide/.+\.md$', 'ae2'),
    'extendedae': ('ExtendedAE-1.20-1.0.2-fabric.jar', r'^assets/extendedae/ae2guide/.+\.md$', 'ae2'),
    'things': ('things-0.3.3+1.20.jar', r'^assets/things/lavender/(entries|categories)/almanac/(?![a-z]{2}_[a-z]{2}/).+\.md$', 'lavender'),
}
PATCHOULI = {'Modern-Industrialization-1.8.6.jar': 'modern_industrialization', 'ad_astra-fabric-1.20.1-1.15.20.jar': 'ad_astra',
             'zenith_renewed-2.0.2.jar': 'zenith', 'Archon-1.1.5.jar': 'archon'}
PKEYS = {'name', 'text', 'title', 'description', 'header', 'subtitle', 'landing_text', 'link_text'}
TOK = re.compile(r'\]\(([^)]*)\)|<!--.*?-->|<[^<>]+>|`[^`]+`|\{[^{}\s]*\}|&[a-z]+;|https?://\S+')
# a line that starts with one of these is still prose; any other tag line (incl. every closing tag such as
# </BoxAnnotation>) is an MDX block boundary and must stay on its own line, or AE2's page compiler throws
INLINE_TAG = re.compile(r'^<(ItemLink|Color|a |a>|kbd|b>|i>|br|sub|sup|span|PlayerName|KeyBind)')
BLOCK_START = re.compile(r'^(#|[-*+] |\d+[.)] |>|\||;;;;;|<\||```)')
YAML_SPECIAL = re.compile(r'[:#\'"\[\]{}&*!|>%@`]')


def uid(s): return hashlib.md5(s.encode('utf-8')).hexdigest()[:10]


def mask(line):
    """line -> (text with ⟦n⟧ placeholders, tokens)"""
    toks = []

    def rep(m):
        if m.group(1) is not None:  # keep '](' ... ')' but mask the target
            toks.append(m.group(1)); return '](⟦%d⟧)' % (len(toks) - 1)
        toks.append(m.group(0)); return '⟦%d⟧' % (len(toks) - 1)
    return TOK.sub(rep, line), toks


def unmask(text, toks):
    for i, t in enumerate(toks):
        ph = '⟦%d⟧' % i
        if text.count(ph) != 1: raise ValueError('placeholder %s x%d' % (ph, text.count(ph)))
        text = text.replace(ph, t)
    if '⟦' in text: raise ValueError('extra placeholder')
    return text


def translatable(masked):
    return bool(re.search(r'[A-Za-z]{2}', re.sub(r'⟦\d+⟧', '', masked)))


def is_prose(raw):
    st = raw.strip()
    if not st or BLOCK_START.match(st): return False
    if st.startswith('<') and not INLINE_TAG.match(st): return False
    return True


def md_units(text, kind):
    """yield (first_line, end_line, prefix, payload, suffix, type); hard-wrapped paragraph lines are joined"""
    lines = text.split('\n')
    i, n = 0, len(lines)
    if kind == 'ae2' and lines and lines[0].strip() == '---':  # YAML front matter: navigation title
        i = 1
        while i < n and lines[i].strip() != '---':
            m = re.match(r'^(\s+title:\s*)(.+?)(\s*)$', lines[i])
            if m: yield i, i + 1, m.group(1), m.group(2).strip('"\''), m.group(3), 'yaml'
            i += 1
        i += 1
    elif kind == 'lavender' and lines and lines[0].startswith('```json'):
        i = 1
        while i < n and not lines[i].startswith('```'):
            m = re.match(r'^(\s*"(?:title|description)"\s*:\s*")(.*)(",?\s*)$', lines[i])
            if m: yield i, i + 1, m.group(1), json.loads('"%s"' % m.group(2)), m.group(3), 'json'
            i += 1
        i += 1
    fence = False
    while i < n:
        ln = lines[i]
        if ln.lstrip().startswith('```'): fence = not fence; i += 1; continue
        if fence: i += 1; continue
        j = i + 1
        if is_prose(ln) or re.match(r'^\s*([-*+]|\d+[.)])\s', ln):  # paragraphs and list items absorb wrapped lines
            while j < n and is_prose(lines[j]): j += 1
        indent = re.match(r'^\s*', ln).group(0)
        payload = ' '.join(l.strip() for l in lines[i:j]) if j - i > 1 else ln[len(indent):]
        masked, toks = mask(payload)
        if translatable(masked) and not re.match(r'^\s*\|?\s*:?-{3,}', ln):
            yield i, j, indent, payload, '', 'md'
        i = j


def guide_files(g):
    jar, rx, kind = GUIDES[g]
    z = zipfile.ZipFile(os.path.join(MODS, jar))
    for n in sorted(z.namelist()):
        if re.match(rx, n): yield z, n, kind


def unit_key(payload, typ):
    masked, toks = mask(payload) if typ == 'md' else (payload, [])
    return masked, toks


def extract():
    allu = {}
    for g in GUIDES:
        units = {}
        for z, n, kind in guide_files(g):
            for li, lj, pre, payload, suf, typ in md_units(z.read(n).decode('utf-8-sig'), kind):
                masked, toks = unit_key(payload, typ)
                k = uid(masked)
                u = units.setdefault(k, {'id': k, 'en': masked, 'files': []})
                u['files'].append(n.split('/')[-1])
        allu[g] = list(units.values())
        print(g, 'units', len(units), 'chars', sum(len(u['en']) for u in units.values()))
    json.dump(allu, open(os.path.join(HERE, 'guides_units.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)


def load_tr(g):
    import glob
    T = {}
    for p in sorted(glob.glob(os.path.join(HERE, 'guides_%s_ru*.json' % g))):
        T.update(json.load(open(p, encoding='utf-8')))
    return T


def show(g, start, cnt, todo):
    U = json.load(open(os.path.join(HERE, 'guides_units.json'), encoding='utf-8'))[g]
    T = load_tr(g)
    sel = [u for u in U if not (todo and u['id'] in T)]
    print('%s: %d units, %d translated, showing %d..%d of %d' % (g, len(U), len(T), start, start + cnt, len(sel)))
    for u in sel[start:start + cnt]:
        print('%s\t%s' % (u['id'], u['en']))


def build_md(text, kind, T, stats, fname):
    lines = text.split('\n'); drop = set()
    for li, lj, pre, payload, suf, typ in list(md_units(text, kind)):
        masked, toks = unit_key(payload, typ)
        ru = T.get(uid(masked))
        if ru is None: stats['missing'] += 1; continue
        try:
            val = unmask(ru, toks)
        except ValueError as e:
            stats['bad'].append('%s: %s | %s' % (fname, e, ru[:80])); continue
        if typ == 'yaml':
            if YAML_SPECIAL.search(val): val = json.dumps(val, ensure_ascii=False)
        elif typ == 'json':
            val = json.dumps(val, ensure_ascii=False)[1:-1]
        lines[li] = pre + val + suf
        drop.update(range(li + 1, lj))
        stats['done'] += 1
    return '\n'.join(l for k, l in enumerate(lines) if k not in drop)


def build():
    if os.path.isdir(OUT): shutil.rmtree(OUT)
    # Patchouli: missing ru_ru pages
    en_list = json.load(open(os.path.join(HERE, 'guides_patchouli_en.json'), encoding='utf-8'))
    ptr = {en_list[int(k)]: v for k, v in json.load(open(os.path.join(HERE, 'guides_patchouli_ru.json'), encoding='utf-8')).items()}
    pc = 0
    for j, ns in PATCHOULI.items():
        z = zipfile.ZipFile(os.path.join(MODS, j)); names = set(z.namelist())
        for n in sorted(names):
            if re.match(r'assets/%s/patchouli_books/[^/]+/en_us/.+\.json$' % ns, n) and n.replace('/en_us/', '/ru_ru/') not in names:
                def walk(o, k=None):
                    if isinstance(o, dict): return {kk: walk(v, kk) for kk, v in o.items()}
                    if isinstance(o, list): return [walk(v, k) for v in o]
                    if isinstance(o, str) and k in PKEYS: return ptr.get(o, o)
                    return o
                d = walk(json.loads(z.read(n).decode('utf-8-sig')))
                p = os.path.join(OUT, *n.replace('/en_us/', '/ru_ru/').split('/'))
                os.makedirs(os.path.dirname(p), exist_ok=True)
                json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=2); pc += 1
    print('patchouli pages', pc)
    # Markdown guides
    for g in GUIDES:
        T = load_tr(g)
        if not T: print(g, 'no translations yet'); continue
        stats = {'done': 0, 'missing': 0, 'bad': []}; files = 0
        for z, n, kind in guide_files(g):
            text = z.read(n).decode('utf-8-sig')
            new = build_md(text, kind, T, stats, n.split('/')[-1])
            if new == text: continue
            if kind == 'lavender':  # assets/things/lavender/entries/almanac/x.md -> .../almanac/ru_ru/x.md
                parts = n.split('/'); out = parts[:5] + ['ru_ru'] + parts[5:]
            else:
                out = n.split('/')
            p = os.path.join(OUT, *out); os.makedirs(os.path.dirname(p), exist_ok=True)
            open(p, 'w', encoding='utf-8', newline='\n').write(new); files += 1
        print('%s: files %d, units translated %d, untranslated %d, bad %d' % (g, files, stats['done'], stats['missing'], len(stats['bad'])))
        for b in stats['bad'][:20]: print('   BAD', b)
    # pages written from scratch (mods without a guide of their own, e.g. AE2 Things 2026-11-25): guides_extra/** as is
    extra = os.path.join(HERE, 'guides_extra')
    if os.path.isdir(extra):
        shutil.copytree(extra, OUT, dirs_exist_ok=True)
        print('extra pages', sum(len(f) for _, _, f in os.walk(extra)))


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'extract': extract()
    elif cmd == 'show': show(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), '--todo' in sys.argv)
    elif cmd == 'build': build()
