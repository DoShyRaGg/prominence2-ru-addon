"""gun_design.py: hand-made design of every TACZ gun of the pack (2026-11-24, goal: "go through the guns by hand,
think about rarity and handiness, set the damage up or down where needed; some guns only as loot, others only crafted,
pricier where it makes sense"). Read by gun_balance.py (damage), tacz_balance.py (recipes) and tacz_loot.py (loot).

Damage: final sustained close-range DPS = ANCHOR(class, tier) * rel.
  ANCHOR = BASE[class] * TIER[tier] * K[class]; K is the level play-tested and kept on 2026-11-24 (median of the
  v3 balance per class), so rel 1.0 = an ordinary gun of its tier, as before.
  rel guide: 0.6-0.8 weak/early/utility, 0.9-1.0 standard, 1.05-1.15 heavy calibre or a known strong model,
  1.2-1.35 rare loot, 1.5+ legendary loot. Clumsy guns (single-shot, per-round reload, slow lever) get a rel close to
  their kind, so the low rate turns into a big hit per shot.
  rel None = keep the gun pack's own numbers (utility guns: flare gun, flamethrower, arc throwers, stun weapons).
  shot = exact damage per shot instead of rel (charge weapons whose rate the DPS model cannot know).
Availability: 'craft' = Gun Smith Table only (removed from structure loot), 'loot' = structures only (recipe disabled),
  'both'. None = as it is now. tier = effective tier when the recipe does not show it (conversions, loot-only guns).
  cost = factor on the recipe's common materials (pricier). loot = the loot theme a loot-only gun goes to.
"""

BASE = {'pistol': 8.0, 'smg': 12.0, 'rifle': 13.0, 'mg': 16.0, 'sniper': 10.0, 'shotgun': 13.0, 'rpg': 15.0, 'dmr': 12.0}
TIER = {0: 1.0, 1: 1.3, 2: 1.7, 3: 2.2, 4: 2.8, 5: 3.5}
K = {'pistol': 1.65, 'smg': 1.8, 'rifle': 1.95, 'mg': 1.7, 'sniper': 1.45, 'shotgun': 1.8, 'rpg': 1.55, 'dmr': 1.6}

D = {}


def g(ids, rel, avail=None, **kw):
    for i in ids.split():
        assert i not in D, i
        D[i] = dict(rel=rel, avail=avail, **kw)


# ---------------------------------------------------------------- Gunpowder Revolution (hamster): 1850-1918
# revolvers and early pistols, T0: everyday sidearms, cheap, found in villages and outposts
g('hamster:colt1873 hamster:remington1875', 0.95, 'both')           # .45 single action: slow, 25 per shot
g('hamster:remington1890', 0.95)                                    # conversion of the 1875
g('hamster:nagantm1895 hamster:webley hamster:lugerp08', 0.95, 'both')
g('hamster:sw_mk2_41', 1.0)                                         # .455 conversion, better than the plain MkII
g('hamster:sw_mk2', 0.9)
g('hamster:coltm1892', 0.8, 'both')                                 # weak .38
g('hamster:m1879revolver', 0.85)
g('hamster:bergman1896', 0.9)
g('hamster:coltm1851', 0.75, 'both')                                # converted cap-and-ball, the most common find
g('hamster:flaregun', None, 'both')                                 # signal flare, utility
g('hamster:makarov', 0.85)                                          # diamond recipe but a 9x18 pocket pistol
g('hamster:nagantcarbine', 1.0)                                     # carbine on the Nagant frame, T1
# rare finds: unique guns, structures only
g('hamster:coltm1892pair', 1.35, 'loot', tier=1, loot='rare')       # Mikey's twin revolvers
g('hamster:coltm1878', 1.3, 'loot', tier=1, loot='rare')            # Witch's Wrath
g('hamster:coltm1878db', 0.85)                                      # the plain double barrel it is made from
# shotguns
g('hamster:one_barrel', 0.75, 'both')                               # single-barrel hammer gun, the farmhand's gun
g('hamster:m1897', 0.95, 'both')                                    # Winchester trench gun
g('hamster:m1897xng', 0.95)                                         # skin of the M1897
g('hamster:m1887', 0.95, 'both')                                    # lever shotgun, T1
g('hamster:auto5', 1.0, 'both')                                     # first semi-auto shotgun, T1
# rifles of the period (sniper class in the pack: bolt and lever actions)
g('hamster:gew98 hamster:mosin91 hamster:mosin9130 hamster:m1903 hamster:type99', 1.0, 'both')
g('hamster:smle_mk3', 1.05, 'both')                                 # 10 rounds and the fastest bolt
g('hamster:krag hamster:p17', 0.95, 'both')
g('hamster:lebel1886', 0.9, 'both')                                 # tube magazine, slow to reload
g('hamster:berthier', 0.9, 'both')                                  # 3-round clip
g('hamster:win1873', 0.85, 'both')                                  # pistol calibre lever action
g('hamster:win1894', 0.95, 'both')
g('hamster:martinihenry hamster:sharps hamster:gras1874', 0.95, 'both')   # single shots: big hit per shot
g('hamster:luger1906', 0.95, 'craft', cost=1.2)                     # Luger carbine with stock
g('hamster:m1garand', 1.05, 'craft', cost=1.2)                      # semi-auto, a crafted step up
g('hamster:type4', 1.25, 'loot', loot='rare')                       # rare Japanese semi-auto
g('hamster:sks', 1.0, 'craft', cost=1.2)
g('hamster:pedersendevicegun', 1.1, 'loot', tier=1, loot='rare')    # Pedersen device: no recipe in the pack
# Great War automatic weapons, netherite (T2): crafted late, the unique ones only found
g('hamster:madsen', 1.0, 'craft', cost=1.3)
g('hamster:mp18', 1.0, 'craft', cost=1.2)
g('hamster:smg0818', 0.95, 'craft', cost=1.3)                       # 80-round drum
g('hamster:annihilator', 1.25, 'loot', loot='rare')                 # Moth to the Flame
g('hamster:hellriegelm1915', 1.15, 'loot', loot='rare')             # water-cooled SMG, unique
g('hamster:mg1417', 1.2, 'loot', loot='rare')                       # Parabellum aircraft MG

