# alloy_ores.py: Alloy Forge recipes for the ores it doesn't take, or takes badly -> config/paxi/datapacks/Prominence_alloy_ores.zip
# (2026-11-24, goal: more ores usable in the multiblock forge; the lists come from a survey of the ores in the mods
# of the pack).
#
# Alloy Forgery 2.1.2 has its own recipes for iron/gold/copper and the common modded metals (ore -> 2/3/4 ingots by forge tier,
# 2 raw -> 3/4 ingots) and adapts every minecraft:blasting recipe by itself (BlastFurnaceRecipeAdapter), but only as 1 item
# (2 at tier 3+): lapis or redstone ore gave 1 lapis / redstone, Ad Astra / Eldritch End / BetterEnd / Mythic Upgrades metal ores
# 1 ingot. Ores with no blasting recipe at all (Tech Reborn gems and dusts, BetterNether / BetterEnd ores, Powah, Things,
# Soulslike Weaponry, MI salt) didn't go in at all. An explicit recipe replaces the adapted one: the adapter skips every input
# an existing forge recipe already accepts.
#
# Format (AlloyForgeRecipeSerializer): every input is an object with "item" or "tag" (+ "count"), no lists, and an unknown item
# fails the recipe. So each material gets its own item tag prominence_alloy:ores/<name> with "required": false entries (all
# stone / deepslate / dimension variants in one recipe, missing mods just drop out), and the recipe loads only when that tag is
# populated and the output's mod is present.
#
# Yields per forge tier (1 / 2 / 3+), a = items the ore drops without Fortune (loot tables; BCLib ores: constructor min/max):
#   metal ore -> ingots 2/3/4 (Alloy Forgery's iron);  2 raw -> 3/4/4 ingots (its raw iron);  2 raw blocks -> 2/2/3 blocks;
#   gem / dust ore -> round(a) / round(1.5a) / round(2a)  (a = 1: 1/2/2, never above Tech Reborn's grinder: 2 per ore);
#   ore dropping a raw items (Powah, cincinnasite shards) -> smelted item a*2/3/4 for a = 1, a*1.5/2/2.5 above.
# Every recipe starts at forge tier 1 and pays more on higher tiers (forges: bricks, stone and deepslate bricks = 1; polished
# blackstone, prismarine = 2; end stone bricks = 3): the blasting recipes the adapter made were tier 1, and an explicit recipe
# switches the adapted one off, so a higher minimum would have locked tier-1 forges out of ores they took before. Fuel 5/tick.
# Left out on purpose: coal ore (Alloy Forgery blacklists its blasting recipe), MI uranium / monazite and Create New Age thorium
# (no smelting by design, their machines process them), Create Ore Excavation raw gems (Create cuts them 1:1; drills are
# endless), Things radiant_ore (assets only, not registered).
import os, sys, re, json, zipfile, glob, math

MC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(MC, 'config', 'paxi', 'datapacks', 'Prominence_alloy_ores.zip')
NS = 'prominence_alloy'


def rhu(x):
    return int(math.floor(x + 0.5))


def gem(a):
    c1 = max(1, rhu(a)); c2 = max(c1, rhu(a * 1.5)); c3 = max(c2, rhu(a * 2))
    return c1, c2, c3


def rawdrop(a):
    m = (2, 3, 4) if a <= 1 else (1.5, 2, 2.5)
    return tuple(max(1, rhu(a * k)) for k in m)


