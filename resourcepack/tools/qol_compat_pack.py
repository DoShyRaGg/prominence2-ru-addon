# qol_compat_pack.py <out.zip>: Paxi datapack with Right Click Harvest compat for this pack.
# - blacklist: crops whose replant (default state at age 0) would drop the rope/stick they grow on or
#   break their upper half; Farmer's Delight's own right-click picking handles the tomato vines.
# - hoe tiers: modded hoes missing from RCH's tags, so they harvest in a radius.
import json, sys, zipfile

TAGS = {
    'blocks/blacklist': ['farmersdelight:tomatoes', 'supplementaries:rope_tomatoes', 'supplementaries:stick_tomatoes',
                         'supplementaries:flax'],
    'items/low_tier_hoes': ['botania:manasteel_hoe', 'oxidized:rose_gold_hoe', 'techreborn:bronze_hoe'],
    'items/mid_tier_hoes': ['botania:elementium_hoe', 'soulsweapons:moonstone_hoe', 'techreborn:ruby_hoe',
                            'techreborn:sapphire_hoe', 'techreborn:peridot_hoe'],
}

with zipfile.ZipFile(sys.argv[1], 'w', zipfile.ZIP_DEFLATED) as z:
    z.writestr('pack.mcmeta', json.dumps({'pack': {'pack_format': 15, 'description': 'Prominence: compat for Right Click Harvest'}}))
    for path, ids in TAGS.items():
        z.writestr('data/rightclickharvest/tags/%s.json' % path,
                   json.dumps({'replace': False, 'values': [{'id': i, 'required': False} for i in ids]}, indent=1))
print('tags', {k: len(v) for k, v in TAGS.items()})
