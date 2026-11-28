# tacz_balance.py: run from minecraft/ with the gun packs in tacz/ (and after TACZ has extracted tacz/tacz_default_gun).
# For the public addon its output is split by scripts/gen_tacz_balance_patches.py: our recipes stay files, changes to
# other packs' recipes become numbers that the addon core applies on the player's machine.
# Writes config/paxi/datapacks/Prominence_tacz_balance.zip:
# 1. Gun Smith Table recipes of every gunpack, rescaled. A recipe's cost is valued in "iron ingots" (VALUE);
#    common materials are scaled down so the total fits the cap of its kind (CAP_GUN by gun type,
#    CAP_ATTACHMENT, ammo by cost per round); rare items (netherite, nether star) keep >= 1, at most RARE_KEEP.
#    Gunpack recipes load at the bottom of the datapack list, so a datapack recipe with the same id wins.
# 2. Helldivers guns also need Ad Astra metal by gun type (added after scaling): pistol/smg desh (Moon),
#    rifle/shotgun/sniper ostrum (Mars), mg/rpg calorite (Venus); its Terminal workbench is made of desh plates.
#    Helldivers attachments need 2 desh plates (2 calorite plates if they already take netherite/a nether star).
# 3. Create integration (no Fabric 1.20.1 addon exists): every ammo recipe gets a create:compacting twin that
#    takes pressed sheets instead of ingots and gives 1.5x the rounds; heavy rounds need a heated basin.
#    Helldivers' own compacting recipes (same ids) are replaced by these.
# 4. 2026-11-24 (ammo a bit cheaper): batches of 3+ rounds give 4/3 of the rounds for the same cost
#    (30 -> 40), single rockets/shells/grenades cost 4.5 instead of 6 iron-equivalents each.
# 5. 2026-11-24 hand-made gun design (tacz_scaling/gun_design.py): guns marked 'loot' lose their recipe (a
#    fabric:load_conditions that never holds, so the gun pack's recipe with the same id is not loaded either);
#    'cost' multiplies the recipe's common materials (pricier craft-only guns).
import glob, json, math, os, re, sys, zipfile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tacz_scaling'))
import gun_design
NEVER = [{'condition': 'fabric:all_mods_loaded', 'values': ['prominence_loot_only_gun']}]

VALUE = {
    'forge:ingots/iron': 1, 'forge:nuggets/iron': 0.11, 'forge:storage_blocks/iron': 9,
    'forge:ingots/copper': 0.5, 'forge:storage_blocks/copper': 4.5, 'forge:ingots/gold': 2,
    'forge:gems/diamond': 8, 'forge:gems/emerald': 4, 'forge:ingots/netherite': 48, 'forge:nether_stars': 150,
    'forge:rods/blaze': 3, 'forge:dusts/redstone': 0.25, 'forge:gems/lapis': 0.5, 'forge:gems/quartz': 0.5,
    'forge:gems/amethyst': 0.5, 'forge:dusts/glowstone': 0.5, 'forge:gunpowder': 0.5, 'forge:string': 0.1,
    'forge:leather': 0.5, 'forge:slimeballs': 0.5, 'forge:glass': 0.1, 'forge:glass_panes': 0.05,
    'forge:rods/wooden': 0.05, 'minecraft:paper': 0.1, 'minecraft:chain': 1.2, 'minecraft:piston': 4,
    'minecraft:tnt': 5, 'minecraft:redstone_block': 2.25,
}
RARE = {'forge:ingots/netherite', 'forge:nether_stars'}
RARE_KEEP = 3
CAP_GUN = {'pistol': 16, 'smg': 28, 'rifle': 36, 'shotgun': 28, 'sniper': 48, 'mg': 64, 'rpg': 56}
CAP_GUN_DEFAULT = 48
CAP_ATTACHMENT = 24
TIERS = {
    'pistol': ('ad_astra:desh_ingot', 6), 'smg': ('ad_astra:desh_ingot', 8),
    'rifle': ('ad_astra:ostrum_ingot', 8), 'shotgun': ('ad_astra:ostrum_ingot', 8), 'sniper': ('ad_astra:ostrum_ingot', 10),
    'mg': ('ad_astra:calorite_ingot', 10), 'rpg': ('ad_astra:calorite_ingot', 10),
}
SHEETS = {'forge:ingots/copper': 'create:copper_sheet', 'forge:ingots/iron': 'create:iron_sheet',
          'forge:ingots/gold': 'create:golden_sheet'}
