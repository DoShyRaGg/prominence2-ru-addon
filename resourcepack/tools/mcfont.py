# mcfont.py: glyph advances of the 1.20.1 default font + book page line splitting.
# split_lines() mirrors StringSplitter.splitLines / LineBreakFinder (book page width 114 px, 14 lines shown).
import io, json, os, zipfile
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
JAR = os.path.join(HERE, '..', '.fabric', 'remappedJars', 'minecraft-1.20.1-0.19.3', 'client-intermediary.jar')
PAGE_W, PAGE_LINES = 114, 14
COLORS = '0123456789abcdef'
_adv = None
missing = set()


def _providers(z, fid):
    ns, path = fid.split(':', 1) if ':' in fid else ('minecraft', fid)
    out = []
    for p in json.loads(z.read('assets/%s/font/%s.json' % (ns, path)))['providers']:
        if p['type'] == 'reference':
            if p.get('filter', {}).get('uniform') is True: continue
            out += _providers(z, p['id'])
        else:
            out.append(p)
    return out


def advances():
    global _adv
    if _adv is not None: return _adv
    z = zipfile.ZipFile(JAR); adv = {}
    for p in _providers(z, 'minecraft:default'):
        if p['type'] == 'space':
            for ch, a in p['advances'].items(): adv.setdefault(ord(ch), float(a))
        elif p['type'] == 'bitmap':
            ns, path = p['file'].split(':', 1)
            img = Image.open(io.BytesIO(z.read('assets/%s/textures/%s' % (ns, path)))).convert('RGBA')
            rows = p['chars']; cols = len(rows[0])
            cw, chh = img.width // cols, img.height // len(rows)
            scale = p.get('height', 8) / chh
            a = img.getchannel('A').load()
            for r, row in enumerate(rows):
                for c, ch in enumerate(row):
                    cp = ord(ch)
                    if cp == 0 or cp in adv: continue
                    w = 0
                    for x in range(cw - 1, -1, -1):
                        if any(a[c * cw + x, r * chh + y] for y in range(chh)): w = x + 1; break
                    adv[cp] = float(int(0.5 + w * scale) + 1)
    _adv = adv
    return adv


def width(ch, bold=False):
    a = advances().get(ord(ch))
    if a is None: missing.add(ch); a = 9.0  # unifont fallback, rare
    return a + (1.0 if bold else 0.0)


def split_lines(s, maxw=PAGE_W):
    """(start, end) index pairs of the lines MC draws for page string s (legacy § codes, base style plain)."""
    lines, pos, bold0, n = [], 0, False, len(s)
    while True:
        wsum, last_sp, sp_bold, had, brk = 0.0, -1, False, False, None
        i, bold = pos, bold0
        while i < n:
            c = s[i]
            if c == '§':
                if i + 1 >= n: i = n; break
                d = s[i + 1].lower()
                if d == 'r' or d in COLORS: bold = False
                elif d == 'l': bold = True
                i += 2; continue
            if c == '\n': brk = (i, bold, 1); break
            if c == ' ': last_sp, sp_bold = i, bold
            f = width(c, bold); wsum += f
            if had and wsum > maxw:
                brk = (last_sp, sp_bold, 1) if last_sp != -1 else (i, bold, 0)
                break
            had |= f != 0
            i += 1
        if brk is None:
            lines.append((pos, n)); return lines
        j, b, skip = brk
        lines.append((pos, j)); pos, bold0 = j + skip, b


def _blank(s, a, b):
    t, i = [], a
    while i < b:
        if s[i] == '§': i += 2; continue
        t.append(s[i]); i += 1
    return not ''.join(t).strip()


def active_codes(s, idx):
    """legacy codes active at s[idx] (color + formats), as a prefix string"""
    color, fmts, i = '', [], 0
    while i < idx:
        if s[i] == '§' and i + 1 < len(s):
            d = s[i + 1].lower()
            if d == 'r': color, fmts = '', []
            elif d in COLORS: color, fmts = d, []
            elif d in 'klmno' and d not in fmts: fmts.append(d)
            i += 2; continue
        i += 1
    return ('§' + color if color else '') + ''.join('§' + f for f in fmts)


def line_count(s):
    ls = split_lines(s)
    while ls and ls[-1][0] == ls[-1][1] and len(ls) > 1: ls.pop()  # trailing empty lines draw nothing
    return len(ls)


def paginate(text, max_lines=PAGE_LINES, para_min=9):
    """split text into pages of <= max_lines lines, preferring blank-line paragraph breaks; formats carry over"""
    pages, rest = [], text
    while True:
        ls = split_lines(rest)
        while len(ls) > 1 and ls[-1][0] == ls[-1][1]: ls.pop()
        if len(ls) <= max_lines:
            pages.append(rest); return pages
        cut = ls[max_lines][0]
        for m in range(max_lines - 1, para_min - 1, -1):  # blank line m -> start next page at line m+1
            if _blank(rest, *ls[m]) and m + 1 < len(ls):
                cut = ls[m + 1][0]; break
        head = rest[:cut].rstrip('\n ')
        tail = rest[cut:].lstrip('\n')
        pages.append(head)
        rest = active_codes(rest, cut) + tail
