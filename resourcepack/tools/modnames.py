# Mod names stay in English: the translation turned names like "Alloy Forgery" or "Carry On" into word-for-word Russian
# ("Подделка сплава", "Продолжай"). This puts the English name back where a string is only a mod name
# (creative tabs, key binding categories, config screen titles, advancement tabs).
#
# build.py calls apply() on every build (issue #9), so the pack needs no separate pass. By hand, as a report:
#   python -X utf8 modnames.py <path to Prominence_RU> [--write]     (from the minecraft folder of an instance with the mods)
# Without --write it only prints what it would change.
import glob
import json
import os
import re
import sys
import zipfile

# keys where a value that is exactly a mod name is the mod's name, not a thing in the game
NAME_KEY = re.compile(r'(itemgroup|creative_?tab|\btab\b|key\.categor|\.category$|categories|mod_?name|modmenu|'
                      r'(^|\.)title2?$|\.root\.title$|\.toast|^text\.autoconfig\.[^.]+\.title$)', re.I)
# keys that always hold a mod name, even of a mod that is not installed (Spectrum's guidebook lists its integrations:
# "Applied Energistics" became "Прикладная энергетика", "Go Fish" "Рыбачить")
ALWAYS_NAME_KEY = re.compile(r'\.mod_integration\.[^.]+\.name$|\.integration\.[^.]+\.mod_?name$')
THING_KEY = re.compile(r'^(block|item|effect|attribute|entity|enchantment|biome|container|potion|death|subtitles|sound)\.', re.I)
# names the jars spell differently in fabric.mod.json
EXTRA = {('tacz', 'itemGroup.tab.tacz.other'), ('tacz', 'key.category.tacz'), ('create_new_age', 'create_new_age.monkey_edition')}


def load(mods_dir):
    """mod names (fabric.mod.json, lower case) and the English / the mod's own Russian lang files of every jar"""
    names = set()
    en, ru_jar = {}, {}
    for j in sorted(glob.glob(os.path.join(mods_dir, '*.jar'))):
        try:
            z = zipfile.ZipFile(j)
        except zipfile.BadZipFile:
            continue
        nl = z.namelist()
        if 'fabric.mod.json' in nl:
            try:
                n = json.loads(z.read('fabric.mod.json').decode('utf-8', 'replace'), strict=False).get('name', '')
                if isinstance(n, str) and n.strip():
                    names.add(n.strip())
            except ValueError:
                pass
        for n in nl:
            m = re.match(r'assets/([^/]+)/lang/(en_us|ru_ru)\.json$', n)
            if m:
                try:
                    d = json.loads(z.read(n).decode('utf-8', 'replace'), strict=False)
                except ValueError:
                    continue
                (en if m.group(2) == 'en_us' else ru_jar).setdefault(m.group(1), {}).update(d)
    return {n.lower() for n in names}, en, ru_jar


def is_name(e, low):
    e = e.strip()
    if e.lower() in low:
        return True
    head = re.split(r'\s*:\s+', e)[0]  # "Create: New Age", "Arcanus: Continuum"
    return head != e and head.lower() in low and len(head) > 3


def apply(langs, info, log=None):
    """langs: {namespace: {key: russian}}, changed in place; info: what load() returned; log(ns, key, old, new)"""
    low, en, ru_jar = info
    total = 0
    for ns, ru in langs.items():
        for k, v in ru.items():
            e = en.get(ns, {}).get(k)
            if not isinstance(e, str) or not isinstance(v, str) or e == v:
                continue
            if (ns, k) not in EXTRA and not ALWAYS_NAME_KEY.search(k):
                if THING_KEY.search(k) or not NAME_KEY.search(k):
                    continue
                if not is_name(e, low) or ru_jar.get(ns, {}).get(k) == v:  # the mod's own Russian file says so: leave it
                    continue
            if log:
                log(ns, k, v, e)
            ru[k] = e
            total += 1
    return total


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    RP = sys.argv[1]
    WRITE = '--write' in sys.argv
    info = load('mods')
    total = 0
    for p in sorted(glob.glob(os.path.join(RP, 'assets', '*', 'lang', 'ru_ru.json'))):
        ns = p.replace('\\', '/').split('/')[-3]
        ru = json.load(open(p, encoding='utf-8'))
        changed = apply({ns: ru}, info, lambda n, k, v, e: print(f'{n} | {k} | {v} -> {e}'))
        if changed and WRITE:
            json.dump(ru, open(p, 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=1, sort_keys=True)
        total += changed
    print(('changed ' if WRITE else 'would change ') + str(total))
