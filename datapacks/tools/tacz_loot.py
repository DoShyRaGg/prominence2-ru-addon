# tacz_loot.py (run from minecraft/ with the gun packs in tacz/): period TACZ guns, ammo and attachments in structure chests.
# Writes config/paxi/datapacks/Prominence_tacz_loot.zip with
#   data/prominence_tacz/loot_tables/chests/<theme>.json - pools gun / ammo / attachment, each rolled once, the chance
#     of each set by its empty-entry weight (CHANCE below);
#   data/prominence_tacz/loot_tables/guns/<ns>/<gun>.json - a gun always comes with a handful of its own rounds;
#   data/prominence_tacz/loot_injections/<theme>.json - {"loot_table", "targets"}: prominence-tacz-scaling (LootInjector,
#     Fabric LootTableEvents.MODIFY) adds one pool "roll <theme> once" to every target table, so our loot is part of
#     the chest's own table: the original loot always generates, ours on top (EMI Loot / structure previews see it);
#   data/lootintegrations/tags/items/ignored.json - TACZ guns/ammo/attachments: Loot Integrations' own vanilla->modded
#     loot mixing (lootintegrations_integrated/_moog) must not carry our items into other chests (and weight them x3).
# Until 2026-11-24 the themes were hooked through Loot Integrations with max_result_itemcount 3. That field is the
# chest's total item cap, not "add up to 3": whenever our table rolled anything the mod deleted the original loot
# to fit 3 items (and its per-item merge kept one ammo type) - chests had either the structure's loot or only ammo.
# Which chest gets which theme: tacz_loot_targets.py (every chest table of the pack is classified or excluded).
# Only black-powder and Great War guns (Relics & Antiques, Gunpowder Revolution) plus loot-only rarities; modern TACZ
# guns stay crafted, Helldivers stay behind Ad Astra. Guns spawn unloaded, in their first fire mode.
import collections, json, math, os, re, sys, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, 'tacz_scaling'))
import gun_design, gunpacks, tacz_loot_targets

