package prominence.taczscaling;

import cn.sh1rocu.tacz.api.LogicalSide;
import com.tacz.guns.api.GunProperties;
import com.tacz.guns.api.GunProperty;
import com.tacz.guns.api.TimelessAPI;
import com.tacz.guns.api.event.common.AttachmentPropertyEvent;
import com.tacz.guns.api.event.common.EntityHurtByGunEvent;
import com.tacz.guns.api.event.common.EntityKillByGunEvent;
import com.tacz.guns.api.item.IGun;
import com.tacz.guns.item.ModernKineticGunScriptAPI;
import com.tacz.guns.resource.modifier.AttachmentCacheProperty;
import com.tacz.guns.resource.modifier.AttachmentPropertyManager;
import com.tacz.guns.resource.pojo.data.gun.ExplosionData;
import com.tacz.guns.resource.pojo.data.gun.Ignite;
import com.tacz.guns.resource.pojo.data.gun.InaccuracyType;
import com.tacz.guns.util.AttachmentDataUtils;
import net.minecraft.class_1293;
import net.minecraft.class_1294;
import net.minecraft.class_1297;
import net.minecraft.class_1309;
import net.minecraft.class_1657;
import net.minecraft.class_1799;
import net.minecraft.class_2398;
import net.minecraft.class_2960;
import net.minecraft.class_3218;
import org.apache.logging.log4j.LogManager;
import org.apache.logging.log4j.Logger;
import prominence.taczscaling.GunAttrs.Stat;

import java.util.EnumMap;
import java.util.Map;
import java.util.WeakHashMap;

/**
 * Effects of the per-weapon-class skill trees, all through TACZ's public Fabric events. Every value is looked up for the
 * class of the gun involved (GunClasses), so a sniper skill never touches a pistol.
 * - AttachmentPropertyEvent: TACZ rebuilds a gun's property cache (spread, ADS, RPM, headshot, pierce...) on draw/refit;
 *   the shooter comes from AttachmentManagerMixin because the event carries only the gun stack.
 * - EntityHurtByGunEvent.PRE/POST: conditional bullet damage, crits, suppression, lifesteal.
 * - EntityKillByGunEvent: headhunter refund, frenzy stacks.
 * Ammo saving is AmmoSaveMixin, recoil is the client CameraRecoilMixin.
 * Intermediary: class_1309 LivingEntity, class_1657 PlayerEntity, class_1297 Entity, class_1293 StatusEffectInstance,
 * class_1294 StatusEffects (field_5904 SPEED, field_5909 SLOWNESS), class_2398 ParticleTypes (field_11205 CRIT).
 */
public final class GunPerks {
    public static final Logger LOG = LogManager.getLogger("prominence_tacz_scaling");
    public static final ThreadLocal<class_1309> SHOOTER = new ThreadLocal<>();

    private static final Map<class_1309, Integer> SERVER_SEEN = new WeakHashMap<>();
    private static final Map<class_1309, Integer> CLIENT_SEEN = new WeakHashMap<>();
    private static boolean loggedCache, loggedHurt, loggedAmmo;

    private GunPerks() {
    }

    public static void register() {
        AttachmentPropertyEvent.CALLBACK.register(e -> {
            class_1309 shooter = SHOOTER.get();
            if (shooter instanceof class_1657) {
                applyToCache(e.getCacheProperty(), shooter, GunClasses.ofStack(e.getGunItem()));
            }
        });
        EntityHurtByGunEvent.PRE.register(GunPerks::onHurt);
        EntityHurtByGunEvent.POST.register(GunPerks::onHurtPost);
        EntityKillByGunEvent.CALLBACK.register(GunPerks::onKill);
    }

    /** 1 + bonus, never below 0.1 (a reduction r is passed as -r) */
    private static double factor(double bonus) {
        return Math.max(0.1, 1.0 + bonus);
    }

    // ---------------------------------------------------------------- property cache

