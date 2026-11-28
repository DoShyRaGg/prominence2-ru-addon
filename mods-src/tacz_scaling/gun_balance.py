"""gun_balance.py: per-gun TACZ damage multipliers -> config/prominence_tacz_gun_balance.json (read by prominence-tacz-scaling).

Gun packs use their own damage scales (Helldivers 32-63 per bullet at 480+ rpm, TACZ smg/rifles 40-50 DPS),
so raw TACZ damage was up to several times Prominence melee (diamond claymore ~11 DPS, Darkin Scythe ~12 DPS).
Progression: a gun's tier comes from its Gun Smith Table recipe in Prominence_tacz_balance.zip (tacz_balance.py):
  T0 iron/copper/gold (and loot-only period guns without a recipe), T1 diamond/emerald, T2 netherite/nether star,
  T3 desh (Moon), T4 ostrum (Mars), T5 calorite (Venus).
Each gun gets   tgt = BASE[class] * TIER[tier]
                sus <= tgt: m = 1 (untouched)
                sus >  tgt: m = min(CLAMP * tgt, tgt * (sus / tgt) ** KEEP) / sus
  sus    = sustained DPS at close range = mag * shot / (mag * interval + empty reload)
  shot   = damage (whole shot, split over pellets) + explosion damage;  interval = max(60 / rpm, bolt_action_time for manual action)
  KEEP   = how much of the excess over the target survives (0 = cut to the target, 1 = untouched)
  CLAMP  = no gun ends above CLAMP x its tier target
So a better tier always raises the bar, weak guns keep their numbers, strong ones keep their order.
Guns are only ever weakened (m <= 1). Unknown guns at runtime use classDefaults (class median m).

v3 (2026-11-24, problem: unique guns of one tier did not differ in strength): most modern guns share a recipe tier (46 T0
rifles: AK, M4, SCAR...), and the square-root compression left them all within a few % of each other. Among the
compressed guns of a class+tier (at least SPREAD_MIN of them, outliers above OUTLIER x target excluded) the final DPS is
re-spread around their median:  dps = median * (SPREAD_LO + (SPREAD_HI - SPREAD_LO) * score),
score = 0.5 * rank of native sustained DPS + 0.5 * rank of native damage per shot (0 = worst, 1 = best), so hard-hitting
guns end up stronger than spray guns of the same tier. Still only weakening (m <= 1), capped at CAP_T x target.
Fire rate, recoil and spread stay the gun pack's own (by design only damage changes).
Rerun after adding or updating a gun pack or tacz_balance.py:  python -X utf8 prominence_patches/tacz_scaling/gun_balance.py
"""
import glob, json, os, re, statistics, sys, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
MC = os.path.abspath(os.path.join(HERE, '..', '..'))
OUT = os.path.join(MC, 'config', 'prominence_tacz_gun_balance.json')
RECIPES = os.path.join(MC, 'config', 'paxi', 'datapacks', 'Prominence_tacz_balance.zip')

# sustained DPS of a median T0 (iron) gun of the class, before skills (iron sword ~10 DPS, diamond claymore ~11)
BASE = {'pistol': 8.0, 'smg': 12.0, 'rifle': 13.0, 'mg': 16.0, 'sniper': 10.0, 'shotgun': 13.0, 'rpg': 15.0}
TIER = {0: 1.0, 1: 1.3, 2: 1.7, 3: 2.2, 4: 2.8, 5: 3.5}
TIER_MATERIALS = [('calorite', 5), ('ostrum', 4), ('desh', 3), ('netherite', 2), ('nether_star', 2), ('diamond', 1), ('emerald', 1)]
KEEP = 0.5
CLAMP = 2.0
MIN_M = 0.02
SPREAD_LO, SPREAD_HI = 0.65, 1.45   # v3: weakest .. strongest compressed gun of a class+tier, x their median DPS
SPREAD_MIN = 4                      # fewer compressed guns in a class+tier: no re-spread
OUTLIER = 8.0                       # native DPS above OUTLIER x target (staffs, wonder weapons): keep the v2 number
CAP_T = 2.5                         # no re-spread gun ends above CAP_T x its tier target


def ranks(values):
    """0..1 rank of each value (ties share the average rank)"""
    order = sorted(range(len(values)), key=lambda i: values[i])
    r = [0.0] * len(values)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and values[order[j + 1]] == values[order[i]]:
            j += 1
        for k in range(i, j + 1):
            r[order[k]] = ((i + j) / 2) / max(1, len(values) - 1)
        i = j + 1
    return r


def respread(gs, tgt):
    comp = [g for g in gs if g['m'] < 0.999 and g['sus'] <= OUTLIER * tgt]
    if len(comp) < SPREAD_MIN:
        return 0
    med = statistics.median(g['sus'] * g['m'] for g in comp)
    rs, rh = ranks([g['sus'] for g in comp]), ranks([g['shot'] for g in comp])
    for g, a, b in zip(comp, rs, rh):
        score = 0.5 * a + 0.5 * b
        want = min(CAP_T * tgt, med * (SPREAD_LO + (SPREAD_HI - SPREAD_LO) * score))
        g['m'] = max(MIN_M, min(1.0, want / g['sus']))
    return len(comp)