OUT = 'config/paxi/datapacks/Prominence_tacz_loot.zip'
# base theme: ({gun: weight}, [attachments])
THEMES = {
    'frontier': ({'hamster:coltm1851': 3, 'hamster:colt1873': 2, 'hamster:remington1875': 2, 'hamster:one_barrel': 3,
                  'hamster:win1873': 2, 'hamster:win1894': 1, 'hamster:sharps': 1}, []),
    'smithy': ({'hamster:coltm1851': 2, 'hamster:colt1873': 3, 'hamster:remington1875': 2, 'hamster:webley': 2,
                'hamster:nagantm1895': 2, 'hamster:one_barrel': 2, 'hamster:m1887': 1, 'hamster:win1873': 2,
                'antiques:gew71': 2, 'antiques:werndl': 2, 'antiques:kar71': 1, 'hamster:gras1874': 2,
                'hamster:berthier': 1, 'hamster:martinihenry': 2},
               ['hamster:speedloader', 'hamster:aperture_sight', 'hamster:loading_pipe', 'hamster:rifle_grip',
                'antiques:bayonet_1867', 'antiques:bayonet_sg1871']),
    'military': ({'hamster:mosin91': 3, 'hamster:mosin9130': 3, 'hamster:gew98': 3, 'hamster:smle_mk3': 3, 'hamster:m1903': 2,
                  'hamster:p17': 2, 'hamster:lebel1886': 2, 'hamster:type99': 2, 'hamster:krag': 2, 'hamster:luger1906': 1,
                  'hamster:lugerp08': 3, 'hamster:webley': 2, 'hamster:nagantm1895': 2, 'hamster:m1897': 2, 'hamster:auto5': 1,
                  'hamster:m1garand': 1, 'hamster:mp18': 1, 'hamster:hellriegelm1915': 1, 'hamster:smg0818': 1, 'hamster:madsen': 1},
                 ['hamster:gew98_scope', 'hamster:puscope', 'hamster:ppco_scope', 'hamster:unertl_scope', 'hamster:rifle_bipod',
                  'hamster:trench_mag', 'hamster:bayonet9805', 'hamster:m9130_bayonet', 'hamster:bayonetp1903', 'hamster:bayonetm1886']),
    'ruins': ({'antiques:gew71': 2, 'antiques:gras74': 2, 'antiques:gras_arti': 1, 'antiques:werndl': 2, 'antiques:beaum71': 2,
               'antiques:vtterli69_71': 1, 'antiques:vtterli_kar71': 1, 'antiques:keene': 1, 'antiques:reichs79': 2, 'antiques:swiss78': 2},
              ['antiques:bayonet_spike', 'antiques:bayonet_epee', 'antiques:bayonet_1867', 'antiques:bayonet_sg1871']),
    'pirate': ({'hamster:coltm1851': 3, 'hamster:martinihenry': 2, 'hamster:flaregun': 3, 'hamster:one_barrel': 2, 'hamster:sharps': 1}, []),
    'tavern': ({'hamster:colt1873': 3, 'hamster:coltm1892': 2, 'hamster:remington1875': 2, 'hamster:one_barrel': 2,
                'hamster:m1887': 1, 'hamster:win1873': 1}, []),
    'mine': ({'hamster:flaregun': 3, 'hamster:one_barrel': 3, 'hamster:coltm1851': 2, 'hamster:nagantm1895': 1, 'hamster:win1894': 1}, []),
    'rare': ({'hamster:coltm1878': 1, 'hamster:annihilator': 1, 'hamster:coltm1892pair': 1, 'hamster:m1garand': 2,
              'hamster:madsen': 1, 'hamster:mg1417': 1, 'hamster:mp18': 2, 'hamster:hellriegelm1915': 2, 'hamster:sks': 2, 'hamster:type4': 1},
             ['hamster:deadeye_scope', 'hamster:unertl_scope', 'hamster:drum_mag', 'hamster:gas_tube', 'hamster:m1873_flapper_device',
              'hamster:sks_bayonet']),
    'wonder': ({}, []),
}
# 2026-11-24 hand-made gun design (tacz_scaling/gun_design.py): craft-only guns leave every theme, loot-only guns join
# their theme ('rare' or 'wonder' - Call of Duty Zombies wonder weapons in the rarest treasure chests).
for _guns, _ in THEMES.values():
    for _g in [g for g in _guns if gun_design.D.get(g, {}).get('avail') == 'craft']:
        del _guns[_g]
for _g, _d in gun_design.D.items():
    if _d.get('avail') == 'loot' and _d.get('loot') and _g not in THEMES[_d['loot']][0]:
        THEMES[_d['loot']][0][_g] = 1

# chest theme -> (base theme, gun %, ammo %, attachment %): the chance that one chest of that kind holds a gun (with its
# own rounds), a stack of loose ammo, an attachment. _t = treasure rooms / armories of the same structures.
# Tuned for a pack with ~650 structure chest tables: a big village (20-40 chests) yields ~0.5-1 gun, a fort 1-3.
CHANCE = {
    'frontier':   ('frontier', 2, 8, 0),
    'supply':     ('supply', 1, 12, 2),
    'smithy':     ('smithy', 8, 22, 8),
    'military':   ('military', 9, 25, 8),
    'military_t': ('military', 20, 40, 18),
    'ruins':      ('ruins', 4, 10, 3),
    'ruins_t':    ('ruins', 12, 22, 8),
    'pirate':     ('pirate', 5, 16, 0),
    'pirate_t':   ('pirate', 14, 28, 0),
    'tavern':     ('tavern', 4, 15, 0),
    'mine':       ('mine', 3, 14, 0),
    'mine_t':     ('mine', 9, 22, 0),
    'rare':       ('rare', 8, 20, 12),
    'rare_t':     ('rare', 18, 30, 22),
    'wonder':     ('wonder', 3, 5, 0),
}
# the wonder pool also goes on top of these (their own theme comes from tacz_loot_targets)
WONDER_EXTRA = ['minecraft:chests/ancient_city', 'minecraft:chests/woodland_mansion']
# loose ammo per stack by ammo id pattern (capped at the ammo's own stack size)
AMMO_COUNT = [(r'12g|harpoon', (4, 10)), (r'flares', (1, 3)), (r'compact', (10, 24)), (r'medium', (8, 18)), (r'long', (5, 12)), (r'', (6, 16))]


