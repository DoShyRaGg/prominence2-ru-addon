"""lint_ru.py: checks the Russian pack (pack/resourcepacks/Prominence_RU): every assets/*/lang/ru_ru.json plus the text
fields of the Patchouli books and guides in it. Rules are in ru_rules.py.

  python resourcepack/tools/lint_ru.py [--mc <minecraft folder of an instance>] [--fix] [--report <file>] [--rp <pack>]

--mc (or env PROMINENCE_MC): English strings come from the instance's mod jars (like count_mods.py); without it (CI)
the checks that need English (placeholders vs English, English mod names) are skipped.
--fix applies the safe fixes (roman, glue after placeholders and numbers, English mod names when English is known).
Levels: error = roman, glue-ph, ph, modname (exit code 1 if any is left); warn = glue, glue-num, untr (report only).
"""
import collections, glob, json, os, re, sys, zipfile

sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ru_rules as R  # noqa: E402

ARGS = sys.argv[1:]


def opt(name, default=None):
    return ARGS[ARGS.index(name) + 1] if name in ARGS else default


ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
RP = opt('--rp', os.path.join(ROOT, 'pack', 'resourcepacks', 'Prominence_RU'))
MC = opt('--mc', os.environ.get('PROMINENCE_MC'))
FIX = '--fix' in ARGS
REPORT = opt('--report')
MODNAME_KEY = re.compile(r'\.mod_integration\.[^.]+\.name$|\.integration\.[^.]+\.mod_?name$')
# FancyMenu texts are escaped on purpose ('%' -> '%%'): the placeholder rule does not apply to them
PH_SKIP = [('prominence_addon', re.compile(r'^prominence\.menu\.'))]
UNTR_SKIP_KEY = re.compile(r'modmenu|mod_?name|\.author|credits|\.url|command|\.version|\.license|\.id$', re.I)
# whitelist for 'untr': names kept in English on purpose, 'namespace:key' regexes
UNTR_ALLOW = [
    r'^elitex:elitex\.(gun|ammo)\.[^.]+\.name$',  # Elite X gun and ammo names (real-world models)
    r'^simplyswords:simplyswords\.(gem_powers|unique_effects)\.[^.]+$',  # Simply Swords gem powers and unique abilities
]
UNTR_ALLOW = re.compile('|'.join(UNTR_ALLOW))
TEXT_FIELDS = {'name', 'title', 'text', 'description', 'subtitle', 'landing_text', 'header', 'entry_text'}
ERRORS = {'roman', 'glue-ph', 'ph', 'modname'}

# ------------------------------------------------------------------ English
en = collections.defaultdict(dict)
mod_names = set()
if MC:
    for j in sorted(glob.glob(os.path.join(MC, 'mods', '*.jar'))):
        try:
            z = zipfile.ZipFile(j)
        except zipfile.BadZipFile:
            continue
        for n in z.namelist():
            m = re.match(r'assets/([^/]+)/lang/en_us\.json$', n)
            if m:
                try:
                    en[m.group(1)].update(json.loads(z.read(n).decode('utf-8-sig'), strict=False))
                except ValueError:
                    pass
            elif n == 'fabric.mod.json':
                try:
                    mod_names.add(json.loads(z.read(n).decode('utf-8-sig'), strict=False).get('name', '').strip().lower())
                except (ValueError, AttributeError):
                    pass
for p in glob.glob(os.path.join(RP, 'assets', '*', 'lang', 'en_us.json')):  # our own English (quests)
    en[p.replace('\\', '/').split('/')[-3]].update(json.load(open(p, encoding='utf-8')))

found = []  # (level rule, ns, key, detail)
fixed = collections.Counter()


def note(rule, ns, key, detail):
    found.append((rule, ns, key, detail))