    static void applyToCache(AttachmentCacheProperty cache, class_1309 p, String cls) {
        try {
            double spread = GunAttrs.get(p, cls, Stat.SPREAD), hip = GunAttrs.get(p, cls, Stat.HIP_SPREAD), move = GunAttrs.get(p, cls, Stat.MOVE_SPREAD);
            if (spread != 0 || hip != 0 || move != 0) {
                scaleSpread(cache, GunProperties.INACCURACY, spread, hip, move, true);
                scaleSpread(cache, GunProperties.AIM_INACCURACY, spread, 0, move, false);
            }
            double ads = GunAttrs.get(p, cls, Stat.ADS);
            Float adsTime = ads != 0 ? cache.getCache(GunProperties.ADS_TIME) : null;
            if (adsTime != null) {
                cache.setCache(GunProperties.ADS_TIME, (float) Math.max(0.02, adsTime * factor(-ads)));
            }
            double rpm = GunAttrs.get(p, cls, Stat.RPM);
            Integer rounds = rpm != 0 ? cache.getCache(GunProperties.ROUNDS_PER_MINUTE) : null;
            if (rounds != null) {
                cache.setCache(GunProperties.ROUNDS_PER_MINUTE, (int) Math.max(1, Math.round(rounds * factor(rpm))));
            }
            double hs = GunAttrs.get(p, cls, Stat.HEADSHOT);
            Float head = hs != 0 ? cache.getCache(GunProperties.HEADSHOT_MULTIPLIER) : null;
            if (head != null) {
                double scaled = head * factor(hs);
                cache.setCache(GunProperties.HEADSHOT_MULTIPLIER, (float) (head >= 1f ? Math.max(1.0, scaled) : scaled));
            }
            double ap = GunAttrs.get(p, cls, Stat.ARMOR_PIERCE);
            Float armor = ap != 0 ? cache.getCache(GunProperties.ARMOR_IGNORE) : null;
            if (armor != null) {
                cache.setCache(GunProperties.ARMOR_IGNORE, (float) Math.min(1.0, Math.max(0.0, armor + ap)));
            }
            double range = GunAttrs.get(p, cls, Stat.RANGE);
            Float eff = range != 0 ? cache.getCache(GunProperties.EFFECTIVE_RANGE) : null;
            if (eff != null) {
                cache.setCache(GunProperties.EFFECTIVE_RANGE, (float) (eff * factor(range)));
            }
            double vel = GunAttrs.get(p, cls, Stat.VELOCITY);
            Float speed = vel != 0 ? cache.getCache(GunProperties.AMMO_SPEED) : null;
            if (speed != null) {
                cache.setCache(GunProperties.AMMO_SPEED, (float) (speed * factor(vel)));
            }
            long pierce = Math.round(GunAttrs.get(p, cls, Stat.PIERCE));
            Integer targets = pierce != 0 ? cache.getCache(GunProperties.PIERCE) : null;
            if (targets != null) {
                cache.setCache(GunProperties.PIERCE, (int) Math.max(1, targets + pierce));
            }
            double kb = GunAttrs.get(p, cls, Stat.KNOCKBACK);
            Float knock = kb != 0 ? cache.getCache(GunProperties.KNOCKBACK) : null;
            if (knock != null) {
                cache.setCache(GunProperties.KNOCKBACK, (float) Math.max(0.0, knock + kb));
            }
            double weight = GunAttrs.get(p, cls, Stat.WEIGHT);
            Float w = weight != 0 ? cache.getCache(GunProperties.WEIGHT) : null;
            if (w != null) {
                cache.setCache(GunProperties.WEIGHT, (float) Math.max(0.0, w * factor(-weight)));
            }
            double er = GunAttrs.get(p, cls, Stat.EXPLOSION_RADIUS);
            ExplosionData ex = er != 0 ? cache.getCache(GunProperties.EXPLOSION) : null;
            if (ex != null && ex.isExplode()) {
                cache.setCache(GunProperties.EXPLOSION, new ExplosionData(true, (float) (ex.getRadius() * factor(er)),
                        ex.getDamage(), ex.isKnockback(), ex.getDelay(), ex.isDestroyBlock()));
            }
            if (GunAttrs.on(p, cls, Stat.IGNITE)) {
                Ignite ig = cache.getCache(GunProperties.IGNITE);
                cache.setCache(GunProperties.IGNITE, new Ignite(true, ig != null && ig.isIgniteBlock()));
            }
            if (!loggedCache) {
                loggedCache = true;
                LOG.info("[prominence_tacz_scaling] gun skill stats active (property cache hook, class {})", cls);
            }
        } catch (RuntimeException ex) {
            LOG.warn("[prominence_tacz_scaling] could not apply gun skill stats: {}", ex.toString());
        }
    }

