# Helpers shared by the quest chapter generators (new_quests.py, craft_quests.py): stable quest ids,
# English->Russian pairs, SNBT serialization. Run the generators from minecraft/.
import json, os, random, re, glob, math, collections

QDIR = 'config/ftbquests/quests'
TOOLS = 'ru_translation_tools'
IDS = os.path.join(TOOLS, 'new_quests_ids.json')
ids = json.load(open(IDS, encoding='utf8')) if os.path.exists(IDS) else {}
taken = set(re.findall(r'id: "([0-9A-F]{16})"', ''.join(open(f, encoding='utf8').read() for f in glob.glob(QDIR + '/**/*.snbt', recursive=True))))
taken |= set(ids.values())
# FTB Quests parses dependency and group ids as signed hex: an id with the top bit set (8..F first) is
# silently dropped there, so only ids below 8000000000000000 are valid. Re-issue any old ones.
for _k in [k for k, v in ids.items() if v[0] in '89ABCDEF']:
    del ids[_k]
cl = {}
PB = '{@pagebreak}'
READ = ('&8[Click to read more]', '&8[Нажмите, чтобы прочитать]')
INFO = {'Count': 1, 'id': 'ftbquests:custom_icon', 'tag': {'Icon': 'ftblibrary:icons/info_gray'}}


def nid(name):
    if name not in ids:
        while True:
            v = '%016X' % random.getrandbits(63)
            if v not in taken and v[0] != '0':
                break
        taken.add(v)
        ids[name] = v
    return ids[name]


def sect(s):
    # quests.py stores the lang value with & colour codes turned into §, so key the pair the same way
    return re.sub(r'&([0-9a-fk-orA-FK-OR])', r'§\1', s)


def t(en, ru):
    cl[sect(en)] = sect(ru)
    return en


def s(v):
    return '"' + v.replace('\\', '\\\\').replace('"', '\\"') + '"'


def ser(v, ind):
    tab = '\t' * ind
    if isinstance(v, dict):
        key = lambda k: k if re.fullmatch(r'[A-Za-z0-9_.+-]+', k) else s(k)  # SNBT: keys like patchouli:book need quotes
        return '{\n' + ''.join('%s\t%s: %s\n' % (tab, key(k), ser(v[k], ind + 1)) for k in sorted(v)) + tab + '}'
    if isinstance(v, list):
        if not v:
            return '[ ]'
        if all(isinstance(x, str) for x in v):
            return '[' + ' '.join(s(x) for x in v) + ']' if len(v) == 1 else '[\n' + ''.join(tab + '\t' + s(x) + '\n' for x in v) + tab + ']'
        return '[\n' + ''.join(tab + '\t' + ser(x, ind + 1) + '\n' for x in v) + tab + ']'
    if isinstance(v, bool):
        return 'true' if v else 'false'
    if isinstance(v, float):
        return repr(v) + 'd'
    if isinstance(v, int):
        return str(v)
    return s(v)


def item(i, count=1):
    d = {'type': 'item', 'item': i}
    if count > 1:
        d['count'] = count
    return d


def anyof(*items):
    return {'type': 'item', 'item': {'Count': 1, 'id': 'itemfilters:or', 'tag': {'items': [{'Count': '1b', 'id': x} for x in items]}}}


def check(en, ru):
    return {'type': 'checkmark', 'title': t(en, ru)}


def kill(entity, en, ru, n=1):
    return {'type': 'kill', 'entity': entity, 'value': n, 'title': t(en, ru)}


def quest(key, x, y, tasks, rewards, title=None, desc=(), deps=(), icon=None, subtitle=None, shape=None, size=None):
    q = {'id': nid(key), 'x': float(x), 'y': float(y)}
    q['tasks'] = [dict(tk, id=nid('%s.t%d' % (key, n))) for n, tk in enumerate(tasks)]
    rw = []
    for n, r in enumerate(rewards):
        r = {'type': 'xp', 'xp': r} if isinstance(r, int) else {'type': 'item', 'item': r[0], 'count': r[1]} if r[1] > 1 else {'type': 'item', 'item': r[0]}
        rw.append(dict(r, id=nid('%s.r%d' % (key, n))))
    if rw:
        q['rewards'] = rw
    if title:
        q['title'] = t(*title)
    if subtitle:
        q['subtitle'] = t(*subtitle)
    if desc:
        # paragraphs are separated by a blank line; PB starts a new page
        out = []
        for d in desc:
            if d == PB:
                out.append(PB)
                continue
            if out and out[-1] != PB:
                out.append('')
            # \n inside a paragraph becomes consecutive description lines (a lang value can't hold a line break)
            en, ru = d[0].split('\n'), d[1].split('\n')
            assert len(en) == len(ru), d
            out += [t(e, r) for e, r in zip(en, ru)]
        q['description'] = out
    if deps:
        q['dependencies'] = [d if re.fullmatch('[0-9A-F]{16}', d) else nid(d) for d in deps]
    if icon:
        q['icon'] = icon
    if shape:
        q['shape'] = shape
    if size:
        q['size'] = float(size)
    # layout hints, stripped before saving: the first in-chapter dependency is the parent in the quest tree
    q['_key'] = key
    q['_parent'] = next((d for d in deps if not re.fullmatch('[0-9A-F]{16}', d)), None)
    return q


def Q(key, tasks, rewards, **kw):
    """A quest positioned later by the chapter layout."""
    return quest(key, 0, 0, tasks, rewards, **kw)


def info(key, title, desc, deps, rewards=(25,), subtitle=None):
    """A reading node ("i" icon, Continue checkmark) in the style of the Prominence tutorials."""
    return quest(key, 0, 0, [check('Continue', 'Продолжить')], list(rewards), title=title, desc=desc, deps=deps, icon=INFO,
                 subtitle=subtitle or READ, shape='circle')