METAL = (2, 3, 4)
RAW = (3, 4, 4)        # per 2 raw
RAW_BLOCK = (2, 2, 3)  # per 2 raw blocks
# name: (inputs (items or '#tags'), output, counts (t1, t2, t3+), min tier, input count, note)
M = {
    # vanilla gem ores and every modded variant in the same c: tag (Ad Astra Mars / Venus / Glacio, MI quartz)
    'diamond': (['#c:diamond_ores'], 'minecraft:diamond', gem(1), 1, 1),
    'emerald': (['#c:emerald_ores'], 'minecraft:emerald', gem(1), 1, 1),
    'lapis': (['#c:lapis_ores'], 'minecraft:lapis_lazuli', gem(6.5), 1, 1),
    'redstone': (['#c:redstone_ores'], 'minecraft:redstone', gem(4.5), 1, 1),
    'quartz': (['#c:quartz_ores'], 'minecraft:quartz', gem(1), 1, 1),
    # BetterNether (BCLib ore blocks: drops 3-6 lapis, 1-3 redstone, 1-2 ruby, 1-3 cincinnasite shards)
    'nether_lapis': (['betternether:nether_lapis_ore'], 'minecraft:lapis_lazuli', gem(4.5), 1, 1),
    'nether_redstone': (['betternether:nether_redstone_ore'], 'minecraft:redstone', gem(2), 1, 1),
    'nether_ruby': (['betternether:nether_ruby_ore'], 'betternether:nether_ruby', gem(1.5), 1, 1),
    'cincinnasite': (['betternether:cincinnasite_ore'], 'betternether:cincinnasite_ingot', rawdrop(2), 1, 1),
    # BetterEnd (1-3 ender shards, 1-2 raw amber, thallasium ore -> thallasium_raw)
    'ender': (['betterend:ender_ore'], 'betterend:ender_shard', gem(2), 1, 1),
    'amber': (['betterend:amber_ore'], 'betterend:raw_amber', gem(1.5), 1, 1),
    'thallasium': (['betterend:thallasium_ore'], 'betterend:thallasium_ingot', METAL, 1, 1),
    'raw_thallasium': (['betterend:thallasium_raw'], 'betterend:thallasium_ingot', RAW, 1, 2),
    # Tech Reborn (ruby / sapphire / peridot drop 1-2 gems, dust ores 1 dust; galena / sheldonite drop themselves)
    'tr_ruby': (['techreborn:ruby_ore', 'techreborn:deepslate_ruby_ore'], 'techreborn:ruby_gem', gem(1.5), 1, 1),
    'tr_sapphire': (['techreborn:sapphire_ore', 'techreborn:deepslate_sapphire_ore'], 'techreborn:sapphire_gem', gem(1.5), 1, 1),
    'tr_galena': (['techreborn:galena_ore', 'techreborn:deepslate_galena_ore'], 'techreborn:galena_dust', gem(1), 1, 1),
    'tr_pyrite': (['techreborn:pyrite_ore'], 'techreborn:pyrite_dust', gem(1), 1, 1),
    'tr_cinnabar': (['techreborn:cinnabar_ore'], 'techreborn:cinnabar_dust', gem(1), 1, 1),
    'tr_sphalerite': (['techreborn:sphalerite_ore'], 'techreborn:sphalerite_dust', gem(1), 1, 1),
    'tr_peridot': (['techreborn:peridot_ore', 'techreborn:deepslate_peridot_ore'], 'techreborn:peridot_gem', gem(1.5), 1, 1),
    'tr_sodalite': (['techreborn:sodalite_ore', 'techreborn:deepslate_sodalite_ore'], 'techreborn:sodalite_dust', gem(1), 1, 1),
    'tr_sheldonite': (['techreborn:sheldonite_ore', 'techreborn:deepslate_sheldonite_ore'], 'techreborn:platinum_ingot', METAL, 1, 1),
    # Modern Industrialization salt
    'mi_salt': (['modern_industrialization:salt_ore', 'modern_industrialization:deepslate_salt_ore'], 'modern_industrialization:salt_dust', gem(1), 1, 1),
    # Powah uraninite: poor / normal / dense ores drop 1 / 2 / 4 uraninite_raw
    'uraninite_poor': (['powah:uraninite_ore_poor', 'powah:deepslate_uraninite_ore_poor'], 'powah:uraninite', rawdrop(1), 1, 1),
    'uraninite': (['powah:uraninite_ore', 'powah:deepslate_uraninite_ore'], 'powah:uraninite', rawdrop(2), 1, 1),
    'uraninite_dense': (['powah:uraninite_ore_dense', 'powah:deepslate_uraninite_ore_dense'], 'powah:uraninite', rawdrop(4), 1, 1),
    # Things, Soulslike Weaponry
    'gleaming': (['things:gleaming_ore', 'things:deepslate_gleaming_ore'], 'things:gleaming_powder', gem(1), 1, 1),
    'moonstone': (['soulsweapons:moonstone_ore', 'soulsweapons:moonstone_ore_deepslate'], 'soulsweapons:moonstone', gem(1), 1, 1),
    'verglas': (['soulsweapons:verglas_ore', 'soulsweapons:verglas_ore_deepslate'], 'soulsweapons:verglas', gem(1), 1, 1),
    # Ad Astra
    'desh': (['ad_astra:moon_desh_ore', 'ad_astra:deepslate_desh_ore'], 'ad_astra:desh_ingot', METAL, 1, 1),
    'raw_desh': (['ad_astra:raw_desh'], 'ad_astra:desh_ingot', RAW, 1, 2),
    'ostrum': (['ad_astra:mars_ostrum_ore', 'ad_astra:deepslate_ostrum_ore'], 'ad_astra:ostrum_ingot', METAL, 1, 1),
    'raw_ostrum': (['ad_astra:raw_ostrum'], 'ad_astra:ostrum_ingot', RAW, 1, 2),
    'calorite': (['ad_astra:venus_calorite_ore', 'ad_astra:deepslate_calorite_ore'], 'ad_astra:calorite_ingot', METAL, 1, 1),
    'raw_calorite': (['ad_astra:raw_calorite'], 'ad_astra:calorite_ingot', RAW, 1, 2),
    # gem ores the adapter took as 1/1/2: one rule for every gem ore (each drops 1 without Fortune)
    'mu_ametrine': (['mythicupgrades:ametrine_ore'], 'mythicupgrades:ametrine', gem(1), 1, 1),
    'mu_aquamarine': (['mythicupgrades:aquamarine_ore', 'mythicupgrades:deepslate_aquamarine_ore'], 'mythicupgrades:aquamarine', gem(1), 1, 1),
    'mu_jade': (['mythicupgrades:jade_ore'], 'mythicupgrades:jade', gem(1), 1, 1),
    'mu_peridot': (['mythicupgrades:peridot_ore', 'mythicupgrades:deepslate_peridot_ore'], 'mythicupgrades:peridot', gem(1), 1, 1),
    'mu_ruby': (['mythicupgrades:ruby_ore'], 'mythicupgrades:ruby', gem(1), 1, 1),
    'mu_sapphire': (['mythicupgrades:sapphire_ore'], 'mythicupgrades:sapphire', gem(1), 1, 1),
    'mu_topaz': (['mythicupgrades:topaz_ore', 'mythicupgrades:deepslate_topaz_ore'], 'mythicupgrades:topaz', gem(1), 1, 1),
    'ice_shard': (['ad_astra:moon_ice_shard_ore', 'ad_astra:mars_ice_shard_ore', 'ad_astra:glacio_ice_shard_ore', 'ad_astra:deepslate_ice_shard_ore'],
                  'ad_astra:ice_shard', gem(1), 1, 1),
    'moon_cheese': (['ad_astra:moon_cheese_ore'], 'ad_astra:cheese', gem(1), 1, 1),
    # Eldritch End, Mythic Upgrades
    'etyr': (['eldritch_end:etyr_ore'], 'eldritch_end:etyr_ingot', METAL, 1, 1),
    'raw_etyr': (['eldritch_end:raw_etyr'], 'eldritch_end:etyr_ingot', RAW, 1, 2),
    'necoium': (['mythicupgrades:necoium_ore'], 'mythicupgrades:necoium_ingot', METAL, 1, 1),
    'raw_necoium': (['mythicupgrades:raw_necoium'], 'mythicupgrades:necoium_ingot', RAW, 1, 2),
    'raw_necoium_block': (['mythicupgrades:raw_necoium_block'], 'mythicupgrades:necoium_block', RAW_BLOCK, 1, 2),
    # 2026-11-25 Spectrum gemstone ores (stone, deepslate, blackslag): 1-3 shards like the drop, raw azurite 1, raw malachite 1.5
    'sp_amethyst': (['spectrum:amethyst_ore', 'spectrum:deepslate_amethyst_ore', 'spectrum:blackslag_amethyst_ore'], 'minecraft:amethyst_shard', gem(2), 1, 1),
    'sp_topaz': (['spectrum:topaz_ore', 'spectrum:deepslate_topaz_ore', 'spectrum:blackslag_topaz_ore'], 'spectrum:topaz_shard', gem(2), 1, 1),
    'sp_citrine': (['spectrum:citrine_ore', 'spectrum:deepslate_citrine_ore', 'spectrum:blackslag_citrine_ore'], 'spectrum:citrine_shard', gem(2), 1, 1),
    'sp_onyx': (['spectrum:onyx_ore', 'spectrum:deepslate_onyx_ore', 'spectrum:blackslag_onyx_ore'], 'spectrum:onyx_shard', gem(2), 1, 1),
    'sp_moonstone': (['spectrum:moonstone_ore', 'spectrum:deepslate_moonstone_ore', 'spectrum:blackslag_moonstone_ore'], 'spectrum:moonstone_shard', gem(2), 1, 1),
    'sp_shimmerstone': (['spectrum:shimmerstone_ore', 'spectrum:deepslate_shimmerstone_ore', 'spectrum:blackslag_shimmerstone_ore'], 'spectrum:shimmerstone_gem', gem(2), 1, 1),
    'sp_azurite': (['spectrum:azurite_ore', 'spectrum:deepslate_azurite_ore', 'spectrum:blackslag_azurite_ore'], 'spectrum:raw_azurite', gem(1), 1, 1),
    'sp_malachite': (['spectrum:malachite_ore', 'spectrum:deepslate_malachite_ore', 'spectrum:blackslag_malachite_ore'], 'spectrum:raw_malachite', gem(1.5), 1, 1),
}
BCLIB = ('betternether', 'betterend')  # item models generated in code: lang keys prove the item


