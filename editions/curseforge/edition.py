"""The resource part of the standalone translation mod (mods-src/ru_translation, mod id prominence_ru).

The mod carries the same Russian as the addon: the repository's pack/resourcepacks/Prominence_RU and
Prominence_RU_guides, which resourcepack/tools/build.py --pack writes. This script turns them into the mod's two
Fabric built-in packs (resourcepacks/russian, resourcepacks/guides_ru in the jar) and leaves out what belongs to the
addon only:
- prominence_quests/lang/en_us.json: the English of our own quest chapters (not in the original pack);
- guides_ru: the AE2 Things pages (a mod the addon adds; AE2 logs missing icons without it);
- prominence_addon/lang: only the hash keys stay (prominence.skill.* skill trees, prominence.menu.* FancyMenu); the
  rest is the addon's own content (firearms trees, lore books);
and adds the mod's own keys (assets/prominence_ru/lang): the menu tips from pack/prominence-addon/data_i18n.json
(prominence_ru.tip.<md5> in ru_ru, prominence_ru.tip_drop.<md5> in en_us) and the text fixes copied from
Performance & Stability Fixes (DFR buttons, Patchouli edition ordinal).

  python scripts/ru_mod_pack.py --check [--jar=<prominence-ru jar>]
      builds the file list from the current pack and checks it (valid JSON, both packs present, mod version ends with
      the base version of pack/pack.toml); with --jar, also says whether that jar's packs equal the current ones
      (a jar built from an older pack -> exit 1). The CI runs it.
Used by mods-src/ru_translation/build.py (files()).
"""
import io
import json
import os
import re
import sys
import zipfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
RP = os.path.join(ROOT, 'pack', 'resourcepacks')
MOD = os.path.join(ROOT, 'mods-src', 'ru_translation')
PERF_LANG = os.path.join(ROOT, 'mods-src', 'perf_fixes', 'resources', 'assets', 'prominence_perf_fixes', 'lang')
DATA_I18N = os.path.join(ROOT, 'pack', 'prominence-addon', 'data_i18n.json')
PACKS = {'russian': 'Prominence_RU', 'guides_ru': 'Prominence_RU_guides'}
DESCRIPTION = {'russian': '§6Prominence II §f— русский перевод модов, квестов, навыков и меню (мод prominence_ru)',
               'guides_ru': '§6Prominence II §f— русские гайды AE2 и ExtendedAE (мод prominence_ru, при русском языке игры)'}
KEEP_ADDON = ('prominence.skill.', 'prominence.menu.')
# guide pages of mods the addon adds (not in the original pack): AE2 logs missing icons for them
SKIP_PREFIX = ('assets/ae2things/',)


def _json(obj):
    return (json.dumps(obj, ensure_ascii=False, indent=2) + '\n').encode('utf-8')


def files():
    """{path in the jar: bytes} for both built-in packs and the mod's own lang files"""
    out = {}
    for pack, folder in PACKS.items():
        base = os.path.join(RP, folder)
        if not os.path.isdir(base):
            raise SystemExit('missing ' + base + ' (resourcepack/tools/build.py --pack writes it)')
        for root, _, names in os.walk(base):
            for fn in sorted(names):
                p = os.path.join(root, fn)
                rel = os.path.relpath(p, base).replace('\\', '/')
                arc = 'resourcepacks/%s/%s' % (pack, rel)
                if rel == 'pack.mcmeta':
                    meta = json.load(open(p, encoding='utf-8'))
                    meta['pack']['description'] = DESCRIPTION[pack]
                    out[arc] = _json(meta)
                elif rel == 'assets/prominence_quests/lang/en_us.json' or (pack == 'guides_ru' and rel.startswith(SKIP_PREFIX)):
                    continue
                elif rel.startswith('assets/prominence_addon/lang/'):
                    d = json.load(open(p, encoding='utf-8'))
                    kept = {k: v for k, v in d.items() if k.startswith(KEEP_ADDON)}
                    if kept:
                        out[arc] = _json(kept)
                else:
                    out[arc] = open(p, 'rb').read()
    # the mod's own keys, in the always-on pack
    perf_ru = json.load(open(os.path.join(PERF_LANG, 'ru_ru.json'), encoding='utf-8'))
    perf_en = json.load(open(os.path.join(PERF_LANG, 'en_us.json'), encoding='utf-8'))
    ren = lambda d: {k.replace('prominence_perf_fixes.', 'prominence_ru.'): v for k, v in d.items()}
    i18n = json.load(open(DATA_I18N, encoding='utf-8'))
    ru = ren(perf_ru)
    ru.update({'prominence_ru.tip.' + h: t for h, t in sorted(i18n.get('tips', {}).items())})
    en = ren(perf_en)
    en.update({'prominence_ru.tip_drop.' + h: '' for h in sorted(i18n.get('tips_drop', []))})
    out['resourcepacks/russian/assets/prominence_ru/lang/ru_ru.json'] = _json(ru)
    out['resourcepacks/russian/assets/prominence_ru/lang/en_us.json'] = _json(en)
    return out


def mod_version():
    return json.load(open(os.path.join(MOD, 'resources', 'fabric.mod.json'), encoding='utf-8'))['version']


def base_version():
    m = re.search(r'^version\s*=\s*"[^"+]*\+([^"]+)"', open(os.path.join(ROOT, 'pack', 'pack.toml'), encoding='utf-8').read(), re.M)
    return m.group(1) if m else None


def check(jar=None):
    errors = []
    f = files()
    for arc, data in f.items():
        if arc.endswith(('.json', '.mcmeta')):
            try:
                json.loads(data.decode('utf-8'))
            except Exception as e:
                errors.append('%s: %s' % (arc, e))
    for pack in PACKS:
        if 'resourcepacks/%s/pack.mcmeta' % pack not in f:
            errors.append('no pack.mcmeta in ' + pack)
    v, b = mod_version(), base_version()
    if not v.endswith('+' + str(b)):
        errors.append('mod version %s does not end with +%s (pack/pack.toml base)' % (v, b))
    langs = sum(1 for a in f if a.endswith('/ru_ru.json'))
    print('ru mod %s: %d files (%d ru_ru.json), russian %d, guides_ru %d' % (
        v, len(f), langs, sum(a.startswith('resourcepacks/russian/') for a in f), sum(a.startswith('resourcepacks/guides_ru/') for a in f)))
    if jar:
        with zipfile.ZipFile(jar) as z:
            have = {n: z.read(n) for n in z.namelist() if n.startswith('resourcepacks/')}
        diff = sorted(set(have) ^ set(f)) + sorted(n for n in set(have) & set(f) if have[n] != f[n])
        if diff:
            errors.append('%s differs from the current pack in %d files (rebuild it), first: %s' % (os.path.basename(jar), len(diff), diff[:5]))
        else:
            print('jar %s: packs equal to the current pack' % os.path.basename(jar))
    for e in errors:
        print('ERROR', e)
    return not errors


if __name__ == '__main__':
    args = sys.argv[1:]
    jar = next((a.split('=', 1)[1] for a in args if a.startswith('--jar=')), None)
    if '--check' in args:
        sys.exit(0 if check(jar) else 1)
    print(__doc__)
