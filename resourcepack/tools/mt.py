# Machine-translate todo.json -> mt.json (cached, resumable). Placeholders are masked as [N].
import json, re, os, sys, time, urllib.request, urllib.parse, random
from concurrent.futures import ThreadPoolExecutor
S = os.path.dirname(os.path.abspath(__file__))
D = os.environ.get('RU_TOOLS_DATA', S)  # working data (cl_*.json, mt_cache.json, todo.json...): the instance's ru_translation_tools or here
sys.path.insert(0, S)
import ru_rules  # noqa: E402  the safe fixes lint_ru.py checks for (Cyrillic Roman numerals, "%sслово")
SRC = sys.argv[1] if len(sys.argv) > 1 else D + '/todo.json'
CACHE = D + '/mt_cache.json'
PH = re.compile(r'(%(?:\d+\$)?[-#+ 0,(]*\d*(?:\.\d+)?[sdfxXcbeEgGoh%]|[§&][0-9a-fk-orA-FK-OR]|\{[^{}]*\}|<[^<>]*>|\\n|\n|\$\([^)]*\)|\[[^\[\]]*\])')

cache = json.load(open(CACHE, encoding='utf-8')) if os.path.exists(CACHE) else {}

def mask(s):
    toks = []
    def r(m):
        toks.append(m.group(0))
        return f'[{len(toks)-1}]'
    return PH.sub(r, s), toks

def unmask(t, toks):
    def r(m):
        i = int(m.group(1))
        return toks[i] if i < len(toks) else m.group(0)
    t = re.sub(r'\[\s*(\d+)\s*\]', r, t)
    # colour codes glue to the following word, newlines carry no spaces around them
    t = re.sub(r'([§&][0-9a-fk-or]) +', r'\1', t)
    t = re.sub(r' *(\\n|\n) *', r'\1', t)
    return re.sub(r'  +', ' ', t).strip()

def gt(text):
    for a in range(6):
        try:
            url = 'https://translate.googleapis.com/translate_a/single?client=gtx&sl=en&tl=ru&dt=t'
            data = urllib.parse.urlencode({'q': text}).encode()
            req = urllib.request.Request(url, data=data, headers={'User-Agent': 'Mozilla/5.0', 'Content-Type': 'application/x-www-form-urlencoded;charset=UTF-8'})
            j = json.loads(urllib.request.urlopen(req, timeout=30).read().decode('utf-8'))
            return ''.join(x[0] for x in j[0] if x[0])
        except Exception as e:
            time.sleep(2 + a * 3 + random.random())
    return None

def run_batch(items):
    # items: list of (src, masked, toks); join with a separator line
    sep = '\n§§§\n'
    out = gt(sep.join(m for _, m, _ in items))
    res = {}
    if out is None:
        return res
    parts = re.split(r'\s*§\s*§\s*§\s*', out)
    if len(parts) != len(items):
        if len(items) == 1:
            return res
        h = len(items) // 2
        res.update(run_batch(items[:h])); res.update(run_batch(items[h:]))
        return res
    for (src, _, toks), p in zip(items, parts):
        res[src] = ru_rules.autofix(unmask(p, toks))
    return res

def main():
    todo = json.load(open(SRC, encoding='utf-8'))
    uniq = sorted({v for d in todo.values() for v in d.values()} - set(cache))
    print('to translate', len(uniq), flush=True)
    batches, cur, n = [], [], 0
    for s in uniq:
        m, t = mask(s)
        if not re.search('[A-Za-z]', m):
            cache[s] = s
            continue
        if cur and (n + len(m) > 3500 or len(cur) >= 60):
            batches.append(cur); cur, n = [], 0
        cur.append((s, m, t)); n += len(m) + 6
    if cur: batches.append(cur)
    done = 0
    with ThreadPoolExecutor(4) as ex:
        for r in ex.map(run_batch, batches):
            cache.update(r); done += 1
            if done % 25 == 0:
                json.dump(cache, open(CACHE, 'w', encoding='utf-8'), ensure_ascii=False)
                print(done, '/', len(batches), flush=True)
    json.dump(cache, open(CACHE, 'w', encoding='utf-8'), ensure_ascii=False)
    print('cached', len(cache), 'missing', len(set(uniq) - set(cache)))

if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[2] == 'test':
        for s in ['Deals %s damage to §cenemies§r', 'Right-click to open {0}\nShift to toggle', 'Acacia Planks Basket Weave']:
            m, t = mask(s); print(m, '=>', run_batch([(s, m, t)]))
    else:
        main()