    private static void scaleSpread(AttachmentCacheProperty cache, GunProperty<Map<InaccuracyType, Float>> prop,
                                    double all, double hip, double move, boolean hipFire) {
        Map<InaccuracyType, Float> map = cache.getCache(prop);
        if (map == null || map.isEmpty()) {
            return;
        }
        Map<InaccuracyType, Float> out = new EnumMap<>(InaccuracyType.class);
        for (Map.Entry<InaccuracyType, Float> en : map.entrySet()) {
            InaccuracyType type = en.getKey();
            double k = factor(-all);
            if (hipFire && !type.isAim()) {
                k *= factor(-hip);
            }
            if (type == InaccuracyType.MOVE) {
                k *= factor(-move);
            }
            out.put(type, (float) (en.getValue() * k));
        }
        cache.setCache(prop, out);
    }

    /** re-run the cache when a skill changed the cached stats of the held gun's class (TACZ only rebuilds on draw/refit) */
    public static void refresh(class_1309 p, boolean client) {
        class_1799 stack = p.method_6047(); // getMainHandStack
        String cls = GunClasses.ofStack(stack);
        if (cls == null) {
            return;
        }
        int sig = cls.hashCode();
        for (Stat s : Stat.values()) {
            if (s.cached) {
                sig = 31 * sig + Double.hashCode(GunAttrs.get(p, cls, s));
            }
        }
        Map<class_1309, Integer> seen = client ? CLIENT_SEEN : SERVER_SEEN;
        Integer old = seen.put(p, sig);
        if (old == null || old.intValue() != sig) {
            AttachmentPropertyManager.postChangeEvent(p, stack);
        }
    }

    // ---------------------------------------------------------------- hits and kills

    static void onHurt(EntityHurtByGunEvent.Pre e) {
        if (e.getLogicalSide() != LogicalSide.SERVER || !(e.getAttacker() instanceof class_1657 a)) {
            return;
        }
        class_1297 target = e.getHurtEntity();
        if (target == null) {
            return;
        }
        String cls = GunClasses.of(e.getGunId());
        double m = 1.0 + GunAttrs.get(a, cls, Stat.DAMAGE);
        if (target instanceof class_1309 living) {
            float hp = living.method_6032(), max = living.method_6063(); // getHealth, getMaxHealth
            if (hp >= max - 0.01f) {
                m += GunAttrs.get(a, cls, Stat.DAMAGE_FULL_HP);
            }
            if (hp <= max * 0.3f) {
                m += GunAttrs.get(a, cls, Stat.DAMAGE_LOW_HP);
            }
        }
        float dist = a.method_5739(target); // distanceTo
        if (dist >= 30f) {
            m += GunAttrs.get(a, cls, Stat.DAMAGE_FAR);
        }
        if (dist <= 6f) {
            m += GunAttrs.get(a, cls, Stat.DAMAGE_CLOSE);
        }
        if (target.method_5809()) { // isOnFire
            m += GunAttrs.get(a, cls, Stat.DAMAGE_BURNING);
        }
        if (!e.isHeadShot()) {
            m += GunAttrs.get(a, cls, Stat.DAMAGE_BODY);
        }
        class_1293 frenzy = a.method_6112(GunAttrs.FRENZY_EFFECT); // getStatusEffect
        if (frenzy != null) {
            m += 0.06 * (frenzy.method_5578() + 1); // amplifier
        }
        m = Math.max(0.1, m);
        double crit = GunAttrs.get(a, cls, Stat.CRIT);
        if (crit > 0 && a.method_6051().method_43057() < crit) { // getRandom().nextFloat()
            m *= 1.5;
            if (a.method_37908() instanceof class_3218 world) { // crit sparks so the player sees it
                world.method_14199(class_2398.field_11205, target.method_23317(), target.method_23318() + target.method_17682() * 0.6,
                        target.method_23321(), 12, 0.3, 0.3, 0.3, 0.2);
            }
        }
        if (Math.abs(m - 1.0) > 1e-6) {
            e.setBaseAmount((float) (e.getBaseAmount() * m));
        }
        if (!loggedHurt) {
            loggedHurt = true;
            LOG.info("[prominence_tacz_scaling] gun skill damage hook active (class {}, x{})", cls, String.format("%.2f", m));
        }
    }