def known_items():
    """item ids of every mod jar: item models, plus lang keys for BCLib mods"""
    items = set()
    for jar in glob.glob(os.path.join(MC, 'mods', '*.jar')):
        try:
            z = zipfile.ZipFile(jar)
        except Exception:
            continue
        for n in z.namelist():
            m = re.match(r'^assets/([^/]+)/models/item/([^/]+)\.json$', n)
            if m:
                items.add('%s:%s' % (m[1], m[2]))
            elif re.match(r'^assets/(%s)/lang/en_us\.json$' % '|'.join(BCLIB), n):
                for k in json.loads(z.read(n).decode('utf-8-sig')):
                    m = re.match(r'^(item|block)\.([a-z_]+)\.([a-z0-9_]+)$', k)
                    if m:
                        items.add('%s:%s' % (m[2], m[3]))
    return items


def recipe(name, out, counts, tier, n):
    tag = '%s:ores/%s' % (NS, name)
    ing = {'tag': tag}
    if n > 1:
        ing['count'] = n
    conds = [{'condition': 'fabric:item_tags_populated', 'values': [tag]}]
    if not out.startswith('minecraft:'):
        conds.insert(0, {'condition': 'fabric:all_mods_loaded', 'values': [out.split(':')[0]]})
    c = {1: counts[0], 2: counts[1], 3: counts[2]}
    r = {'type': 'alloy_forgery:forging', 'fabric:load_conditions': conds, 'inputs': [ing],
         'output': {'id': out, 'count': c[tier]}, 'min_forge_tier': tier, 'fuel_per_tick': 5 * tier}
    ov = {}
    if tier == 1:
        ov['2'] = {'id': out, 'count': c[2]}
    if tier <= 2:
        ov['3+'] = {'id': out, 'count': c[3]}
    if ov:
        r['overrides'] = ov
    return r