def image(path, x, y, w, h=None, rotation=0.0):
    return {'image': path, 'x': float(x), 'y': float(y), 'width': float(w), 'height': float(h if h is not None else w), 'rotation': float(rotation)}


def radial(quests, r1=3.0, d=1.55, gap=1.3, max_span=200.0):
    """Hub-and-fan layout in the style of the Prominence chapters: the root in the middle, section hubs on a ring
    around it, every quest's children fanned out around the direction it points to (a single child continues the
    line, many children form a half-ring). The hub ring grows until no two quests overlap. Sets x, y, size,
    shape and hide_until_deps_visible."""
    by = {q['_key']: q for q in quests}
    root = quests[0]['_key']
    kids = collections.defaultdict(list)
    for q in quests[1:]:
        kids[q['_parent']].append(q['_key'])
    weight = {}

    def w(k):
        weight[k] = 1 + sum(w(c) for c in kids[k])
        return weight[k]
    w(root)
    depth = {root: 0}
    for q in quests[1:]:
        depth[q['_key']] = depth[q['_parent']] + 1
    for q in quests:
        k = q['_key']
        if depth[k] == 0:
            q.setdefault('shape', 'hexagon')
            q['size'] = 2.0
        elif depth[k] == 1:
            q['size'] = 1.4
            q['shape'] = 'diamond' if q.get('icon') == INFO else q.get('shape', 'diamond')
        else:
            q.setdefault('size', 0.85 if q.get('icon') == INFO else 1.0)
            q['hide_until_deps_visible'] = True

    def fan(k, x, y, theta):
        cs = kids[k]
        m = len(cs)
        if not m:
            return
        dist, step = d, 0.0
        if m > 1:
            step = math.degrees(2 * math.asin(min(1.0, gap / (2 * d))))
            if step * (m - 1) > max_span:
                step = max_span / (m - 1)
                dist = gap / (2 * math.sin(math.radians(step / 2)))
        for n, c in enumerate(cs):
            phi = theta + step * ((m - 1) / 2 - n)
            dd = dist + (0.25 if by[c]['size'] > 1 else 0)
            cx, cy = x + dd * math.cos(math.radians(phi)), y - dd * math.sin(math.radians(phi))
            by[c]['x'], by[c]['y'] = round(cx, 2), round(cy, 2)
            fan(c, cx, cy, phi)

    def overlaps():
        bad = []
        for i, a in enumerate(quests):
            for b in quests[i + 1:]:
                dist = math.hypot(a['x'] - b['x'], a['y'] - b['y'])
                if dist < (a['size'] + b['size']) / 2 + 0.15:
                    bad.append((a['_key'], b['_key'], round(dist, 2)))
        return bad
    hubs = kids[root]
    # hubs get angular room by (the square root of) subtree size, so big sections get more room without
    # crowding the small ones; the first hub is centred at the top, the rest follow clockwise
    room = {h: math.sqrt(weight[h]) for h in hubs}
    total = sum(room.values()) or 1
    for attempt in range(40):
        by[root]['x'], by[root]['y'] = 0.0, 0.0
        cur = 90 + 180 * room[hubs[0]] / total if hubs else 90
        for h in hubs:
            part = 360 * room[h] / total
            ang = cur - part / 2
            cur -= part
            hx, hy = r1 * math.cos(math.radians(ang)), -r1 * math.sin(math.radians(ang))
            by[h]['x'], by[h]['y'] = round(hx, 2), round(hy, 2)
            fan(h, hx, hy, ang)
        bad = overlaps()
        if not bad:
            break
        r1 += 0.35
    return bad


def chapter(fname, group, order, icon, title, quests, images=(), deco=(), layout=None):
    if layout:
        bad = radial(quests, **layout)
        if bad:
            print('overlap in', fname, bad)
    for q in quests:
        if 'subtitle' not in q and q.get('description'):
            q['subtitle'] = t(*READ)
        q.pop('_key', None)
        q.pop('_parent', None)
    images = list(images)
    if deco:
        # decorative item pictures in free spots around the layout: corners first, then edge midpoints
        xs, ys = [q['x'] for q in quests], [q['y'] for q in quests]
        x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
        spots = [(x0, y0), (x1, y1), (x1, y0), (x0, y1), ((x0 + x1) / 2, y0 - 1), ((x0 + x1) / 2, y1 + 1), (x0 - 1, (y0 + y1) / 2), (x1 + 1, (y0 + y1) / 2)]
        for path, size in deco:
            for sx, sy in spots:
                if all(math.hypot(q['x'] - sx, q['y'] - sy) > size / 2 + q['size'] / 2 + 0.4 for q in quests) and \
                        all(math.hypot(i['x'] - sx, i['y'] - sy) > (size + i['width']) / 2 for i in images):
                    images.append(image(path, round(sx, 2), round(sy, 2), size))
                    break
    c = {'id': nid(fname), 'filename': fname, 'group': group, 'order_index': order, 'icon': icon,
         'title': t(*title), 'autofocus_id': quests[0]['id'], 'default_hide_dependency_lines': False,
         'default_quest_shape': '', 'images': images, 'quest_links': [], 'quests': quests}
    # serialize with the special 'Count: 1b' byte values unquoted
    txt = ser(c, 0).replace('Count: "1b"', 'Count: 1b')
    open(os.path.join(QDIR, 'chapters', fname + '.snbt'), 'w', encoding='utf8', newline='\n').write(txt + '\n')


def save(cl_name):
    json.dump(ids, open(IDS, 'w', encoding='utf8'), indent=1)
    json.dump(cl, open(os.path.join(TOOLS, cl_name), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
