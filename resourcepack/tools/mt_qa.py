# mt_qa.py [out.json]: find likely machine-translation errors in strings the RU pack takes from mt_cache.json
# (hand translations in cl_*.json are not checked). Rules:
#   dup      - the same word twice in a row ("руды руды")
#   key      - "ключ" where the English means a keyboard key (keybinding strings)
#   vein     - "вена" for an ore vein
#   latin    - English words left inside the Russian text (mod/brand names are allowed)
#   length   - Russian 3x longer or 3x shorter than the English (dropped or invented text)
#   person   - "ты"-forms mixed with "вы"-forms in one string
# Output: counts per rule and namespace, plus a json list for review/fixing (visible keys first).
import json, os, re, sys, glob, collections
sys.stdout.reconfigure(encoding='utf-8')
S = os.path.dirname(os.path.abspath(__file__))
mt = json.load(open(S + '/mt_cache.json', encoding='utf-8'))
cl = {}
for f in glob.glob(S + '/cl_*.json'):
    cl.update(json.load(open(f, encoding='utf-8')))
todo = json.load(open(S + '/todo.json', encoding='utf-8'))
ALLOW = set('''Create EMI JEI REI Shift Ctrl Alt RF FE EU AE ME Mana Botania Patchouli Curios Trinkets Spell Engine Tech Reborn Modern Industrialization
Ad Astra Applied Energistics Waystone Waystones Lootr FTB Quests Xaero Iris Sodium Distant Horizons Minecraft Fabric Forge NBT JSON GUI HUD XP
Simply Swords Zenith Apotheosis TACZ Prominence Hastur Arcana Sortilege Supplementaries Amendments Farmer Delight Vinery Brewery Croptopia
Bewitchment Enchanted Archon Powah Kibe Darkutils Twigs Stoneworks Chipped Handcrafted Mythic Mounts Puffish Skills Simply Skills Mutant
Monsters Mobs Mythology Dungeons Arise BetterEnd BetterNether Better End Nether Ender Wither Warden Piglin Nightmare Thaumon Things Artifacts
Steam Rails Copycats Railways Estrogen Testosterone Wands Icarus Comforts Graveyard YIGD ID URL HP MP DPS PvP PvE Boss Lua RGB SFX FPS LOD
'''.split())
LATIN = re.compile(r'(?<![%&§\\{])\b[A-Za-z][a-z]{3,}\b')
CODES = re.compile(r'%(\d+\$)?[sdf]|\{[^}]*\}|[§&][0-9a-fk-or]|<[^>]+>|\$\([^)]*\)')


def checks(en, ru, key):
    out = []
    plain = CODES.sub(' ', ru)
    if re.search(r'(?i)\b(\w{3,})\s+\1\b', plain):
        out.append('dup')
    if re.search(r'\b[Кк]люч\w*', plain) and re.search(r'(?i)\bkey(bind|binding|s)?\b|key\.', en + ' ' + key) and not re.search(r'(?i)\bkey (item|fragment|stone)|skeleton key|golden key|vault key|dungeon key', en):
        out.append('key')
    if re.search(r'\b[Вв]ен[аыуеой]\b', plain) and re.search(r'(?i)\bvein', en):
        out.append('vein')
    words = [w for w in LATIN.findall(plain) if w not in ALLOW and w.lower() not in {x.lower() for x in ALLOW}]
    if words and not re.fullmatch(r'[A-Za-z0-9 \'\-:.,!]+', en):
        out.append('latin')
    le, lr = len(CODES.sub('', en)), len(CODES.sub('', ru))
    if le >= 12 and (lr > 3 * le or lr * 3 < le):
        out.append('length')
    if re.search(r'\b(ты|тебя|тебе|твой|твоя|твои|твоё)\b', plain, re.I) and re.search(r'\b(вы|вас|вам|ваш|ваша|ваши)\b', plain, re.I):
        out.append('person')
    return out


VISIBLE = re.compile(r'^(item|block|entity|effect|enchantment|tooltip|biome|attribute|spell)\.|\.tooltip|\.desc')
found = []
for ns, d in todo.items():
    for k, en in d.items():
        if en in cl or en not in mt:
            continue
        ru = mt[en]
        rules = checks(en, ru, k)
        if rules:
            found.append({'ns': ns, 'key': k, 'en': en, 'ru': ru, 'rules': rules, 'visible': bool(VISIBLE.search(k))})
by_rule = collections.Counter(r for f in found for r in f['rules'])
print('flagged', len(found), dict(by_rule))
vis = collections.Counter(f['ns'] for f in found if f['visible'])
print('visible keys by namespace (top 15):', dict(vis.most_common(15)))
found.sort(key=lambda f: (not f['visible'], f['rules'] != ['latin'], f['ns']))
if len(sys.argv) > 1:
    json.dump(found, open(sys.argv[1], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
