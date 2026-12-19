# tacz_loot_targets.py: which structure chests get which period-gun loot theme (used by tacz_loot.py).
# Every chest loot table of the pack (mods, nested jars, Paxi datapacks, vanilla) goes through RULES: the first
# matching regex wins; None = deliberately no guns. A table no rule matches is reported, so a new structure mod shows
# up in tacz_loot.py's output instead of silently getting nothing.
#
# Themes (chances in tacz_loot.py): frontier = homes and camps of settlers and hunters; supply = barrels, storage,
# supply crates (mostly ammo); smithy = blacksmiths, forges, armorers; military(_t) = outposts, forts, barracks,
# bandits (_t = treasure / armory); ruins(_t) = temples, tombs, crypts, old dungeons; pirate(_t) = ships, coasts,
# buried treasure; tavern = pubs and inns; mine(_t) = mines; rare(_t) = strongholds, mansions, palaces, keeps,
# ancient cities, hidden village treasure; wonder = the rarest vanilla treasure (CoD zombies wonder weapons).
# Not themed: other dimensions (Nether, End, Ad Astra, Mine Cells, Deeper and Darker's Otherside), boss and magic towers, kitchens, farms,
# libraries, potion and enchanting rooms, archaeology, and "inject" tables other mods merge into vanilla ones.
import glob, io, json, os, re, zipfile

EXCLUDED_NAMESPACES = {
    'artifacts', 'farmersdelight', 'endrem', 'more_armor_trims', 'supplementaries', 'brewery', 'lootr', 'ae2', 'zenith',
    'bosses_of_mass_destruction', 'archon', 'soulsweapons', 'minecells', 'betterend', 'betternether', 'mes', 'ad_astra',
    'lootintegrations', 'prominence_tacz', 'betteroceanmonuments', 'betterwitchhuts', 'promenade', 'twigs', 'derelict',
    'paladins', 'wizards', 'jewelry', 'chefsdelight', 'archers', 'friendsandfoes',
    'deeperdarker', 'pv',  # Deeper and Darker + Dungeons and Villages addon: the Otherside dimension (2026-11-25)
    # 2026-11-25 content mods: other dimensions (Bumblezone, Spectrum's Deeper Down and its lore structures), magic towers, inject tables
    'the_bumblezone', 'spectrum', 'arcanuscontinuum', 'bewitchment',
    'mns', 'mfr',  # Prominence 4.2.0: Moog's Nether Structures and Fortress Reimagined (the Nether is not themed)
}
# artifacts:chests/campsite_chest is the one artifacts table that is a real structure chest (underground campsites)
SPECIAL = {'artifacts:chests/campsite_chest': 'supply'}