# ---------------------------------------------------------------- Relics & Antiques (antiques): 1866-1880s
g('antiques:gew71 antiques:gras74 antiques:beaum71 antiques:werndl', 0.35, 'both')   # single shots -> 35-55 per shot
g('antiques:kar71 antiques:gras_arti', 0.33)                                         # carbines of the above
g('antiques:vtterli69_71', 0.85, 'both')                                             # repeaters, 11 rounds
g('antiques:keene', 0.9, 'both')
g('antiques:keene_car antiques:vtterli_kar71', 0.85)
g('antiques:chsrg1915 antiques:chsrg1918', 0.9)                                      # Chauchat: unreliable, T0 MG
g('antiques:swiss78', 0.9, 'both')
g('antiques:reichs79', 0.8, 'both')

# ---------------------------------------------------------------- TACZ default pack: modern service weapons
g('tacz:glock_17 tacz:m9a4 tacz:p320 tacz:m1911', 1.0)
g('tacz:cz75 tacz:b93r', 0.95)
g('tacz:tec_9', 0.9)
g('tacz:hk_mk23', 1.0)
g('tacz:rhino357', 1.0)
g('tacz:lonetrail', 0.8)                                            # single-shot .30-06 hand cannon
g('tacz:taurus943', 0.6)                                            # .22 revolver
g('tacz:deagle', 1.1)
g('tacz:timeless50', 1.05)
g('tacz:taurus500', 1.15, cost=1.2)
g('tacz:deagle_golden', 1.15, cost=1.3)
# SMG
g('tacz:ump45', 1.05)
g('tacz:uzi', 0.95)
g('tacz:hk_mp5a5 tacz:vector45 tacz:p90', 1.0)
g('tacz:hk_mp7a1', 0.9)
# assault and battle rifles
g('tacz:ak47 tacz:type_81', 1.05)
g('tacz:ak74m tacz:ak12 tacz:hk416d tacz:scar_l tacz:m16a4', 1.0)
g('tacz:m4a1 tacz:mk18 tacz:urgi tacz:qr_24 tacz:g36k tacz:qbz_191', 0.97)
g('tacz:qbz_95 tacz:aug tacz:m16a1', 0.95)
g('tacz:fn_fal tacz:hk_g3', 1.1)
g('tacz:scar_h tacz:hcar', 1.1)
g('tacz:mcx_spear_lt', 1.05)
# DMR (new class in TaCZ 1.0.1; was left unbalanced)
g('tacz:spr15hb tacz:mk14', 1.0)
g('tacz:scar_mk20', 1.05)
g('tacz:sks_tactical', 0.95)
g('tacz:m1866', 0.85)                                               # lever action
# machine guns
g('tacz:rpk tacz:m249', 1.0)
g('tacz:pkm tacz:fn_evolys', 1.05)
g('tacz:minigun', 1.15, cost=1.5)                                   # heat limited; was ~5x its tier
# shotguns
g('tacz:m870 tacz:m1897', 1.0)
g('tacz:db_long', 0.95)
g('tacz:db_short', 0.9)
g('tacz:spas_12 tacz:m1014 tacz:aa12', 1.0)
# snipers
g('tacz:kar98', 1.0)
g('tacz:springfield1873', 0.9)
g('tacz:m700 tacz:svd', 1.0)
g('tacz:mrad', 1.05)
g('tacz:ai_awp', 1.1)
g('tacz:m107 tacz:m95', 1.1)
g('tacz:hm50b', 1.05)
# launchers
g('tacz:rpg7', 1.1)
g('tacz:m320', 0.9)

