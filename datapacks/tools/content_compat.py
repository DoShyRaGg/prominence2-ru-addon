# content_compat.py (run from minecraft/): cross-mod glue for the content mods added on 2026-11-25.
# (Removed the same day as duplicates: Bewitchment - Enchanted already covers witchcraft, with an 88-quest chapter;
#  Numismatic Overhaul - it rewrites villager trades, which VillagersTradingPlus already owns for every profession.)
# Writes config/paxi/datapacks/Prominence_content_compat.zip:
#   - Create crushing for the ores Create has no recipe for: Spectrum gemstone ores (stone/deepslate/blackslag),
#     yields scaled like Create's own gem ores (drop x ~1.4, XP nugget, cobble byproduct);
#   - Bountiful: kill bounties for the new hostile mobs (Illager Invasion, Rotten Creatures);
#   - Create Ore Excavation: every vein type twice as frequent by area (design choice 2026-11-25): the mod's own vein
#     recipes are overridden with spacing and separation divided by sqrt(2) (128 -> 91 chunks, 256 -> 181, 512 -> 362),
#     everything else (salt, biomes, amounts) unchanged. Veins move to the new grid; none had been found yet.
# Every id is checked against the installed jars; recipes carry fabric:load_conditions on their mods.
import glob, json, os, re, sys, zipfile

MC = os.path.realpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
OUT = os.path.join(MC, 'config', 'paxi', 'datapacks', 'Prominence_content_compat.zip')


def known_items():
    ids = set(('minecraft:cobblestone', 'minecraft:cobbled_deepslate', 'minecraft:amethyst_shard'))
    for j in glob.glob(os.path.join(MC, 'mods', '*.jar')):
        try:
            z = zipfile.ZipFile(j)
        except Exception:
            continue
        for n in z.namelist():
            m = re.match(r'assets/([^/]+)/models/item/([^/]+)\.json$', n)
            if m:
                ids.add('%s:%s' % m.groups())
    return ids


def entity_ids():
    ids = set()
    for j in glob.glob(os.path.join(MC, 'mods', '*.jar')):
        try:
            z = zipfile.ZipFile(j)
        except Exception:
            continue
        for n in z.namelist():
            if re.match(r'assets/[^/]+/lang/en_us\.json$', n):
                try:
                    d = json.loads(z.read(n).decode('utf-8-sig'), strict=False)
                except Exception:
                    continue
                for k in d:
                    m = re.match(r'entity\.([a-z0-9_]+)\.([a-z0-9_]+)$', k)
                    if m:
                        ids.add('%s:%s' % m.groups())
    return ids


# ore -> (output, base count, extra-count chance, byproduct)
SPECTRUM_GEMS = {'amethyst': 'minecraft:amethyst_shard', 'topaz': 'spectrum:topaz_shard', 'citrine': 'spectrum:citrine_shard',
                 'onyx': 'spectrum:onyx_shard', 'moonstone': 'spectrum:moonstone_shard', 'shimmerstone': 'spectrum:shimmerstone_gem'}
STONES = {'': ('minecraft:cobblestone', 2, 0.75, 350), 'deepslate_': ('minecraft:cobbled_deepslate', 3, 0.25, 450),
          'blackslag_': ('spectrum:cobbled_blackslag', 3, 0.25, 450)}
CRUSH = {}
for g, out in SPECTRUM_GEMS.items():
    for pre, (cob, n, extra, t) in STONES.items():
        CRUSH['spectrum:%s%s_ore' % (pre, g)] = (out, n, extra, cob, t)
for pre, (cob, n, extra, t) in STONES.items():
    CRUSH['spectrum:%sazurite_ore' % pre] = ('spectrum:raw_azurite', 1, 0.75 if not pre else 0.5, cob, t)
    CRUSH['spectrum:%smalachite_ore' % pre] = ('spectrum:raw_malachite', 2, 0.25 if not pre else 0.5, cob, t)

# kill bounties: (entity, unitWorth (zombie 250, creeper 550 in Bountiful's own pool), timeMult)
KILLS = [('rottencreatures:burned', 320, 6), ('rottencreatures:frostbitten', 320, 6), ('rottencreatures:swampy', 320, 6),
         ('rottencreatures:mummy', 380, 6), ('rottencreatures:undead_miner', 380, 6), ('rottencreatures:glacial_hunter', 450, 7),
         ('rottencreatures:zap', 450, 7),
         ('illagerinvasion:basher', 650, 7), ('illagerinvasion:provoker', 700, 7), ('illagerinvasion:marauder', 650, 7),
         ('illagerinvasion:inquisitor', 900, 8), ('illagerinvasion:firecaller', 900, 8), ('illagerinvasion:sorcerer', 900, 8),
         ('illagerinvasion:alchemist', 750, 8)]


def main():
    items, ents = known_items(), entity_ids()
    bad = []
    with zipfile.ZipFile(OUT, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('pack.mcmeta', json.dumps({'pack': {'pack_format': 15, 'description': 'Prominence: совместимость новых модов (2026-11-25)'}},
                                             ensure_ascii=False))
        n = 0
        for ore, (out, cnt, extra, cob, t) in sorted(CRUSH.items()):
            miss = [i for i in (ore, out, cob) if i not in items]
            if miss:
                bad.append((ore, miss)); continue
            mod = ore.split(':')[0]
            res = [{'item': out, 'count': cnt} if cnt > 1 else {'item': out}, {'item': out, 'chance': extra},
                   {'item': 'create:experience_nugget', 'chance': 0.75}, {'item': cob, 'chance': 0.125}]
            z.writestr('data/prominence_compat/recipes/crushing/%s.json' % ore.split(':')[1], json.dumps({
                'fabric:load_conditions': [{'condition': 'fabric:all_mods_loaded', 'values': ['create', mod]}],
                'type': 'create:crushing', 'ingredients': [{'item': ore}], 'processingTime': t, 'results': res}, indent=1))
            n += 1
        content = {}
        for e, worth, tm in KILLS:
            if e not in ents:
                bad.append((e, 'entity')); continue
            content['prominence_kill_' + e.split(':')[1]] = {'type': 'entity', 'timeMult': float(tm), 'content': e,
                                                            'amount': {'min': 1, 'max': 4}, 'unitWorth': worth, 'weightMult': 0.15}
        z.writestr('data/bountiful/bounty_pools/prominence/_all_objs.json', json.dumps(
            {'requires': ['illagerinvasion', 'rottencreatures'], 'content': content}, indent=1))
        coe = zipfile.ZipFile(glob.glob(os.path.join(MC, 'mods', 'createoreexcavation-*.jar'))[0])
        veins = []
        for name in sorted(coe.namelist()):
            if re.match(r'data/createoreexcavation/recipes/ore_vein_type/[^/]+\.json$', name):
                d = json.loads(coe.read(name))
                pl = d['placement']
                old_sp = pl['spacing']
                pl['spacing'] = max(2, round(pl['spacing'] / 2 ** 0.5))
                pl['separation'] = min(pl['spacing'] - 1, max(1, round(pl['separation'] / 2 ** 0.5)))
                z.writestr(name, json.dumps(d, indent=1))
                veins.append('%s %d->%d' % (name.split('/')[-1][:-5], old_sp, pl['spacing']))
    print('crushing recipes', n, '| kill bounties', len(content), '| problems', bad)
    print('COE veins', len(veins), ', '.join(veins))


main()
