package prominence.taczscaling;

import net.minecraft.class_1291;
import net.minecraft.class_1309;
import net.minecraft.class_1320;
import net.minecraft.class_1324;
import net.minecraft.class_1329;
import net.minecraft.class_2378;
import net.minecraft.class_2960;
import net.minecraft.class_5132;
import net.minecraft.class_7923;

import java.util.ArrayList;
import java.util.EnumMap;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * Player attributes behind the per-weapon-class skill trees (config/puffish_skills/categories/guns_*).
 * One attribute per (class, stat): prominence:<class>_<stat>, e.g. prominence:sniper_headshot. Class "gun" = all guns;
 * the value used for a shot is gun_<stat> + <class>_<stat>. All default to 0; skill nodes add with the "addition"
 * operation; fractions: 0.10 = 10 %. Classes are TACZ gun types (CommonGunIndex.getType()).
 * Registered from a static initializer because PlayerAttributesMixin needs them during Bootstrap.
 * Intermediary: class_1320 EntityAttribute, class_1329 ClampedEntityAttribute, class_7923 Registries, class_2378 Registry.
 */
public final class GunAttrs {
    public enum Stat {
        // baked into the TACZ property cache (GunPerks.applyToCache)
        SPREAD("spread", -2, 0.9, true), HIP_SPREAD("hip_spread", -2, 0.9, true), MOVE_SPREAD("move_spread", -2, 0.9, true),
        ADS("ads", -2, 0.8, true), RPM("rpm", -0.8, 2, true), HEADSHOT("headshot", -0.8, 3, true),
        ARMOR_PIERCE("armor_pierce", -1, 1, true), RANGE("range", -0.9, 3, true), VELOCITY("velocity", -0.9, 3, true),
        PIERCE("pierce", 0, 10, true), KNOCKBACK("knockback", -2, 3, true), WEIGHT("weight", -2, 1, true),
        EXPLOSION_RADIUS("explosion_radius", -0.9, 3, true), IGNITE("ignite", 0, 1, true),
        // read at the moment of use
        RECOIL("recoil", -2, 0.9, false), DAMAGE("damage", -0.9, 5, false), DAMAGE_FULL_HP("damage_full_hp", -0.9, 5, false),
        DAMAGE_FAR("damage_far", -0.9, 5, false), DAMAGE_CLOSE("damage_close", -0.9, 5, false),
        DAMAGE_BURNING("damage_burning", -0.9, 5, false), DAMAGE_BODY("damage_body", -0.9, 5, false),
        DAMAGE_LOW_HP("damage_low_hp", -0.9, 5, false), EXPLOSION_DAMAGE("explosion_damage", -0.9, 5, false),
        AMMO_SAVE("ammo_save", 0, 0.5, false), HEADHUNTER("headhunter", 0, 1, false), FRENZY("frenzy", 0, 1, false),
        SUPPRESS("suppress", 0, 1, false), LIFESTEAL("lifesteal", 0, 0.5, false), CRIT("crit", 0, 1, false);

        public final String id;
        final double min, max;
        public final boolean cached;

        Stat(String id, double min, double max, boolean cached) {
            this.id = id;
            this.min = min;
            this.max = max;
            this.cached = cached;
        }
    }

    public static final String ALL_GUNS = "gun";
    public static final String[] CLASSES = {ALL_GUNS, "pistol", "smg", "shotgun", "rifle", "sniper", "mg", "rpg"};
    public static final List<class_1320> ALL = new ArrayList<>();
    private static final Map<String, EnumMap<Stat, class_1320>> BY_CLASS = new HashMap<>();

    static {
        for (String c : CLASSES) {
            EnumMap<Stat, class_1320> m = new EnumMap<>(Stat.class);
            for (Stat s : Stat.values()) {
                String name = c + "_" + s.id;
                class_1320 a = new class_1329("attribute.name.prominence." + name, 0.0, s.min, s.max).method_26829(true); // setTracked
                class_2378.method_10230(class_7923.field_41190, new class_2960("prominence", name), a);
                ALL.add(a);
                m.put(s, a);
            }
            BY_CLASS.put(c, m);
        }
    }

    /** "Боевой раж": +6 % gun damage per level (amplifier + 1), applied in GunPerks.onHurt */
    public static final class_1291 FRENZY_EFFECT = class_2378.method_10230(class_7923.field_41174,
            new class_2960("prominence", "gun_frenzy"), new FrenzyEffect());

    private GunAttrs() {
    }

    /** forces class init (registration); called from the mod initializer */
    public static void init() {
    }

    public static void addTo(class_5132.class_5133 builder) {
        for (class_1320 a : ALL) {
            builder.method_26867(a); // add
        }
    }

    private static double raw(class_1309 e, class_1320 a) {
        class_1324 inst = e.method_5996(a); // getAttributeInstance
        return inst == null ? 0.0 : inst.method_6194(); // getValue
    }

    /** stat for a shot with a gun of class cls (null/unknown = only the all-guns value) */
    public static double get(class_1309 e, String cls, Stat s) {
        double v = raw(e, BY_CLASS.get(ALL_GUNS).get(s));
        EnumMap<Stat, class_1320> m = cls == null || ALL_GUNS.equals(cls) ? null : BY_CLASS.get(cls);
        return m == null ? v : v + raw(e, m.get(s));
    }

    public static boolean on(class_1309 e, String cls, Stat s) {
        return get(e, cls, s) >= 0.5;
    }
}