X = None  # no guns
RULES = [
    (r':blocks/', X),  # block drops (the chest block itself)
    # --- vanilla ---
    (r'^minecraft:chests/village/village_(plains|taiga|savanna|desert|snowy|jungle|swamp)_house$', 'frontier'),
    (r'^minecraft:chests/village/village_(weaponsmith|armorer|toolsmith)$', 'smithy'),
    (r'^minecraft:chests/village/village_fletcher$', 'frontier'),
    (r'^minecraft:chests/village/', X),
    (r'^minecraft:chests/igloo_chest$', 'frontier'),
    (r'^minecraft:chests/pillager_outpost$', 'military'),
    (r'^minecraft:chests/(desert_pyramid|jungle_temple|simple_dungeon|underwater_ruin_big)$', 'ruins'),
    (r'^minecraft:chests/abandoned_mineshaft$', 'mine'),
    (r'^minecraft:chests/shipwreck_supply$', 'pirate'),
    (r'^minecraft:chests/(shipwreck_treasure|buried_treasure)$', 'pirate_t'),
    (r'^minecraft:chests/(stronghold_corridor|stronghold_crossing|ancient_city)$', 'rare'),
    (r'^minecraft:chests/woodland_mansion$', 'rare_t'),
    # wonder is a second pool on top of the theme above (tacz_loot.WONDER), these are the wonder-only tables
    (r'^minecraft:chests/(stronghold_library|end_city_treasure|bastion_treasure)$', 'wonder'),
    (r'^minecraft:chests/(ruined_portal|nether_bridge|bastion_|spawn_bonus|shipwreck_map|jungle_temple_dispenser|ancient_city_ice_box|underwater_ruin_small)', X),
    # illager mansion mod (minecraft namespace)
    (r'^minecraft:chests/illager_mansion/(secret_room|ancient_city_raid_chest)$', 'military_t'),
    (r'^minecraft:chests/illager_mansion/(pillager_chest|vindicator_chest|evoker_chest|smithing_room)$', 'military'),
    (r'^minecraft:chests/illager_mansion/generic$', 'supply'),
    (r'^minecraft:chests/illager_mansion/', X),
    (r'^minecraft:chests/nether_fortress/', X),
    (r'^minecraft:loot$', X),
    # --- Integrated Villages ---
    (r'^integrated_villages:chests/pirate_village/pirate_village(_bedroom|_leatherworker)?$', 'pirate'),
    (r'^integrated_villages:chests/pirate_village/pirate_village_treasure$', 'pirate_t'),
    (r'^integrated_villages:chests/tavern_village/tavern_village$', 'tavern'),
    (r'^integrated_villages:.*_(blacksmith|armorer)$', 'smithy'),
    (r'^integrated_villages:.*_treasure$', 'rare'),
    (r'^integrated_villages:.*_tomb$', 'ruins'),
    (r'^integrated_villages:.*_create$', 'supply'),
    (r'^integrated_villages:chests/(\w+)/\1(_bedroom|_fletcher|_leatherworker)?$', 'frontier'),
    (r'^integrated_villages:', X),  # kitchens, libraries, clerics, farms, shepherds, masons, fishermen, cartographers, butchers
    # --- When Dungeons Arise ---
    # barrels only where people with guns would keep supplies (not monastery, bathhouse, aviary, mushroom houses...)
    (r'^dungeons_arise:chests/(bandit_towers|bandit_village|illager_corsair|illager_fort|illager_galley|illager_windmill|greenwood_pub|'
     r'mining_system|scorched_mines|small_prairie_house|undead_pirate_ship|jungle_tree_house|heavenly_conqueror|heavenly_rider)/\w+_barrels\w*$', 'supply'),
    (r'^dungeons_arise:chests/abandoned_temple/abandoned_temple_top$', 'ruins_t'),
    (r'^dungeons_arise:chests/abandoned_temple/abandoned_temple_entrance$', 'ruins'),
    (r'^dungeons_arise:chests/bandit_(towers|village)/bandit_\w+_(normal|rooms|tents)$', 'military'),
    (r'^dungeons_arise:chests/bandit_(towers|village)/bandit_\w+_supply$', 'supply'),
    (r'^dungeons_arise:chests/bandit_towers/bandit_towers_treasure$', 'military_t'),
    (r'^dungeons_arise:chests/foundry/foundry_(normal|passage_exterior|passage_normal)$', 'smithy'),
    (r'^dungeons_arise:chests/foundry/foundry_treasure$', 'military_t'),
    (r'^dungeons_arise:chests/foundry/foundry_(chains|lava_pit)$', 'supply'),
    (r'^dungeons_arise:chests/greenwood_pub/greenwood_pub_normal$', 'tavern'),
    (r'^dungeons_arise:chests/heavenly_\w+/heavenly_\w+_treasure$', 'rare_t'),
    (r'^dungeons_arise:chests/heavenly_\w+/heavenly_\w+_(normal|supply)$', 'supply'),
    (r'^dungeons_arise:chests/illager_campsite/illager_campsite_(supply|tent)$', 'military'),
    (r'^dungeons_arise:chests/illager_(corsair|galley)/illager_\w+_supply$', 'pirate'),
    (r'^dungeons_arise:chests/illager_(corsair|galley)/illager_\w+_treasure$', 'pirate_t'),
    (r'^dungeons_arise:chests/illager_fort/illager_fort_normal$', 'military'),
    (r'^dungeons_arise:chests/illager_fort/illager_fort_treasure$', 'military_t'),
    (r'^dungeons_arise:chests/illager_windmill/illager_windmill_treasure$', 'military'),
    (r'^dungeons_arise:chests/infested_temple/infested_temple_room_forge$', 'smithy'),
    (r'^dungeons_arise:chests/infested_temple/infested_temple_room_(normal|table)$', 'ruins'),
    (r'^dungeons_arise:chests/infested_temple/infested_temple_room_supply$', 'supply'),
    (r'^dungeons_arise:chests/infested_temple/infested_temple_top_treasure$', 'ruins_t'),
    (r'^dungeons_arise:chests/jungle_tree_house/jungle_tree_house_normal$', 'frontier'),
    (r'^dungeons_arise:chests/jungle_tree_house/jungle_tree_house_treasure$', 'ruins_t'),
    (r'^dungeons_arise:chests/keep_kayra/keep_kayra_normal$', 'rare'),
    (r'^dungeons_arise:chests/keep_kayra/keep_kayra_treasure$', 'rare_t'),
    (r'^dungeons_arise:chests/lighthouse/lighthouse_top$', 'pirate'),
    (r'^dungeons_arise:chests/mechanical_nest/mechanical_nest_equipment$', 'smithy'),
    (r'^dungeons_arise:chests/mechanical_nest/mechanical_nest_(normal|supply)$', 'supply'),
    (r'^dungeons_arise:chests/mechanical_nest/mechanical_nest_treasure$', 'military_t'),
    (r'^dungeons_arise:chests/merchant_campsite/merchant_campsite_supply$', 'supply'),
    (r'^dungeons_arise:chests/merchant_campsite/merchant_campsite_tent$', 'frontier'),
    (r'^dungeons_arise:chests/mines_treasure_(small|medium)$', 'mine'),
    (r'^dungeons_arise:chests/mines_treasure_big$', 'mine_t'),
    (r'^dungeons_arise:chests/mining_system/mining_system_treasure$', 'mine_t'),
    (r'^dungeons_arise:chests/mushroom_mines/mushroom_mines_(tools|treasure)$', 'mine'),
    (r'^dungeons_arise:chests/plague_asylum/plague_asylum_normal$', 'ruins'),
    (r'^dungeons_arise:chests/plague_asylum/plague_asylum_storage$', 'supply'),
    (r'^dungeons_arise:chests/plague_asylum/plague_asylum_treasure$', 'ruins_t'),
    (r'^dungeons_arise:chests/scorched_mines/scorched_mines_(housing|hub|normal)$', 'mine'),
    (r'^dungeons_arise:chests/scorched_mines/scorched_mines_treasure$', 'mine_t'),
    (r'^dungeons_arise:chests/shiraz_palace/shiraz_palace_(elite|treasure)$', 'rare_t'),
    (r'^dungeons_arise:chests/shiraz_palace/shiraz_palace_(normal|rooms|towers)$', 'rare'),
    (r'^dungeons_arise:chests/shiraz_palace/shiraz_palace_supply$', 'supply'),
    (r'^dungeons_arise:chests/small_blimp/small_blimp_treasure$', 'rare'),
    (r'^dungeons_arise:chests/small_prairie_house/small_prairie_house_normal$', 'frontier'),
    (r'^dungeons_arise:chests/small_prairie_house/small_prairie_house_ruined$', 'ruins'),
    (r'^dungeons_arise:chests/thornborn_towers/thornborn_towers_top_treasure$', 'rare'),
    (r'^dungeons_arise:chests/undead_pirate_ship/undead_pirate_ship_supply$', 'pirate'),
    (r'^dungeons_arise:chests/undead_pirate_ship/undead_pirate_ship_treasure$', 'pirate_t'),
    (r'^dungeons_arise:', X),  # aviary, bathhouse, gardens, libraries, monastery, mushrooms, maps, enchants, cells...
    # --- Dungeons and Taverns (nova_structures) ---
    (r'^nova_structures:chests/badland_miner_outpost$', 'mine'),
    (r'^nova_structures:chests/badland_miner_outpost_forge$', 'smithy'),
    (r'^nova_structures:chests/badland_miner_outpost_towers$', 'military'),
    (r'^nova_structures:chests/creeping_crypt/', 'ruins'),
    (r'^nova_structures:chests/desert_ruins/desert_ruin_(grave|house)$', 'ruins'),
    (r'^nova_structures:chests/desert_ruins/desert_ruin_(lesser_treasure|main_temple)$', 'ruins_t'),
    (r'^nova_structures:chests/dungeon_\d$', 'ruins'),
    (r'^nova_structures:chests/firewatch_tower$', 'frontier'),
    (r'^nova_structures:chests/hamlet/hamlet$', 'frontier'),
    (r'^nova_structures:chests/hamlet/hamlet_tresure$', 'rare'),
    (r'^nova_structures:chests/illager_camp$', 'military'),
    (r'^nova_structures:chests/illager_hideout_(weaponry|tresure|heart_loot)$', 'military_t'),
    (r'^nova_structures:chests/illager_hideout_lesser_tresure$', 'military'),
    (r'^nova_structures:chests/illager_hideout_(random|utility)$', 'supply'),
    (r'^nova_structures:chests/jungle_ruins/jungle_ruins_main_temple$', 'ruins_t'),
    (r'^nova_structures:chests/mining_supply$', 'mine'),
    (r'^nova_structures:chests/pillager_outpost_treasure$', 'military_t'),
    (r'^nova_structures:chests/ruin_loot_master$', 'ruins'),
    (r'^nova_structures:chests/stray_fort_(archer|loot_generic)$', 'military'),
    (r'^nova_structures:chests/stray_fort_tresure$', 'military_t'),
    (r'^nova_structures:chests/undead_crypts_grave$', 'ruins'),
    (r'^nova_structures:', X),  # nether structures, conduit ruins, witch villa, tavern quest rewards, food/water supply
    # --- Simply Houses ---
    (r'^simply_houses:chests/forest_chapel/', X),
    (r'^simply_houses:.*_barrels$', 'supply'),
    (r'^simply_houses:chests/forest_fort/forest_fort_normal$', 'military'),
    (r'^simply_houses:chests/(plains|taiga)_house/\w+_normal$', 'frontier'),
    (r'^simply_houses:chests/taiga_woodcutter/taiga_woodcutter_(normal|treasure)$', 'frontier'),
    (r'^simply_houses:chests/plains_mansion/plains_mansion_normal$', 'rare'),
    (r'^simply_houses:chests/plains_mansion/plains_mansion_treasure$', 'rare_t'),
    (r'^simply_houses:chests/taiga_forge/taiga_forge_normal$', 'smithy'),
    (r'^simply_houses:chests/taiga_inn/taiga_inn_normal$', 'tavern'),
    (r'^simply_houses:', X),  # potions, chapel, stonemason
    # --- Moog's Voyager Structures (no chests/ prefix) ---
    (r'^mvs:(abandoned|jungle_tower)$', 'ruins'),
    (r'^mvs:(cart|large_carts|general)$', 'supply'),
    (r'^mvs:(houses_common|houses_uncommon|houses_desert|stable)$', 'frontier'),
    (r'^mvs:ocean_tower/(common|uncommon)$', 'pirate'),
    (r'^mvs:ocean_tower/treasure$', 'pirate_t'),
    (r'^mvs:(pillager|red_tower/common|red_tower/uncommon)$', 'military'),
    (r'^mvs:red_tower/treasure$', 'military_t'),
    (r'^mvs:rare$', 'rare'),
    (r'^mvs:', X),
    # --- Moog's Mineshafts / Temples / Ocean Structures (Prominence 4.2.0, in place of YUNG's mineshafts and temples) ---
    (r'^mmr:nether_mineshaft/', X),
    (r'^mmr:\w+/(treasure(_\d)?|vault|gold_cart|warden_prison)$', 'mine_t'),
    (r'^mmr:mineshaft/rare$', 'mine_t'),
    (r'^mmr:\w+/(miner_chest(_\d)?|storage_chest|entrance_chest|start_piece|supply_barrel(_\d)?|furnace_chest|stable)$', 'mine'),
    (r'^mmr:mineshaft/(common|uncommon)$', 'mine'),
    (r'^mmr:', X),  # pots, suspicious sand, trial spawners, brewing scraps
    (r'^mtr:nether_temple_', X),
    (r'^mtr:(desert_temple_(crypt_chest|lower_chamber)|jungle_temple_(puzzle_treasure|crypt_chest)|badlands_temple_rare)$', 'ruins_t'),
    (r'^mtr:(desert_temple_(wall_chest|pillar_chest)|jungle_temple_(main_common|main_double|upper_chest|upper_double|corridor|lava_chamber|crypt_barrel_full)|badlands_temple_common)$', 'ruins'),
    (r'^mtr:stronghold_corridor_rare$', 'rare_t'),
    (r'^mtr:stronghold_(corridor_(common|uncommon)|mossy_special)$', 'rare'),
    (r'^mtr:stronghold_barracks_(chest|barrel)$', 'military'),
    (r'^mtr:', X),  # libraries, pots, suspicious blocks, empty corridors
    (r'^mos:ships/(travel_ship_captain|sunken_captain)$', 'pirate_t'),
    (r'^mos:ships/', 'pirate'),
    (r'^mos:(treasure/buried_treasure_1|ruins/castle_treasure|portal_archway/(portal_treasure|wreck_hold))$', 'pirate_t'),
    (r'^mos:(ruins/castle_common|houses/(ruined_common|ruined_rare|atlantis_common|atlantis_rare))$', 'ruins'),
    (r'^mos:houses/atlantis_ultra_rare$', 'ruins_t'),
    (r'^mos:rafts/wanderer_valuables$', 'frontier'),
    (r'^mos:', X),  # temples, church, dragon skeletons, rafts, decor
    # --- Graveyard ---
    (r'^graveyard:chests/great_crypt_loot$', 'ruins_t'),
    (r'^graveyard:chests/(crypt_loot|\w+_graveyard_loot)$', 'ruins'),
    (r'^graveyard:', X),
    # --- Integrated Stronghold ---
    (r'^integrated_stronghold:chests/armory$', 'military_t'),
    (r'^integrated_stronghold:chests/(treasure|sanctorum)$', 'rare_t'),
    (r'^integrated_stronghold:chests/(stronghold|intersection|maze)$', 'rare'),
    (r'^integrated_stronghold:chests/grand_library$', 'wonder'),
    (r'^integrated_stronghold:chests/crypt$', 'ruins'),
    (r'^integrated_stronghold:chests/mine$', 'mine'),
    (r'^integrated_stronghold:chests/(storage|bedroom|prison)$', 'supply'),
    (r'^integrated_stronghold:', X),
    # --- Philip's Ruins ---
    (r'^philipsruins:chest/(badlands_dungeon_loot_high|level_three_ruins_loot|ruin_loot_value)$', 'ruins_t'),
    (r'^philipsruins:chest/(ancient_ruins|ancient_ruins_loot|badlands_dungeon_loot_low|bone_dungeon_loot|desert_pyramid_loot|level_one_ruins_loot|ruin_loot)$', 'ruins'),
    (r'^philipsruins:chest/ocean_ruin_fortress$', 'pirate_t'),
    (r'^philipsruins:chest/ocean_ruins_loot$', 'pirate'),
    (r'^philipsruins:', X),  # nether, end, sculk
    # --- Explorations ---
    (r'^explorations:chests/campsite/tent$', 'frontier'),
    (r'^explorations:chests/(desert_ruin|jungle_temple/chest_main)$', 'ruins'),
    (r'^explorations:chests/underground_temple/barrel$', 'supply'),
    (r'^explorations:chests/underground_temple/(bedrooms|dead_end|dungeon)$', 'ruins'),
    (r'^explorations:chests/underground_temple/(large_room|quest_tower)$', 'ruins_t'),
    (r'^explorations:', X),
    # --- Towns and Towers (kaisyn) ---
    (r'^kaisyn:outpost/common/armory$', 'military_t'),
    (r'^kaisyn:outpost/exclusives/outpost_\w+_barrel$', 'supply'),
    (r'^kaisyn:village/(village_badlands_house|village_jungle_house|village_swamp_house|exclusives/village_mediterranean_house|exclusives/village_wandering_trader_hut)$', 'frontier'),
    (r'^kaisyn:', X),
    # --- smaller structure mods ---
    (r'^archers_expansion:chests/(deadeye_hideout|war_archer_outpost|war_archer_tower)$', 'military'),
    (r'^archers_expansion:chests/deadeye_treasure$', 'military_t'),
    (r'^archers_expansion:chests/tundra_hunter_(camp|hut)$', 'frontier'),
    (r'^archers_expansion:', X),
    (r'^skyvillages:chests/sky_village_(armorer|weaponsmith|toolsmith)$', 'smithy'),
    (r'^skyvillages:chests/sky_village_(normal_house|fletcher)$', 'frontier'),
    (r'^skyvillages:', X),
    (r'^ctov:chests/village/village_(badlands|beach|dark_forest|jungle|mountain|swamp)_house$', 'frontier'),
    (r'^ctov:chests/village/village_smith$', 'smithy'),
    (r'^ctov:', X),
    (r'^betterdeserttemples:chests/(tomb|tomb_pharaoh|pharaoh_hidden)$', 'ruins_t'),
    (r'^betterdeserttemples:chests/storage$', 'ruins'),
    (r'^betterdeserttemples:', X),
    (r'^betterjungletemples:chests/treasure$', 'ruins_t'),
    (r'^betterjungletemples:chests/campsite$', 'frontier'),
    (r'^betterdungeons:(skeleton_dungeon/chests/(common|middle)|zombie_dungeon/chests/(common|tombstone))$', 'ruins'),
    (r'^betterdungeons:zombie_dungeon/chests/special$', 'ruins_t'),
    (r'^betterdungeons:', X),
    (r'^betterfortresses:', X),
    (r'^betterarcheology:archeology/chest_(catacombs_combat|catacombs_golden|jungle_temple_treasure|light_temple_treasure)$', 'ruins_t'),
    (r'^betterarcheology:archeology/chest_(buried_ruins_sand|catacombs_generic|jungle_temple_equip|jungle_temple_generic|light_temple_generic|mesa_ruins|mott|tumulus|underwater)$', 'ruins'),
    (r'^betterarcheology:archeology/chest_light_temple_pillager$', 'military'),
    (r'^betterarcheology:', X),
    (r'^aquamirae:chests/ship_[12]$', 'pirate'),
    (r'^aquamirae:chests/(camp_barrel|maze_camp_chest)$', 'supply'),
    (r'^aquamirae:', X),
    # Illager Invasion (2026-11-25): forts, illusioner towers, the labyrinth (Invoker's maze)
    (r'^illagerinvasion:chests/illager_fort_ground$', 'military'),
    (r'^illagerinvasion:chests/illager_fort_tower$', 'military_t'),
    (r'^illagerinvasion:chests/illusioner_tower_(entrance|stairs)$', 'military'),
    (r'^illagerinvasion:chests/labyrinth$', 'rare'),
    (r'^illagerinvasion:', X),  # labyrinth map, sorcerer hut
    (r'^species:', X),  # wraptor coop
    (r'^bards_rpg:chests/pub$', 'tavern'),
    (r'^rogues:chests/barracks$', 'military'),
    (r'^villagersplus:chests/village/village_miner$', 'mine'),
    (r'^villagersplus:', X),
    (r'^swampier_swamps:chests/village/village_swamp_house$', 'frontier'),
    (r'^explorify:chest/dark_forest_settlement$', 'frontier'),
    (r'^explorify:chest/supply_cache$', 'supply'),
    (r'^explorify:', X),
]
RULES = [(re.compile(p), t) for p, t in RULES]