OUT = 'config/paxi/datapacks/Prominence_tacz_balance.zip'


def strip_comments(t):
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
    return ''.join(out)


def load(raw):
    return json.loads(strip_comments(raw.decode('utf-8-sig')), strict=False)


def files():
    """(path inside a pack, bytes) of every gunpack's data/ files: tacz/ folders and zips + packs bundled in mod jars
    (assets/<mod>/custom/<pack>/, e.g. Elite X Quality Guns) - see gunpacks.py."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import gunpacks
    yield from gunpacks.data_files('.')


def mat_key(m):
    it = m.get('item', {})
    return it.get('tag') or it.get('item')


def value(m):
    k = mat_key(m)
    if not k or k.startswith('tacz:'):
        return 0.0  # conversions (gun -> variant, ammo -> special ammo) are not scaled
    return VALUE.get(k, 1.0) * m.get('count', 1)


def rescale(r, cap):
    mats = r['materials']
    common = sum(value(m) for m in mats if mat_key(m) not in RARE)
    scale = min(1.0, cap / common) if common else 1.0
    for m in mats:
        n = m.get('count', 1)
        if mat_key(m) in RARE:
            m['count'] = max(1, min(n, RARE_KEEP, math.ceil(n * 0.25)))
        elif value(m) > 0:
            m['count'] = max(1, round(n * scale))
    return scale < 1.0 or any(mat_key(m) in RARE for m in mats)


def ammo_cap(count):
    # cost per round: small calibres 0.2, rifle/shotgun batches 0.5, rockets/grenades/heavy shells 4.5 per unit (was 6)
    return count * (0.2 if count >= 30 else 0.5 if count >= 10 else 4.5)


def ammo_yield(count):
    # 2026-11-24: a third more rounds per craft for the same materials (1-2 round recipes keep their count)
    return int(round(count * 4 / 3)) if count >= 3 else count


recipes, gtype, hd_create, AMMO_STACK = {}, {}, set(), {}
for path, raw in files():
    m = re.match(r'data/([^/]+)/(recipes|index/guns|index/ammo)/(.+)\.json$', path)
    if not m:
        continue
    ns, kind, rest = m.groups()
    try:
        d = load(raw)
    except ValueError:
        print('bad json', path)
        continue
    if kind == 'index/ammo':
        AMMO_STACK['%s:%s' % (ns, rest)] = int(d.get('stack_size') or 64)
    elif kind == 'index/guns':
        gtype['%s:%s' % (ns, rest)] = d.get('type')
    elif d.get('type') == 'tacz:gun_smith_table_crafting':
        recipes[path] = d
    elif d.get('type') == 'create:compacting' and path.startswith('data/zeta/recipes/create_ammo_recipe/'):
        hd_create.add(path)

stats = {'gun': 0, 'ammo': 0, 'attachment': 0, 'gated': 0, 'create': 0}
with zipfile.ZipFile(OUT, 'w', zipfile.ZIP_DEFLATED) as z:
    z.writestr('pack.mcmeta', json.dumps({'pack': {'pack_format': 15, 'description': 'Prominence: TACZ recipe balance, Ad Astra tiers, Create ammo'}}))
    for path, r in sorted(recipes.items()):
        res = r.get('result', {})
        kind, rid = res.get('type'), res.get('id', '')
        changed = False
        if kind == 'gun':
            changed = rescale(r, CAP_GUN.get(gtype.get(rid), CAP_GUN_DEFAULT))
            if path.startswith(('data/zeta/', 'data/helldiver2/')) and gtype.get(rid) in TIERS:
                metal, n = TIERS[gtype[rid]]
                r['materials'].append({'item': {'item': metal}, 'count': n})
                stats['gated'] += 1
                changed = True
            dd = gun_design.D.get(rid, {})
            if dd.get('cost', 1.0) > 1.0:
                for mm in r['materials']:
                    if value(mm) > 0 and mat_key(mm) not in RARE:
                        mm['count'] = math.ceil(mm.get('count', 1) * dd['cost'])
                stats['pricier'] = stats.get('pricier', 0) + 1
                changed = True
            if dd.get('avail') == 'loot':
                r['fabric:load_conditions'] = NEVER
                stats['loot_only'] = stats.get('loot_only', 0) + 1
                changed = True
        elif kind == 'attachment':
            changed = rescale(r, CAP_ATTACHMENT)
            if path.startswith(('data/zeta/', 'data/helldiver2/')):
                # 19 of them sit in shared tacz:scope/muzzle/grip/laser groups, so they fit ordinary guns too
                heavy = any(mat_key(m) in RARE for m in r['materials'])
                r['materials'].append({'item': {'item': 'ad_astra:calorite_plate' if heavy else 'ad_astra:desh_plate'}, 'count': 2})
                stats['gated_att'] = stats.get('gated_att', 0) + 1
                changed = True
        elif kind == 'ammo':
            count = res.get('count', 1)
            changed = rescale(r, ammo_cap(count))
            want = ammo_yield(count)
            more = min(want, max(count, AMMO_STACK.get(rid, 64)))  # never more than a stack from the table
            if more < want:
                # the stack caps the output: take the same saving out of the materials instead
                for mm in r['materials']:
                    if value(mm) > 0:
                        mm['count'] = max(1, round(mm.get('count', 1) * more / want))
                changed = True
            if more != count:
                res['count'] = more
                changed = True
            if all(mat_key(m) and not mat_key(m).startswith('tacz:') for m in r['materials']):
                ings = []
                for mm in r['materials']:
                    k = mat_key(mm)
                    one = {'item': SHEETS[k]} if k in SHEETS else ({'tag': k} if 'tag' in mm['item'] else {'item': k})
                    ings += [one] * mm.get('count', 1)
                if len(ings) <= 64:
                    out = {'item': 'tacz:ammo', 'count': max(1, math.floor(more * 1.5)), 'nbt': {'AmmoId': rid}}
                    cr = {'type': 'create:compacting', 'ingredients': ings, 'results': [out]}
                    if count < 10:
                        cr['heatRequirement'] = 'heated'
                    name = rid.split(':')[1]
                    hd = 'data/zeta/recipes/create_ammo_recipe/ammo/%s.json' % name
                    cpath = hd if hd in hd_create else 'data/prominence_tacz/recipes/compacting/%s/%s.json' % tuple(rid.split(':'))
                    hd_create.discard(cpath)
                    z.writestr(cpath, json.dumps(cr, indent=1))
                    stats['create'] += 1
        if changed:
            z.writestr(path, json.dumps(r, indent=1))
            stats[kind] = stats.get(kind, 0) + 1
    # Helldivers compacting recipes for ammo it has no table recipe for: leave them, but report
    if hd_create:
        print('kept Helldivers create recipes:', sorted(os.path.basename(p) for p in hd_create))
    # Terminal workbench: desh plates instead of iron ingots
    for path, raw in files():
        if path == 'data/zeta/recipes/terminal.json':
            r = load(raw)
            r['key']['I'] = {'item': 'ad_astra:desh_plate'}
            z.writestr(path, json.dumps(r, indent=1))
print(OUT, stats)