def main():
    items = known_items()
    missing = []
    for name, (ins, out, counts, tier, n) in M.items():
        for i in ins + [out]:
            if not i.startswith(('#', 'minecraft:')) and i not in items:
                missing.append('%s: %s' % (name, i))
    if missing:
        sys.exit('unknown items:\n  ' + '\n  '.join(missing))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with zipfile.ZipFile(OUT, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('pack.mcmeta', json.dumps({'pack': {'pack_format': 15, 'description': 'Prominence: руды в плавильне (Alloy Forge)'}},
                                             ensure_ascii=False, indent=1))
        for name, (ins, out, counts, tier, n) in M.items():
            tag = {'replace': False, 'values': [{'id': i, 'required': False} for i in ins]}
            z.writestr('data/%s/tags/items/ores/%s.json' % (NS, name), json.dumps(tag, ensure_ascii=False, indent=1))
            z.writestr('data/%s/recipes/ores/%s.json' % (NS, name), json.dumps(recipe(name, out, counts, tier, n), ensure_ascii=False, indent=1))
    print('wrote %s: %d materials, %d ore items' % (OUT, len(M), sum(len(v[0]) for v in M.values())))
    for name, (ins, out, counts, tier, n) in M.items():
        print('  %-18s tier %d  %s%-44s -> %-36s %s' % (name, tier, '%dx ' % n if n > 1 else '', ', '.join(i.split(':')[1] if not i.startswith('#') else i for i in ins)[:44], out, '/'.join(map(str, counts[tier - 1:]))))


if __name__ == '__main__':
    main()