def classify(tid):
    """theme, None (no guns) or '?' (no rule)"""
    if tid in SPECIAL:
        return SPECIAL[tid]
    if tid.split(':')[0] in EXCLUDED_NAMESPACES:
        return None
    for rx, theme in RULES:
        if rx.search(tid):
            return theme
    return '?'


def loads(b):
    t = b.decode('utf-8-sig', 'replace')
    try:
        return json.loads(t, strict=False)
    except Exception:
        t = re.sub(r'(?m)^\s*//.*$', '', t)
        try:
            return json.loads(re.sub(r',(\s*[}\]])', r'\1', t), strict=False)
        except Exception:
            return None


def chest_tables(mc, skip_zip=None):
    """every chest loot table id: type minecraft:chest, or a path with a chest folder (mods, nested jars, Paxi packs, vanilla)"""
    found = set()

    def scan(z):
        for n in z.namelist():
            if n.startswith('META-INF/jars/') and n.endswith('.jar'):
                try:
                    scan(zipfile.ZipFile(io.BytesIO(z.read(n))))
                except Exception:
                    pass
                continue
            m = re.match(r'^data/([^/]+)/loot_tables/(.+)\.json$', n)
            if not m:
                continue
            if re.search(r'(^|/)chests?(/|$)', m[2]) or m[1] == 'mvs':
                found.add('%s:%s' % m.groups())
                continue
            d = loads(z.read(n))
            if isinstance(d, dict) and d.get('type') in ('minecraft:chest', 'chest'):
                found.add('%s:%s' % m.groups())
    srcs = sorted(glob.glob(os.path.join(mc, 'mods', '*.jar'))) + sorted(glob.glob(os.path.join(mc, 'config', 'paxi', 'datapacks', '*.zip')))
    srcs += sorted(glob.glob(os.path.join(mc, '.fabric', 'remappedJars', 'minecraft-1.20.1-*', 'client-intermediary.jar')))[-1:]
    for s in srcs:
        if skip_zip and os.path.abspath(s) == os.path.abspath(skip_zip):
            continue
        try:
            scan(zipfile.ZipFile(s))
        except Exception:
            pass
    return found