def recipe_tiers():
    tiers = {}
    if not os.path.exists(RECIPES):
        print('!! no', RECIPES, '- every gun is T0 (run tacz_balance.py first)', file=sys.stderr)
        return tiers
    z = zipfile.ZipFile(RECIPES)
    for n in z.namelist():
        if not (n.endswith('.json') and '/recipes/' in n):
            continue
        d = json.loads(z.read(n))
        res = d.get('result') or {}
        if res.get('type') == 'gun':
            txt = json.dumps(d.get('materials', []))
            tiers[res['id']] = max([0] + [t for k, t in TIER_MATERIALS if k in txt])
    return tiers


def strip(t):
    t = re.sub(r'/\*[\s\S]*?\*/', '', t)
    return re.sub(r'(?m)(^|[^:"])//.*$', r'\1', t)


def load(read, n):
    try:
        return json.loads(strip(read(n).decode('utf-8', 'replace')))
    except Exception:
        return None


def collect():
    guns = []
    sys.path.insert(0, os.path.dirname(HERE))
    import gunpacks  # tacz/ folders and zips + packs bundled in mod jars (Elite X)
    for label, names, read in gunpacks.sources(MC):
        for n in names:
            m = re.match(r'data/([^/]+)/index/guns/(.+)\.json$', n)
            if not m:
                continue
            idx = load(read, n)
            if not idx or 'data' not in idx:
                continue
            ns, path = idx['data'].split(':', 1)
            d = load(read, 'data/%s/data/guns/%s.json' % (ns, path))
            if not d:
                print('!! no data for', m.group(1) + ':' + m.group(2), file=sys.stderr)
                continue
            b = d.get('bullet') or {}
            expl = b.get('explosion') or {}
            boom = float(expl.get('damage') or 0) if expl.get('explode') else 0.0  # "explode": false = unused block
            # bullet.damage is the whole shot: TACZ splits it over the pellets (EntityKineticBullet.applyShotgunDamageSpread)
            shot = float(b.get('damage') or 0) + boom
            interval = 60.0 / float(d.get('rpm') or 600)
            if d.get('bolt') == 'manual_action':
                interval = max(interval, float(d.get('bolt_action_time') or 0))
            reload = d.get('reload') or {}
            raw_mag = int(d.get('ammo_amount') or 1)
            mag = min(raw_mag, 1000)
            feed = reload.get('feed') or {}
            reload_t = float(feed.get('empty') or feed.get('tactical') or 2.5)
            # v4: tube/cylinder guns reload round by round from their animation; the packs' feed numbers are not comparable
            # (Gunpowder Revolution writes 10.5 s for a whole tube, Elite X 0.5 s, TACZ 2.1 s), so clamp to 1.5-5 s
            reload_t = min(5.0, max(1.5, reload_t))
            sus = mag * shot / (mag * interval + reload_t) if shot > 0 else 0.0
            heat = d.get('heat') or {}
            if shot > 0 and heat.get('max') and heat.get('per_shot'):
                # v4: heat-limited guns (minigun, Helldivers lasers): N shots until overheat, then the lock-out
                # (over_heat_time + cooling_delay, ms). Belt/fuel/infinite feeds never reload in practice.
                n = max(1, int(float(heat['max']) // float(heat['per_shot'])))
                pause = (float(heat.get('over_heat_time') or 0) + float(heat.get('cooling_delay') or 0)) / 1000.0
                if raw_mag >= 1000 or reload.get('type') in ('inventory', 'fuel') or 'ammo_amount' not in d or mag >= n:
                    sus = n * shot / (n * interval + pause)
            guns.append({'id': m.group(1) + ':' + m.group(2), 'type': str(idx.get('type', '')).lower(), 'shot': shot, 'sus': sus})
    return guns


def main():
    guns = [g for g in collect() if g['sus'] > 0 and g['type'] in BASE]
    tiers = recipe_tiers()
    groups = {}
    for g in guns:
        g['tier'] = tiers.get(g['id'], 0)
        groups.setdefault((g['type'], g['tier']), []).append(g)
    out, gun_tiers, by_class, report = {}, {}, {}, []
    for (cls, tier), gs in sorted(groups.items()):
        tgt = BASE[cls] * TIER[tier]
        for g in gs:
            # at or below the tier target: untouched; above: compressed towards it (order kept, never past CLAMP x target)
            want = g['sus'] if g['sus'] <= tgt else min(CLAMP * tgt, tgt * (g['sus'] / tgt) ** KEEP)
            g['m'] = max(MIN_M, min(1.0, want / g['sus']))
        before = sorted(g['sus'] * g['m'] for g in gs)
        n_re = respread(gs, tgt)
        for g in gs:
            out[g['id']] = round(g['m'], 4)
            gun_tiers[g['id']] = tier
            by_class.setdefault(cls, []).append(g['m'])
        after = sorted(g['sus'] * g['m'] for g in gs)
        report.append('%-8s T%d n=%3d  target %5.1f  DPS min %5.1f  median %5.1f  max %6.1f   re-spread %2d (v2 median %5.1f)' % (
            cls, tier, len(gs), tgt, after[0], statistics.median(after), after[-1], n_re, statistics.median(before)))
    defaults = {c: round(statistics.median(ms), 4) for c, ms in sorted(by_class.items())}
    doc = {
        '_comment': 'Generated by prominence_patches/tacz_scaling/gun_balance.py - per-gun TACZ damage multipliers (bullets and '
                    'explosions), applied on top of the ranged-damage formula in prominence_tacz_scaling.json. '
                    'Target sustained close-range DPS = baseDps[class] * tierFactor[tier]; tier from the gun recipe '
                    '(T0 iron .. T5 calorite); keepSpread = share of the gun packs\' own differences kept inside a class+tier. '
                    'Guns missing here use classDefaults.',
        'baseDps': BASE, 'tierFactor': {str(k): v for k, v in TIER.items()}, 'keepSpread': KEEP, 'clamp': CLAMP,
        'classDefaults': defaults, 'tiers': dict(sorted(gun_tiers.items())), 'guns': dict(sorted(out.items())),
    }
    with open(OUT, 'w', encoding='utf-8') as f:
        json.dump(doc, f, indent=2, ensure_ascii=False)
    print('\n'.join(report))
    print('wrote', OUT, len(out), 'guns')
    for gid in ('hamster:m1887', 'tacz:glock_17', 'tacz:deagle', 'tacz:ak47', 'tacz:m95', 'zeta:sg8', 'tacz:aa12'):
        g = next((x for x in guns if x['id'] == gid), None)
        if g and 'm' in g:
            print('  %-16s T%d shot %6.1f -> %6.1f   sus %7.1f -> %6.1f   x%.3f' % (
                gid, g['tier'], g['shot'], g['shot'] * g['m'], g['sus'], g['sus'] * g['m'], g['m']))


MAX_M = 3.0   # v4: a weak gun may be raised at most 3x (single shots, rare finds)


def main_v4():
    """v4 (2026-11-24): every gun hand-placed in gun_design.py - DPS = ANCHOR(class, tier) * rel, up or down."""
    sys.path.insert(0, HERE)
    import gun_design as gd
    guns = [g for g in collect() if g['type'] in gd.BASE]
    tiers = recipe_tiers()
    out, gun_tiers, by_class, missing, report = {}, {}, {}, [], []
    for g in guns:
        d = gd.D.get(g['id'])
        if d is None:
            missing.append(g['id'])
            d = {'rel': 1.0}
        tier = d.get('tier', tiers.get(g['id'], 0))
        anchor = gd.BASE[g['type']] * gd.TIER[tier] * gd.K[g['type']]
        if d.get('shot'):
            m = d['shot'] / g['shot'] if g['shot'] > 0 else 1.0
        elif d.get('rel') is None or g['sus'] <= 0:
            m = 1.0
        else:
            m = anchor * d['rel'] / g['sus']
        g.update(m=max(MIN_M, min(MAX_M, m)), tier=tier, anchor=anchor, rel=d.get('rel'))
        out[g['id']] = round(g['m'], 4)
        gun_tiers[g['id']] = tier
        by_class.setdefault(g['type'], []).append(g['m'])
    defaults = {c: round(statistics.median(ms), 4) for c, ms in sorted(by_class.items())}
    doc = {
        '_comment': 'Generated by prominence_patches/tacz_scaling/gun_balance.py v4 from gun_design.py (hand-made per gun): '
                    'per-gun TACZ damage multipliers (bullets and explosions), applied on top of the ranged-damage formula in '
                    'prominence_tacz_scaling.json. Sustained close-range DPS = baseDps[class] * tierFactor[tier] * level[class] * rel. '
                    'Guns missing here use classDefaults.',
        'baseDps': gd.BASE, 'tierFactor': {str(k): v for k, v in gd.TIER.items()}, 'level': gd.K, 'maxMultiplier': MAX_M,
        'classDefaults': defaults, 'tiers': dict(sorted(gun_tiers.items())), 'guns': dict(sorted(out.items())),
    }
    with open(OUT, 'w', encoding='utf-8') as f:
        json.dump(doc, f, indent=2, ensure_ascii=False)
    for g in sorted(guns, key=lambda g: (g['type'], g['tier'], -g['sus'] * g['m'])):
        report.append('%-26s %-7s T%d rel %-4s shot %6.1f -> %6.1f   DPS %7.1f -> %6.1f  x%.3f%s' % (
            g['id'], g['type'], g['tier'], g['rel'], g['shot'], g['shot'] * g['m'], g['sus'], g['sus'] * g['m'], g['m'],
            '  CAPPED' if g['m'] in (MIN_M, MAX_M) else ''))
    if '--report' in sys.argv:
        print('\n'.join(report))
    print('wrote', OUT, len(out), 'guns;', len(missing), 'not in gun_design.py:', missing)


if __name__ == '__main__':
    main_v4()
