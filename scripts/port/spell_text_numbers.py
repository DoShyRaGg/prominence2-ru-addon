"""spell_text_numbers.py: a datapack that rebalances Spell Engine spells against the texts that show them.

  python scripts/port/spell_text_numbers.py TWEAKS.zip MOD.jar [--ru <our ru_ru.json of that namespace>]

Spell tooltips get damage/heal from the spell file at run time ({damage}, {heal}... placeholders), so a coefficient change
needs no translation work. A number written into the text itself (en_us or our Russian) does: this lists, per changed
spell, which numeric fields changed and every description of it that carries a literal number, with our Russian next
to it, so an outdated number can go into resourcepack/overrides.json (as the 4.1.10 Vaazkar lines did)."""
import argparse, json, re, sys, zipfile


def flat(x, p='', out=None):
    out = {} if out is None else out
    if isinstance(x, dict):
        for k, v in x.items():
            flat(v, p + '.' + k, out)
    elif isinstance(x, list):
        for i, v in enumerate(x):
            flat(v, p + '[%d]' % i, out)
    elif isinstance(x, (int, float)) and not isinstance(x, bool):
        out[p] = x
    return out


def load(b):
    """the first JSON value of the file: Minecraft's lenient reader ignores trailing text, some datapacks rely on it"""
    return json.JSONDecoder(strict=False).raw_decode(b.decode('utf-8-sig').strip())[0]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('tweaks')
    ap.add_argument('jar')
    ap.add_argument('--ru')
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding='utf-8')
    t, j = zipfile.ZipFile(a.tweaks), zipfile.ZipFile(a.jar)
    jn = set(j.namelist())
    lang = {}
    for n in jn:
        if re.match(r'assets/[^/]+/lang/en_us\.json$', n):
            lang.update(json.loads(j.read(n).decode('utf-8-sig'), strict=False))
    ru = json.load(open(a.ru, encoding='utf-8')) if a.ru else {}
    num = re.compile(r'(?<![{\w])\d+(?:[.,]\d+)?%?')
    changed = literal = 0
    for n in sorted(t.namelist()):
        m = re.match(r'data/([^/]+)/spells/(.+)\.json$', n)
        if not m:
            continue
        ns, sid = m.groups()
        new = flat(load(t.read(n)))
        old = flat(load(j.read(n))) if n in jn else {}
        diff = {k: (old.get(k), v) for k, v in new.items() if old.get(k) != v}
        if not diff:
            continue
        changed += 1
        texts = {k: v for k, v in lang.items() if re.match(r'spell\.%s\.%s\.(description|name)' % (re.escape(ns), re.escape(sid)), k)}
        lit = {k: v for k, v in texts.items() if k.endswith('description') and num.search(re.sub(r'\{[^}]*\}', '', v))}
        print('%s:%s  %s' % (ns, sid, ', '.join('%s %s->%s' % (k.split('.')[-1], o, v) for k, (o, v) in list(diff.items())[:5])))
        for k, v in lit.items():
            literal += 1
            print('   LITERAL en: %s' % v[:160])
            print('           ru: %s' % str(ru.get(k))[:160])
    print('spells changed: %d, descriptions with a literal number: %d' % (changed, literal))


if __name__ == '__main__':
    main()
