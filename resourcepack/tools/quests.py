# Replace inline FTB Quests text with {translation.key} references.
# usage: quests.py <quests_dir> <out_en_json>   (rewrites .snbt files in place)
import re, os, sys, json, hashlib, glob
qdir, out = sys.argv[1], sys.argv[2]
STR = r'"((?:[^"\\]|\\.)*)"'
LANG_MARK = re.compile(r'^&8(English|Español|Spanish)$')
# keep keys from earlier runs: already-converted lines are skipped below
en = json.load(open(out, encoding='utf-8')) if os.path.exists(out) else {}

def unesc(s):
    return re.sub(r'\\(.)', r'\1', s)

def keyed(raw):
    """raw = snbt-escaped string body; return replacement body (still escaped)."""
    txt = unesc(raw)
    if not txt.strip() or not re.search('[A-Za-z]', txt) or txt.lstrip()[:1] in '{[':
        return raw
    val = re.sub(r'&([0-9a-fk-orA-FK-OR])', r'§\1', txt)
    k = 'prominence.quest.' + hashlib.md5(txt.encode('utf-8')).hexdigest()[:12]
    en[k] = val
    return '{' + k + '}'

def do_desc(body):
    lines = re.findall(STR, body)
    vals = [unesc(l) for l in lines]
    if '&8English' in vals:
        i = vals.index('&8English')
        j = next((n for n in range(i + 1, len(vals)) if LANG_MARK.match(vals[n]) and vals[n] != '&8English'), len(vals) - 1)
        lines = lines[:i] + lines[j + 1:]
        while lines and lines[-1] == '':
            lines.pop()
        while lines and lines[-1] == '{@pagebreak}':
            lines.pop()
    return [keyed(l) for l in lines]

def process(t):
    t = re.sub(r'(\b(?:title|subtitle): )' + STR, lambda m: m.group(1) + '"' + keyed(m.group(2)) + '"', t)
    res, pos = [], 0
    for m in re.finditer(r'(\n(\t*))?description: \[', t):
        if m.start() < pos:
            continue
        # walk to the matching ] outside strings
        i = m.end()
        while True:
            c = t[i]
            if c == '"':
                i = re.compile(STR).match(t, i).end()
            elif c == ']':
                break
            else:
                i += 1
        body = t[m.end():i]
        indent = re.search(r'(\t*)description: \[$', t[:m.end()]).group(1)
        lines = do_desc(body)
        res.append(t[pos:m.start()] + (m.group(1) or ''))
        if not lines:
            res.append('description: [')
        elif len(lines) == 1:
            res.append('description: ["' + lines[0] + '"')
        else:
            res.append('description: [\n' + ''.join(indent + '\t"' + l + '"\n' for l in lines) + indent)
        pos = i
    res.append(t[pos:])
    return ''.join(res)

for f in glob.glob(qdir + '/**/*.snbt', recursive=True):
    t = open(f, encoding='utf-8', newline='').read()
    nl = '\r\n' if '\r\n' in t else '\n'
    t0 = t.replace('\r\n', '\n')
    n = process(t0)
    if n != t0:
        open(f, 'w', encoding='utf-8', newline='').write(n.replace('\n', nl))
json.dump(en, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('keys', len(en), 'chars', sum(map(len, en.values())))
