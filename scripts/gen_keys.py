"""gen_keys.py: the addon's key preset -> pack/prominence-addon/keys.json (applied by the core, see Keys.java).

  set PROMINENCE_MC=<instance>/minecraft             the author's instance: its key layout is the preset (read only)
  set PROMINENCE_DEFAULT_OPTIONS=<path>/options.txt   options.txt of an instance that ran the original pack + addon
                                                      once and was never rebound by hand (= the pack's defaults)
  set PROMINENCE_MRPACK=<path>/Prominence_v4.1.11.mrpack   check: the defaults agree with the pack's yosbr options.txt
  python scripts/gen_keys.py [--report]

Only key bindings (key_* lines) go into the preset: no mouse, sound, graphics or other personal settings.
The core changes a key only where the player still has the pack default; keys the player changed are left alone.
"""
import json, os, sys, zipfile
from collections import defaultdict

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'pack', 'prominence-addon', 'keys.json')
MC, DEF, MRPACK = (os.environ.get(v) for v in ('PROMINENCE_MC', 'PROMINENCE_DEFAULT_OPTIONS', 'PROMINENCE_MRPACK'))
if not (MC and MRPACK) or not (DEF or os.path.exists(OUT)):
    raise SystemExit('set PROMINENCE_MC, PROMINENCE_MRPACK and PROMINENCE_DEFAULT_OPTIONS '
                     '(without it the defaults saved in keys.json are used)')
U = 'key.keyboard.unknown'

# Real conflicts left after the author's layout: a global action (a screen, a skill, a roll) on the same key as an
# action of a held item / worn armour, so both fire. Moved onto keys whose other users need a different item in hand
# (TaCZ keys need a gun, Wands keys a wand, Soulslike keys the matching weapon), or onto free F keys for toggles.
# Checked in the mods' code: Soulslike Weaponry sends its packet on every press and the server checks the weapon;
# TaCZ crawl needs a gun; Things' ender chest needs the Ender Pouch trinket; GGTU keys act only with Ctrl/Shift/Alt.
FIXES = {
    'key.soulsweapons.keybind_ability': ('key.mouse.4', 'Alt = combat roll'),
    'key.soulsweapons.return_thrown_weapon': ('key.mouse.4', 'N = skill tree screen'),
    'key.soulsweapons.effect_shoot_moonlight': ('key.keyboard.c', 'H = accessories screen'),
    'key.soulsweapons.switch_weapon': ('key.keyboard.c', 'B = backpack screen'),
    'key.soulsweapons.collect_summons_soul_reaper': ('key.keyboard.c', 'V = Simply Skills ability 1'),
    'key.deeperdarker.transmit': ('key.keyboard.c', 'V = Simply Skills ability 1'),
    'key.deeperdarker.boost': ('key.keyboard.left.control', 'B = backpack screen (opened mid-flight)'),
    'key.ad_astra.toggle_suit_flight': ('key.keyboard.f6', 'V = Simply Skills ability 1'),
    'key.modern_industrialization.activate': ('key.keyboard.f7', 'V = Simply Skills ability 1'),
    'key.techreborn.suitNightVision': ('key.keyboard.f8', 'N = skill tree screen'),
    'key.techreborn.quantumSuitSprint': ('key.keyboard.f9', 'R = gun reload'),
    'key.things.openenderchest': ('key.keyboard.f4', 'G = gun fire mode / aircraft dismount'),
}


def keys(text):
    d = {}
    for line in text.replace('\r\n', '\n').split('\n'):
        if line.startswith('key_') and ':' in line:
            k, v = line.split(':', 1)
            d[k[4:]] = v
    return d


default = keys(open(DEF, encoding='utf-8').read()) if DEF else json.load(open(OUT, encoding='utf-8'))['defaults']
mine = keys(open(os.path.join(MC, 'options.txt'), encoding='utf-8').read())
yosbr = keys(zipfile.ZipFile(MRPACK).read('overrides/config/yosbr/options.txt').decode('utf-8'))
bad = {k: (v, default[k]) for k, v in yosbr.items() if k in default and default[k] != v}
if bad:
    raise SystemExit(f'the defaults file disagrees with the pack yosbr options.txt (rebound by hand?): {bad}')

preset = {}
for k, v in mine.items():   # the author's layout, only keys the pack has
    if k in default and default[k] != v:
        preset[k] = (v, 'author layout')
for k, (v, why) in FIXES.items():
    if k not in default:
        raise SystemExit(f'{k}: not a key of the pack')
    if k in preset and preset[k][0] != default[k]:
        raise SystemExit(f'{k}: both in the author layout and in FIXES')
    preset[k] = (v, 'conflict: ' + why)

final = dict(default)
final.update({k: v for k, (v, _) in preset.items()})


def conflicts(m):
    by = defaultdict(list)
    for k, v in m.items():
        if v != U:
            by[v].append(k)
    return {v: sorted(ks) for v, ks in sorted(by.items()) if len(ks) > 1}


out = {
    'version': 1,
    'about': 'key preset of the addon: "to" is set only where the player still has the pack default "from"',
    'keys': [{'key': k, 'from': default[k], 'to': v, 'why': why} for k, (v, why) in sorted(preset.items())],
    'defaults': dict(sorted(default.items())),  # to see whether a target key is already taken by the player
}
with open(OUT, 'w', encoding='utf-8', newline='\n') as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
    f.write('\n')
print(f'keys.json: {len(preset)} keys ({sum(1 for _, w in preset.values() if w == "author layout")} author layout, '
      f'{len(FIXES)} conflict fixes); keys sharing a binding: default {len(conflicts(default))}, preset {len(conflicts(final))}')
if '--report' in sys.argv:
    for v, ks in conflicts(final).items():
        print(' ', v.replace('key.keyboard.', ''), ':', ' | '.join(ks))
