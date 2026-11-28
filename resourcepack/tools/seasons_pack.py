# seasons_pack.py <minecraft dir> <out.zip>: Serene Seasons crop tags for Croptopia, Let's Do, Expanded Delight and others.
import zipfile, glob, json, re, sys, os

SP, SU, AU, WI, YR = 'spring', 'summer', 'autumn', 'winter', 'year_round'
C = {  # croptopia <name>_crop
    'asparagus': [SP], 'rhubarb': [SP], 'artichoke': [SP, SU], 'strawberry': [SP, SU], 'oat': [SP, SU], 'barley': [SP, SU],
    'onion': [SP, SU], 'greenbean': [SP, SU], 'tea': [SP, SU],
    'radish': [SP, AU], 'lettuce': [SP, AU], 'spinach': [SP, AU], 'cabbage': [SP, AU], 'broccoli': [SP, AU],
    'cauliflower': [SP, AU], 'greenonion': [SP, AU], 'celery': [SP, AU], 'mustard': [SP, AU], 'turnip': [SP, AU],
    'kale': [SP, AU, WI], 'leek': [AU, WI], 'garlic': [AU, WI], 'rutabaga': [AU, WI],
    'tomatillo': [SU], 'eggplant': [SU], 'chile_pepper': [SU], 'pepper': [SU], 'cucumber': [SU], 'zucchini': [SU],
    'blackbean': [SU], 'soybean': [SU], 'peanut': [SU], 'cantaloupe': [SU], 'honeydew': [SU], 'basil': [SU],
    'rice': [SU], 'coffee': [SU], 'vanilla': [SU], 'blueberry': [SU], 'raspberry': [SU], 'currant': [SU],
    'tomato': [SU, AU], 'bellpepper': [SU, AU], 'squash': [SU, AU], 'corn': [SU, AU], 'sweetpotato': [SU, AU],
    'yam': [SU, AU], 'ginger': [SU, AU], 'turmeric': [SU, AU], 'hops': [SU, AU], 'grape': [SU, AU],
    'blackberry': [SU, AU], 'elderberry': [SU, AU], 'cranberry': [AU],
    # fruit and nut trees
    'cherry': [SP, SU], 'apricot': [SU], 'peach': [SU], 'nectarine': [SU],
    'apple': [SU, AU], 'pear': [SU, AU], 'plum': [SU, AU], 'fig': [SU, AU],
    'almond': [AU], 'walnut': [AU], 'pecan': [AU], 'persimmon': [AU, WI], 'olive': [AU, WI], 'kiwi': [AU, WI],
    'orange': [WI, SP], 'lemon': [WI, SP], 'lime': [WI, SP], 'grapefruit': [WI, SP], 'kumquat': [WI, SP],
    # tropical and desert: no seasons
    'banana': [YR], 'coconut': [YR], 'mango': [YR], 'dragonfruit': [YR], 'starfruit': [YR], 'date': [YR],
    'avocado': [YR], 'cashew': [YR], 'nutmeg': [YR], 'pineapple': [YR], 'saguaro': [YR],
}
OTHER = {  # full block id -> seasons
    'expandeddelight:asparagus_crop': [SP], 'expandeddelight:chili_pepper_crop': [SU, AU],
    'expandeddelight:peanut_crop': [SU, AU], 'expandeddelight:sweet_potatoes_crop': [SU, AU],
    'brewery:barley_crop': [SP, SU], 'brewery:corn_crop': [SU, AU], 'brewery:hops_crop': [SU, AU], 'brewery:hops_crop_body': [SU, AU],
    'herbalbrews:coffee_plant': [SU, AU], 'herbalbrews:tea_plant': [SP, SU], 'herbalbrews:rooibos_plant': [SU],
    'herbalbrews:yerba_mate_plant': [SP, SU],
    'vinery:red_grape_bush': [SU, AU], 'vinery:white_grape_bush': [SU, AU], 'vinery:savanna_grape_bush_red': [SU, AU],
    'vinery:savanna_grape_bush_white': [SU, AU], 'vinery:taiga_grape_bush_red': [SU, AU], 'vinery:taiga_grape_bush_white': [SU, AU],
    'vinery:grapevine_stem': [SU, AU],
    'promenade:blueberry_bush': [SU, AU], 'regions_unexplored:salmonberry_bush': [SP, SU], 'regions_unexplored:duskmelon': [SU, AU],
}

mc, out = sys.argv[1], sys.argv[2]
blocks, items = set(), set()
for j in glob.glob(os.path.join(mc, 'mods', '*.jar')):
    try:
        z = zipfile.ZipFile(j)
    except Exception:
        continue
    for n in z.namelist():
        m = re.match(r'assets/([^/]+)/(blockstates|models/item)/([^/]+)\.json$', n)
        if m:
            (blocks if m.group(2) == 'blockstates' else items).add(m.group(1) + ':' + m.group(3))

crops = dict(('croptopia:%s_crop' % k, v) for k, v in C.items())
crops.update(OTHER)
tags = {s: ([], []) for s in (SP, SU, AU, WI, YR)}
missing = []
for b, seasons in sorted(crops.items()):
    if b not in blocks:
        missing.append(b)
        continue
    ns, name = b.split(':')
    base = re.sub(r'_(crop|plant|bush|stem|crop_body)$', '', name)
    item = next((ns + ':' + c for c in (base + '_seed', base + '_seeds', name) if ns + ':' + c in items), None)
    for s in seasons:
        tags[s][0].append(b)
        if item and item not in tags[s][1]:
            tags[s][1].append(item)

with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
    z.writestr('pack.mcmeta', json.dumps({'pack': {'pack_format': 15, 'description': 'Serene Seasons: crops of Croptopia, Let\'s Do, Expanded Delight'}}, ensure_ascii=False))
    for s, (bl, it) in tags.items():
        z.writestr('data/sereneseasons/tags/blocks/%s_crops.json' % s, json.dumps({'replace': False, 'values': [{'id': x, 'required': False} for x in bl]}, indent=1))
        z.writestr('data/sereneseasons/tags/items/%s_crops.json' % s, json.dumps({'replace': False, 'values': [{'id': x, 'required': False} for x in it]}, indent=1))
print({s: (len(b), len(i)) for s, (b, i) in tags.items()}, 'missing', missing)
