# Report (does not change anything): strings where the translation may have translated a proper name word for word —
# guns and their model codes, ships and planes, bosses, brands. Like modnames.py, but these need a human decision.
#
# usage (from the minecraft folder of an instance with the mods and gun packs):
#   python -X utf8 propernames.py <path to Prominence_RU> <report.md>
import glob
import json
import os
import re
import sys
import zipfile

RP, OUT = sys.argv[1], sys.argv[2]

WEAPON_NS = {'tacz', 'zeta', 'antiques', 'elitex', 'helldiver2', 'createbigcannons', 'lrtactical', 'gunpowder'}
VEHICLE_NS = {'smallships', 'immersive_aircraft', 'man_of_many_planes', 'railways', 'icarus', 'do_a_barrel_roll'}
BOSS_NS = {'bosses_of_mass_destruction', 'mutantmonsters', 'aquamirae', 'soulsweapons', 'minecells', 'eldritch_end',
           'deeperdarker', 'illagerinvasion', 'mobs_of_mythology', 'prominent', 'rpg-minibosses', 'dungeons_arise',
           'graveyard', 'endrem', 'witherstormmod', 'the_bumblezone', 'adventurez', 'archon', 'forcemaster_rpg',
           'death_knights', 'sbprom', 'piratesdoom', 'mythicmounts', 'endermanoverhaul', 'friendsandfoes'}
BRANDS = ['Glock', 'Colt', 'Benelli', 'Sig', 'Sauer', 'Kriss', 'Remington', 'Winchester', 'Beretta', 'Smith & Wesson',
          'Desert Eagle', 'Barrett', 'Heckler', 'Walther', 'Mauser', 'Springfield', 'Kalashnikov', 'Browning',
          'Thompson', 'Steyr', 'Uzi', 'Ruger', 'Taurus', 'Mossberg', 'Enfield', 'Mosin', 'Nagant', 'Tokarev',
          'Makarov', 'Dragunov', 'Vector', 'Famas', 'Galil', 'Tavor', 'Raging Bull', 'Spitfire', 'Messerschmitt',
          'Fokker', 'Sopwith', 'Boeing', 'Cessna', 'Discord', 'Patreon', 'CurseForge', 'Modrinth', 'YouTube',
          'Twitch', 'Steam', 'Bisect', 'Mojang', 'Super Earth', 'Helldiver']
CODE = re.compile(r'(?<![\w-])(?=[\w.\-/×]*[A-Za-z])(?=[\w.\-/×]*\d)[\w.\-/×]{2,}(?![\w-])')
CYR = re.compile('[А-Яа-яЁё]')
LAT2CYR = str.maketrans('ABEKMHOPCTXaekmhopctxy', 'АВЕКМНОРСТХаекмнорстху')


def lang_files():
    """(source, namespace, en dict) from mod jars and TaCZ gun packs"""
    srcs = glob.glob('mods/*.jar') + glob.glob('tacz/*.zip')
    for j in srcs:
        try:
            z = zipfile.ZipFile(j)
        except zipfile.BadZipFile:
            continue
        for n in z.namelist():
            m = re.match(r'(?:.*/)?assets/([^/]+)/lang/en_us\.json$', n)
            if m:
                try:
                    yield os.path.basename(j), m.group(1), json.loads(z.read(n).decode('utf-8', 'replace'), strict=False)
                except ValueError:
                    pass
    for d in glob.glob('tacz/*/'):
        for p in glob.glob(os.path.join(d, '**', 'assets', '*', 'lang', 'en_us.json'), recursive=True):
            try:
                yield os.path.basename(d.rstrip('/\\')), p.replace('\\', '/').split('/')[-3], json.load(open(p, encoding='utf-8'))
            except ValueError:
                pass


en = {}
for src, ns, d in lang_files():
    en.setdefault(ns, {}).update({k: v for k, v in d.items() if isinstance(v, str)})

rows = {'weapons': [], 'vehicles': [], 'bosses': [], 'brands': []}
for p in sorted(glob.glob(os.path.join(RP, 'assets', '*', 'lang', 'ru_ru.json'))):
    ns = p.replace('\\', '/').split('/')[-3]
    ru = json.load(open(p, encoding='utf-8'))
    for k, v in ru.items():
        e = en.get(ns, {}).get(k)
        if not isinstance(e, str) or not isinstance(v, str) or e == v or not CYR.search(v) or len(e) > 80:
            continue
        name_key = bool(re.search(r'(^|\.)(name|title)$|^(item|block|entity)\.[^.]+\.[^.]+$|\.gun\.|\.attachment\.|\.ammo\.', k))
        why = []
        e0, v0 = re.sub('§.', '', e), re.sub('§.', '', v)  # colour codes are not part of a name
        codes = [c for c in CODE.findall(e0) if c.lower() not in v0.lower() and c.translate(LAT2CYR).lower() not in v0.lower()
                 and c.replace('-', '').lower() not in v0.replace('-', '').lower()]
        if codes:
            why.append('code changed: ' + ', '.join(codes))
        brands = [b for b in BRANDS if re.search(r'(?<![A-Za-z])' + re.escape(b) + r'(?![a-z])', e) and b.lower() not in v.lower()]
        if brands:
            why.append('brand translated/transliterated: ' + ', '.join(brands))
        if ns in WEAPON_NS and name_key and why:
            rows['weapons'].append((ns, k, e, v, '; '.join(why)))
        elif ns in VEHICLE_NS and name_key and re.match(r'^(item|entity)\.', k):
            rows['vehicles'].append((ns, k, e, v, '; '.join(why)))
        elif ns in BOSS_NS and k.startswith('entity.') and k.count('.') == 2:
            rows['bosses'].append((ns, k, e, v, '; '.join(why)))
        elif brands:
            rows['brands'].append((ns, k, e, v, '; '.join(why)))

with open(OUT, 'w', encoding='utf-8', newline='\n') as f:
    for cat, rs in rows.items():
        f.write(f'## {cat} ({len(rs)})\n\n| ns | key | English | Russian | why |\n|---|---|---|---|---|\n')
        for r in rs:
            f.write('| ' + ' | '.join(x.replace('|', '/') for x in r) + ' |\n')
        f.write('\n')
print({c: len(r) for c, r in rows.items()})