# ---------------------------------------------------------------- Elite X Quality Guns
g('elitex:glock40 elitex:glock40_normal elitex:srz_2011 elitex:jrx', 0.95)
g('elitex:bo1_1911 elitex:springfield_m1911 elitex:op1911', 1.0)
g('elitex:five_seven', 0.95)
g('elitex:colt_m1911x1', 0.95)
g('elitex:trs_bull', 0.8)                                           # Raging Bull: 12 s reload, huge hit
g('elitex:dual_hr', 1.3, 'loot', tier=1, loot='rare')               # dual Raging Bulls, no recipe in the pack
g('elitex:fh_scar18 elitex:sassy_dmr elitex:mcs_spear', 1.1)
g('elitex:akx105', 1.05)
g('elitex:fs_scar19 elitex:ak47 elitex:an94 elitex:m4_sopmod', 1.0)
g('elitex:m4a1_classic elitex:famas_f1 elitex:m16', 0.95)
g('elitex:g11', 0.9)
g('elitex:golden_ak', 1.2, 'loot', tier=1, loot='rare')             # Saddam's golden AK
g('elitex:vector45acp elitex:ro635v3', 1.0)
g('elitex:mp5_classic', 0.95)
g('elitex:mp7r', 0.9)
g('elitex:spaz12', 1.05)
g('elitex:benelli_super', 1.0)
g('elitex:eb800', 0.9)
g('elitex:m249x', 1.0)
g('elitex:mgr338', 1.05)
g('elitex:inter_m200', 1.1)
g('elitex:psg1', 1.05)
g('elitex:m1_garand elitex:kar98k', 1.0)
g('elitex:lee elitex:sp_m1903', 0.95)
# wonder weapons (Call of Duty Zombies): legendary loot only, T3 strength
g('elitex:ray_gun_mk2 elitex:raygun_bo6 elitex:mustang_and_sally', 1.5, 'loot', tier=3, loot='wonder')
g('elitex:wonder_waffle elitex:origin_fire_staff elitex:origin_ice_staff elitex:origin_wind_staff elitex:origin_electric_staff',
  1.0, 'loot', tier=3, loot='wonder')

# ---------------------------------------------------------------- Helldivers: Escalation of Freedom (zeta), Ad Astra tiers
# pistols T3
g('zeta:p4', 1.1)
g('zeta:p113', 1.05)
g('zeta:p92', 0.95)
g('zeta:las58', 1.0)                                                # laser pistol, heat limited
g('zeta:gp31', 1.0)
g('zeta:ultimatum', 1.0)
g('zeta:p35 zeta:cqc30', None)                                      # stun pistol and shock baton: utility
# SMG T3
g('zeta:smg32', 1.05)
g('zeta:mp98', 0.95)
g('zeta:las12', 1.0)
g('zeta:crossbow', 1.0)
# rifles T4
g('zeta:ar2 zeta:ar32', 0.95)
g('zeta:ar59 zeta:ar21 zeta:ar61 zeta:br_14', 1.0)
g('zeta:vg70', 1.05)
g('zeta:plas_1 zeta:plas101', 1.1)
g('zeta:las_16 zeta:las_5', 1.0)
g('zeta:arc3 zeta:flam66', None)                                    # arc thrower, flamethrower
# shotguns T4
g('zeta:sg8 zeta:sg225sp zeta:sg451 zeta:sg20 zeta:sg97', 1.0)
g('zeta:dbs2', 1.05)
g('zeta:sg8s zeta:sg8p', 0.95)
g('zeta:las13', 1.0)
g('zeta:arc12', None)
# snipers T4
g('zeta:r2 zeta:r72 zeta:r4 zeta:r6', 1.0)
g('zeta:apw1 zeta:railgun', 1.1)
g('zeta:s11', 1.0)
# machine guns T5
g('zeta:m105 zeta:m1000', 1.0)
g('zeta:mgx42 zeta:m206', 1.05)
g('zeta:gl21 zeta:gl28', 1.0)
# launchers T5
g('zeta:ac7 zeta:plas45 zeta:las98 zeta:gr8 zeta:eat411 zeta:spear', 1.0)
g('zeta:rl77', None)                                                # 40 bomblets per rocket: the DPS model cannot see them
g('zeta:quasar', None, shot=344.0)                                  # charge laser cannon: keep its full charged shot
