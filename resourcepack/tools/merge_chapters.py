# merge_chapters.py (run from minecraft/ after the chapter generators, before quests.py and build.py):
# folds our small generated chapters into themed chapters to cut the chapter list noise (2026-11-25).
# Each source chapter becomes a section of the target, stacked top to bottom without overlaps; quest ids are kept,
# so progress and cross-chapter dependencies survive. Sources are cached in ru_translation_tools/merge_cache, so
# rerunning any single generator (which recreates its source chapter) and then this script rebuilds the targets.
# Original pack chapters are never merged or dropped.
import glob, json, os, re, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import quest_lib

QDIR = 'config/ftbquests/quests/chapters'
CACHE = 'ru_translation_tools/merge_cache'
TUT, ADV, LIFE, TECH, MAGIC = '5EA21B61C2E147CB', '3E586F2160161EEA', '170A3A84B9870F64', '49D52BD6447C5CC0', '244F516C4853FD2F'
GAP = 3.0
# target: (title en, title ru, icon or None = first source's, group, order, sources)
MERGE = {
    'pm_kitchen': ('Kitchen and Drinks', 'Кухня и напитки', None, LIFE, 1, ['farmers_kitchen', 'tea_time', 'brewery', 'vineyard']),
    'pm_create_addons': ('Create: Add-ons', 'Create: дополнения', None, TECH, 7, ['create_addons', 'create_new_age', 'cq_create']),
    'pm_living_world': ('Living World', 'Живой мир', None, ADV, 6, ['living_world', 'friends_of_the_wild', 'night_sky', 'rest_and_leisure', 'cq_creatures']),
    'pm_bestiary': ('Bestiary', 'Бестиарий', None, ADV, 8, ['bestiary', 'cq_monsters']),
    'pm_tools': ('Tools and Tricks', 'Инструменты и приёмы', None, TUT, 13, ['tools_tricks', 'builders_corner', 'mod_links', 'cq_tools']),
    'pm_atlas': ('Atlas and Notes', 'Атлас и записки', None, ADV, 9, ['world_atlas', 'cq_worlds', 'survivor_notes', 'vaaz_notes']),
    'pm_gear': ('Gear and Mastery', 'Снаряжение и мастерство', None, TUT, 9, ['advanced_netherite', 'armor_trims', 'monk', 'cq_gear']),
    'pm_mounts': ('Mounts and Vehicles', 'Скакуны и транспорт', None, ADV, 7, ['mythic_mounts', 'sky_and_sea']),
    'pm_arcane': ('Arcane Arts', 'Тайные искусства', None, MAGIC, 5, ['cq_magic']),
}
# Original chapters are never touched: some of them (e.g. the empty "Mastering Fate", dmastering_fatew) are filled
# automatically as the player progresses (noted 2026-11-25), so an empty original chapter is NOT dead weight.
DROP_IF_EMPTY = []


# --- minimal SNBT (FTB Quests style: newline/comma separated, unquoted keys, raw scalars kept verbatim)
class Raw(str):
    pass


TOK = re.compile(r'\s*(?:(?P<s>"(?:[^"\\]|\\.)*")|(?P<p>[{}\[\]:;,])|(?P<w>[^\s{}\[\]:;,"]+))')


def tokens(t):
    pos = 0
    while True:
        m = TOK.match(t, pos)
        if not m or m.end() == pos:
            if t[pos:].strip():
                raise ValueError('bad snbt at %d: %r' % (pos, t[pos:pos + 40]))
            return
        pos = m.end()
        if m.group('s'):
            yield ('s', json.loads(m.group('s').replace('\\\'', '\'')))
        elif m.group('p'):
            yield ('p', m.group('p'))
        else:
            yield ('w', m.group('w'))


def parse(t):
    toks = list(tokens(t))
    i = 0

    def val():
        nonlocal i
        k, v = toks[i]
        i += 1
        if k == 's':
            return v
        if k == 'w':
            return Raw(v)
        if v == '{':
            d = {}
            while True:
                if toks[i] == ('p', ','):
                    i += 1
                    continue
                if toks[i] == ('p', '}'):
                    i += 1
                    return d
                key = toks[i][1]
                i += 1
                assert toks[i] == ('p', ':'), toks[i]
                i += 1
                d[key] = val()
        if v == '[':
            out = []
            if i + 1 < len(toks) and toks[i][0] == 'w' and toks[i + 1] == ('p', ';'):  # typed array [I; 1, 2]
                out.append(Raw(toks[i][1] + ';'))
                i += 2
            while True:
                if toks[i] == ('p', ','):
                    i += 1
                    continue
                if toks[i] == ('p', ']'):
                    i += 1
                    return out
                out.append(val())
        raise ValueError('unexpected %r' % (v,))
    return val()