def strip(t):
    # TACZ json: // comments (also after values, never inside strings) and trailing commas
    out, i, s = [], 0, False
    while i < len(t):
        c = t[i]
        if s:
            out.append(c)
            if c == '\\':
                out.append(t[i + 1]); i += 1
            elif c == '"':
                s = False
        elif c == '"':
            s = True; out.append(c)
        elif t.startswith('//', i):
            while i < len(t) and t[i] != '\n':
                i += 1
            continue
        else:
            out.append(c)
        i += 1
    return re.sub(r',(\s*[}\]])', r'\1', ''.join(out))


index, data, ammo_index, atts = {}, {}, {}, set()
for label, names, read in gunpacks.sources('.'):  # tacz/ zips and folders + packs bundled in mod jars (Elite X)
    for n in names:
        m = re.match(r'data/([^/]+)/(index/guns|data/guns|index/ammo|index/attachments)/(.+)\.json$', n)
        if not m:
            continue
        rid = '%s:%s' % (m.group(1), m.group(3))
        if m.group(2) == 'index/attachments':
            atts.add(rid)
            continue
        rd = lambda read=read, n=n: json.loads(strip(read(n).decode('utf-8-sig')), strict=False)
        {'index/guns': index, 'data/guns': data, 'index/ammo': ammo_index}[m.group(2)][rid] = rd


def gun_info(gid):
    d = data[index[gid]()['data']]()
    modes = d.get('fire_mode') or ['semi']
    return d['ammo'], modes[0].upper(), int(d.get('ammo_amount') or 1)


def stack_size(ammo_id):
    try:
        return int(ammo_index[ammo_id]().get('stack_size') or 64)
    except (KeyError, ValueError):
        return 64


def snbt(d):
    return '{' + ','.join('%s:%s' % (k, json.dumps(v) if isinstance(v, str) else ('%db' % v if isinstance(v, bool) else v)) for k, v in d.items()) + '}'


def pool(entries, chance):
    """One roll: our entries share `chance` percent, the rest is empty."""
    total = sum(w for _, w in entries)
    empty = round(total * (100 - chance) / chance)
    return {'rolls': 1, 'entries': [{'type': 'minecraft:empty', 'weight': empty}] + [dict(e, weight=w) for e, w in entries]}


def item(i, nbt, count=None):
    fn = [{'function': 'minecraft:set_nbt', 'tag': snbt(nbt)}]
    if count and count != (1, 1):
        fn.append({'function': 'minecraft:set_count', 'count': {'type': 'minecraft:uniform', 'min': count[0], 'max': count[1]}})
    return {'type': 'minecraft:item', 'name': i, 'functions': fn}


def loose_count(ammo_id):
    lo, hi = next(c for p, c in AMMO_COUNT if re.search(p, ammo_id))
    cap = stack_size(ammo_id)
    return min(lo, cap), min(hi, cap)


def bundle_count(ammo_id, mag):
    # a gun comes with half a magazine to a magazine (single-shot guns 3-6 rounds), never more than one stack
    cap = stack_size(ammo_id)
    lo = min(cap, max(3, math.ceil(mag / 2)))
    return lo, min(cap, max(lo, mag, 6))


summary, gun_tables = [], {}
classes = collections.defaultdict(list)
unmatched = []
for tid in sorted(tacz_loot_targets.chest_tables('.', skip_zip=OUT)):
    th = tacz_loot_targets.classify(tid)
    if th == '?':
        unmatched.append(tid)
    elif th:
        classes[th].append(tid)