def check_string(ns, key, v, e, lang_file):
    """report the issues of one string; return the fixed value"""
    for tok, lat in R.roman_issues(v, key if lang_file else ''):
        note('roman', ns, key, f'{tok} -> {lat}')
    for ph, w in R.placeholder_glue(v):
        note('glue-ph', ns, key, f'{ph}{w}')
    for d, w in R.digit_glue(v):
        note('glue-num', ns, key, f'{d}{w}')
    for w in R.word_glue(v):
        note('glue', ns, key, w)
    if lang_file and isinstance(e, str):
        if not any(ns == sns and rx.search(key) for sns, rx in PH_SKIP):
            d = R.placeholder_mismatch(v, e)
            if d:
                note('ph', ns, key, d)
    if lang_file and MODNAME_KEY.search(key) and R.HAS_CYR.search(v):
        note('modname', ns, key, f'{v} (English: {e})' if isinstance(e, str) else v)
    if (lang_file and R.looks_untranslated(v) and not UNTR_SKIP_KEY.search(key) and not MODNAME_KEY.search(key)
            and v.strip().lower() not in mod_names and not UNTR_ALLOW.search(f'{ns}:{key}')):
        note('untr', ns, key, v[:80])
    if not FIX:
        return v
    nv = R.autofix(v, key if lang_file else '')
    if lang_file and MODNAME_KEY.search(key) and R.HAS_CYR.search(nv) and isinstance(e, str):
        nv = e
        fixed['modname'] += 1
    if nv != v:
        for tok, _ in R.roman_issues(v, key if lang_file else ''):
            fixed['roman'] += 1
        fixed['glue-ph'] += len(R.placeholder_glue(v))
    return nv


# ------------------------------------------------------------------ lang files
for p in sorted(glob.glob(os.path.join(RP, 'assets', '*', 'lang', 'ru_ru.json'))):
    ns = p.replace('\\', '/').split('/')[-3]
    d = json.load(open(p, encoding='utf-8'))
    out = {k: (check_string(ns, k, v, en.get(ns, {}).get(k), True) if isinstance(v, str) else v) for k, v in d.items()}
    if FIX and out != d:
        with open(p, 'w', encoding='utf-8', newline='\n') as f:
            f.write(json.dumps(out, ensure_ascii=False, indent=1, sort_keys=True))


# ------------------------------------------------------------------ Patchouli books and guides (text fields only)
def walk(o, ns, where, edits):
    if isinstance(o, dict):
        for k, v in o.items():
            if isinstance(v, str) and k in TEXT_FIELDS:
                nv = check_string(ns, f'{where}:{k}', v, None, False)
                if nv != v:
                    edits.append((v, nv))
            else:
                walk(v, ns, where, edits)
    elif isinstance(o, list):
        for v in o:
            walk(v, ns, where, edits)


for p in sorted(glob.glob(os.path.join(RP, 'assets', '**', '*.json'), recursive=True)):
    rel = os.path.relpath(p, RP).replace('\\', '/')
    if '/lang/' in rel:
        continue
    raw = open(p, encoding='utf-8').read()
    try:
        data = json.loads(raw)
    except ValueError:
        note('json', rel.split('/')[1], rel, 'not valid JSON')
        continue
    edits = []
    walk(data, rel.split('/')[1], rel.split('/', 2)[2], edits)
    if FIX and edits:  # replace the escaped values in place: the file's own formatting stays
        for old, new in edits:
            raw = raw.replace(json.dumps(old, ensure_ascii=False)[1:-1], json.dumps(new, ensure_ascii=False)[1:-1])
        json.loads(raw)
        with open(p, 'w', encoding='utf-8', newline='') as f:
            f.write(raw)

# ------------------------------------------------------------------ report
by_rule = collections.Counter(r for r, *_ in found)
lines = [f'{r}\t{ns}\t{k}\t{d}' for r, ns, k, d in sorted(found)]
if REPORT:
    with open(REPORT, 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(lines) + '\n')
print('English strings:', 'from ' + MC if MC else 'none (checks that need English skipped)')
print('found  :', dict(sorted(by_rule.items())))
if FIX:
    print('fixed  :', dict(sorted(fixed.items())), '(run again without --fix to see what is left)')
else:
    errs = [x for x in found if x[0] in ERRORS]
    for r, ns, k, d in sorted(errs)[:40]:
        print(f'ERROR {r:8} {ns:24} {k} :: {d}')
    if len(errs) > 40:
        print(f'... {len(errs) - 40} more errors' + (f' in {REPORT}' if REPORT else ' (use --report)'))
    sys.exit(1 if errs else 0)