def ser(v, ind=0):
    tab = '\t' * ind
    if isinstance(v, dict):
        key = lambda k: k if re.fullmatch(r'[A-Za-z0-9_.+-]+', k) else json.dumps(k)
        return '{\n' + ''.join('%s\t%s: %s\n' % (tab, key(k), ser(v[k], ind + 1)) for k in v) + tab + '}'
    if isinstance(v, list):
        if not v:
            return '[ ]'
        if isinstance(v[0], Raw) and v[0].endswith(';'):
            return '[' + v[0] + ' ' + ', '.join(v[1:]) + ']'
        if all(isinstance(x, str) and not isinstance(x, Raw) for x in v):
            return '[' + ' '.join(json.dumps(x, ensure_ascii=False) for x in v) + ']' if len(v) == 1 else \
                '[\n' + ''.join(tab + '\t' + json.dumps(x, ensure_ascii=False) + '\n' for x in v) + tab + ']'
        return '[\n' + ''.join(tab + '\t' + ser(x, ind + 1) + '\n' for x in v) + tab + ']'
    if isinstance(v, Raw):
        return str(v)
    if isinstance(v, float):
        return repr(v) + 'd'
    if isinstance(v, int):
        return str(v)
    return json.dumps(v, ensure_ascii=False)


def num(v, default=0.0):
    if v is None:
        return default
    return float(re.sub(r'[dfbsL]$', '', str(v)))


def bbox(ch):
    xs = []
    for q in ch.get('quests', []):
        s = num(q.get('size'), 1.0) / 2
        xs.append((num(q.get('x')) - s, num(q.get('y')) - s, num(q.get('x')) + s, num(q.get('y')) + s))
    for im in ch.get('images', []):
        w, h = num(im.get('width'), 1.0) / 2, num(im.get('height'), 1.0) / 2
        xs.append((num(im.get('x')) - w, num(im.get('y')) - h, num(im.get('x')) + w, num(im.get('y')) + h))
    for ql in ch.get('quest_links', []):
        xs.append((num(ql.get('x')) - .5, num(ql.get('y')) - .5, num(ql.get('x')) + .5, num(ql.get('y')) + .5))
    if not xs:
        return 0, 0, 0, 0
    return min(a[0] for a in xs), min(a[1] for a in xs), max(a[2] for a in xs), max(a[3] for a in xs)


def shift(lst, dx, dy):
    for o in lst:
        o['x'] = round(num(o.get('x')) + dx, 3)
        o['y'] = round(num(o.get('y')) + dy, 3)


def source(name):
    fresh, cached = os.path.join(QDIR, name + '.snbt'), os.path.join(CACHE, name + '.snbt')
    if os.path.exists(fresh):
        shutil.copyfile(fresh, cached)
        return parse(open(fresh, encoding='utf-8').read()), fresh
    if os.path.exists(cached):
        return parse(open(cached, encoding='utf-8').read()), None
    return None, None


def main():
    os.makedirs(CACHE, exist_ok=True)
    cl = {}
    for target, (en, ru, icon, group, order, sources) in MERGE.items():
        quests, images, links, used, fresh_files, first = [], [], [], [], [], None
        cursor = 0.0
        for src in sources:
            ch, fresh = source(src)
            if ch is None:
                print('  %s: source %s missing' % (target, src))
                continue
            first = first or ch
            x0, y0, x1, y1 = bbox(ch)
            dx, dy = -(x0 + x1) / 2, cursor - y0
            shift(ch.get('quests', []), dx, dy)
            shift(ch.get('images', []), dx, dy)
            shift(ch.get('quest_links', []), dx, dy)
            quests += ch.get('quests', [])
            images += ch.get('images', [])
            links += ch.get('quest_links', [])
            cursor = y1 + dy + GAP
            used.append(src)
            if fresh:
                fresh_files.append(fresh)
        if not first:
            continue
        out = {'default_hide_dependency_lines': False, 'default_quest_shape': '', 'filename': target, 'group': group,
               'icon': icon or first.get('icon'), 'id': quest_lib.nid('chapter.' + target), 'images': images, 'order_index': order,
               'quest_links': links, 'quests': quests, 'title': en}
        if first.get('autofocus_id'):
            out['autofocus_id'] = first['autofocus_id']
        open(os.path.join(QDIR, target + '.snbt'), 'w', encoding='utf-8', newline='\n').write(ser(out) + '\n')
        for f in fresh_files:
            os.remove(f)
        cl[quest_lib.sect(en)] = quest_lib.sect(ru)
        print('%-18s %3d quests from %s' % (target, len(quests), ', '.join(used)))
    for name in DROP_IF_EMPTY:
        f = os.path.join(QDIR, name + '.snbt')
        if os.path.exists(f) and not parse(open(f, encoding='utf-8').read()).get('quests'):
            shutil.copyfile(f, os.path.join(CACHE, name + '.dropped.snbt'))
            os.remove(f)
            print('dropped empty chapter', name)
    json.dump(quest_lib.ids, open(quest_lib.IDS, 'w', encoding='utf8'), indent=1)
    json.dump(cl, open('ru_translation_tools/cl_quests_merge.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


main()