    static void onHurtPost(EntityHurtByGunEvent.Post e) {
        if (e.getLogicalSide() != LogicalSide.SERVER || !(e.getAttacker() instanceof class_1657 a)) {
            return;
        }
        String cls = GunClasses.of(e.getGunId());
        if (GunAttrs.on(a, cls, Stat.SUPPRESS) && e.getHurtEntity() instanceof class_1309 living && living.method_5805()) { // isAlive
            living.method_6092(new class_1293(class_1294.field_5909, 20, 0, false, true, true)); // Slowness I, 1 s
        }
        double steal = Math.min(0.5, GunAttrs.get(a, cls, Stat.LIFESTEAL));
        if (steal > 0 && e.getAmount() > 0) {
            a.method_6025((float) Math.min(e.getAmount() * steal, 6.0)); // heal, at most 3 hearts per hit
        }
    }

    static void onKill(EntityKillByGunEvent e) {
        if (e.getLogicalSide() != LogicalSide.SERVER || !(e.getAttacker() instanceof class_1657 p)) {
            return;
        }
        String cls = GunClasses.of(e.getGunId());
        if (e.isHeadShot() && GunAttrs.on(p, cls, Stat.HEADHUNTER)) {
            refundRound(p, e.getGunId());
            p.method_6092(new class_1293(class_1294.field_5904, 80, 0, false, false, true)); // Speed I, 4 s
        }
        if (GunAttrs.on(p, cls, Stat.FRENZY)) {
            class_1293 cur = p.method_6112(GunAttrs.FRENZY_EFFECT);
            int amp = cur == null ? 0 : Math.min(4, cur.method_5578() + 1);
            p.method_6092(new class_1293(GunAttrs.FRENZY_EFFECT, 160, amp, false, false, true)); // 8 s, up to V
        }
    }

    private static void refundRound(class_1657 p, class_2960 gunId) {
        class_1799 stack = p.method_6047();
        IGun gun = IGun.getIGunOrNull(stack);
        if (gun == null || gunId == null || !gunId.equals(gun.getGunId(stack)) || gun.useInventoryAmmo(stack) || gun.useDummyAmmo(stack)) {
            return;
        }
        TimelessAPI.getCommonGunIndex(gunId).ifPresent(index -> {
            int cap = AttachmentDataUtils.getAmmoCountWithAttachment(stack, index.getGunData());
            int cur = gun.getCurrentAmmoCount(stack);
            if (cur < cap) {
                gun.setCurrentAmmoCount(stack, cur + 1);
            }
        });
    }

    // ---------------------------------------------------------------- ammo

    /** AmmoSaveMixin: true = this shot costs nothing (server only, and only when the gun really has a round) */
    public static boolean freeShot(class_1309 shooter, ModernKineticGunScriptAPI api, class_2960 gunId) {
        if (!(shooter instanceof class_1657) || shooter.method_37908().field_9236) { // getWorld().isClient
            return false;
        }
        double chance = Math.min(0.5, GunAttrs.get(shooter, GunClasses.of(gunId), Stat.AMMO_SAVE));
        if (chance <= 0 || api.useInventoryAmmo() || (!api.hasAmmoInBarrel() && api.getAmmoCountInMagazine() <= 0)) {
            return false;
        }
        if (!loggedAmmo) {
            loggedAmmo = true;
            LOG.info("[prominence_tacz_scaling] gun ammo-saving hook active");
        }
        return shooter.method_6051().method_43057() < chance;
    }
}