for t in WONDER_EXTRA:
    if t not in classes['wonder']:
        classes['wonder'].append(t)

with zipfile.ZipFile(OUT, 'w', zipfile.ZIP_DEFLATED) as z:
    z.writestr('pack.mcmeta', json.dumps({'pack': {'pack_format': 15, 'description': 'Prominence: period guns and ammo in structure chests'}}))
    z.writestr('data/lootintegrations/tags/items/ignored.json', json.dumps(
        {'replace': False, 'values': ['tacz:modern_kinetic_gun', 'tacz:ammo', 'tacz:attachment', 'tacz:ammo_box']}, indent=1))
    # supply crates: the guns of the common themes, loose ammo for all of them
    supply_guns = collections.Counter()
    for t in ('frontier', 'smithy', 'military', 'pirate', 'tavern', 'mine'):
        supply_guns.update(THEMES[t][0])
    THEMES['supply'] = (dict(THEMES['frontier'][0]), THEMES['smithy'][1])
    supply_ammo = supply_guns
    for theme, (base, g_pct, a_pct, t_pct) in CHANCE.items():
        guns = {g: w for g, w in THEMES[base][0].items() if g in index}
        gun_entries, ammo = [], collections.Counter()
        for g, w in (supply_ammo if base == 'supply' else guns).items():
            if g in index:
                ammo[gun_info(g)[0]] += w
        for g, w in guns.items():
            ammo_id, mode, mag = gun_info(g)
            ns, path = g.split(':')
            ref = 'prominence_tacz:guns/%s/%s' % (ns, path)
            if g not in gun_tables:
                gun_tables[g] = ref
                z.writestr('data/prominence_tacz/loot_tables/guns/%s/%s.json' % (ns, path), json.dumps({'type': 'minecraft:chest', 'pools': [
                    {'rolls': 1, 'entries': [item('tacz:modern_kinetic_gun', {'GunId': g, 'GunFireMode': mode, 'GunCurrentAmmoCount': 0, 'HasBulletInBarrel': False})]},
                    {'rolls': 1, 'entries': [item('tacz:ammo', {'AmmoId': ammo_id}, bundle_count(ammo_id, mag))]}]}, indent=1))
            gun_entries.append(({'type': 'minecraft:loot_table', 'name': ref}, w))
        pools = []
        if gun_entries and g_pct:
            pools.append(pool(gun_entries, g_pct))
        if ammo and a_pct:
            pools.append(pool([(item('tacz:ammo', {'AmmoId': a}, loose_count(a)), w) for a, w in ammo.items()], a_pct))
        att = [a for a in THEMES[base][1] if a in atts]
        if att and t_pct:
            pools.append(pool([(item('tacz:attachment', {'AttachmentId': a}), 1) for a in att], t_pct))
        z.writestr('data/prominence_tacz/loot_tables/chests/%s.json' % theme, json.dumps({'type': 'minecraft:chest', 'pools': pools}, indent=1))
        targets = sorted(classes.get(theme, []))
        z.writestr('data/prominence_tacz/loot_injections/%s.json' % theme, json.dumps(
            {'loot_table': 'prominence_tacz:chests/%s' % theme, 'targets': targets}, indent=1))
        summary.append((theme, len(gun_entries), len(ammo), len(att), g_pct, a_pct, t_pct, len(targets)))

print('%-11s %4s %4s %4s  %5s %5s %5s  %s' % ('theme', 'guns', 'ammo', 'att', 'gun%', 'ammo%', 'att%', 'chest tables'))
for s in summary:
    print('%-11s %4d %4d %4d  %5d %5d %5d  %d' % s)
print('gun bundles', len(gun_tables), '| themed tables', sum(len(v) for k, v in classes.items()), '| no rule:', len(unmatched))
for t in unmatched:
    print('  NO RULE', t)
