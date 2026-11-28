package prominence.taczscaling;

import com.google.gson.GsonBuilder;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import net.fabric_extras.ranged_weapon.api.EntityAttributes_RangedWeapon;
import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.class_1297;
import net.minecraft.class_1309;
import net.minecraft.class_1324;
import net.minecraft.class_2960;

import java.nio.file.Files;
import java.nio.file.Path;
import java.util.HashMap;
import java.util.Map;

/**
 * TACZ damage * globalMultiplier * gunBalance[gun] * (1 + ranged_weapon:damage / damageScalingFactor).
 * damageScalingFactor 6 = the Ranged Weapon API bow baseline (arrow damage x attribute / 6), so skill-tree ranged damage
 * helps guns about as much as bows (0.85, the Gun Scaling value, made the archer path worth ~x11 on guns).
 * gunBalance = config/prominence_tacz_gun_balance.json from gun_balance.py (per-gun, class defaults for unknown guns).
 * Written against intermediary names: class_1297 Entity, class_1309 LivingEntity, class_1324 AttributeInstance.
 */
public final class Scaling {
    private static double factor = 6.0;
    private static double global = 1.0;
    private static boolean explosions = true;
    private static boolean gunTreesScaleMobs = false; // Simply Skills mob scaling counts guns_* tree points (SkillsDas)
    private static String compatKey = "key.keyboard.w"; // CompatHold: key held over a gun/attachment, like Create's Ponder
    private static int compatHoldMs = 500;

    public static String compatKey() {
        load();
        return compatKey;
    }

    public static int compatHoldMs() {
        load();
        return compatHoldMs;
    }
    private static final Map<String, Double> GUNS = new HashMap<>();
    private static final Map<String, Double> CLASS_DEFAULTS = new HashMap<>();
    private static volatile boolean loaded;

    /** per-gun damage multiplier from the balance file (1 when the gun and its class are unknown) */
    public static float gunMultiplier(class_2960 gunId) {
        load();
        if (gunId == null) {
            return 1.0f;
        }
        Double m = GUNS.get(gunId.toString());
        if (m == null) {
            m = CLASS_DEFAULTS.get(GunClasses.of(gunId));
        }
        return m == null ? 1.0f : m.floatValue();
    }

    public static float globalMultiplier() {
        load();
        return (float) global;
    }

    private static void loadBalance() {
        Path path = FabricLoader.getInstance().getConfigDir().resolve("prominence_tacz_gun_balance.json");
        if (!Files.exists(path)) {
            System.err.println("[prominence_tacz_scaling] no " + path + ": gun damage is not balanced (run gun_balance.py)");
            return;
        }
        try {
            JsonObject o = JsonParser.parseString(Files.readString(path)).getAsJsonObject();
            if (o.has("guns")) {
                for (Map.Entry<String, JsonElement> e : o.getAsJsonObject("guns").entrySet()) {
                    GUNS.put(e.getKey(), e.getValue().getAsDouble());
                }
            }
            if (o.has("classDefaults")) {
                for (Map.Entry<String, JsonElement> e : o.getAsJsonObject("classDefaults").entrySet()) {
                    CLASS_DEFAULTS.put(e.getKey(), e.getValue().getAsDouble());
                }
            }
            System.out.println("[prominence_tacz_scaling] gun balance: " + GUNS.size() + " guns, " + CLASS_DEFAULTS.size()
                    + " class defaults, ranged factor " + factor);
        } catch (Exception e) {
            System.err.println("[prominence_tacz_scaling] bad gun balance " + path + ": " + e);
        }
    }

    public static boolean gunTreesScaleMobs() {
        load();
        return gunTreesScaleMobs;
    }

    private Scaling() {
    }

    private static synchronized void load() {
        if (loaded) {
            return;
        }
        Path path = FabricLoader.getInstance().getConfigDir().resolve("prominence_tacz_scaling.json");
        try {
            if (Files.exists(path)) {
                JsonObject o = JsonParser.parseString(Files.readString(path)).getAsJsonObject();
                if (o.has("damageScalingFactor")) {
                    factor = Math.max(0.01, o.get("damageScalingFactor").getAsDouble());
                }
                if (o.has("globalMultiplier")) {
                    global = Math.max(0.0, o.get("globalMultiplier").getAsDouble());
                }
                if (o.has("scaleExplosions")) {
                    explosions = o.get("scaleExplosions").getAsBoolean();
                }
                if (o.has("gunTreesScaleMobs")) {
                    gunTreesScaleMobs = o.get("gunTreesScaleMobs").getAsBoolean();
                }
                if (o.has("compatKey")) {
                    compatKey = o.get("compatKey").getAsString();
                }
                if (o.has("compatHoldMs")) {
                    compatHoldMs = Math.max(0, o.get("compatHoldMs").getAsInt());
                }
            } else {
                JsonObject o = new JsonObject();
                o.addProperty("_comment", "TACZ bullet damage = damage * globalMultiplier * per-gun balance (prominence_tacz_gun_balance.json) "
                        + "* (1 + ranged_weapon:damage / damageScalingFactor). 6 = bow baseline of the Ranged Weapon API. Higher factor = smaller bonus.");
                o.addProperty("damageScalingFactor", factor);
                o.addProperty("globalMultiplier", global);
                o.addProperty("scaleExplosions", explosions);
                o.addProperty("gunTreesScaleMobs", gunTreesScaleMobs);
                o.addProperty("compatKey", compatKey);
                o.addProperty("compatHoldMs", compatHoldMs);
                Files.writeString(path, new GsonBuilder().setPrettyPrinting().create().toJson(o));
            }
        } catch (Exception e) {
            System.err.println("[prominence_tacz_scaling] bad config " + path + ": " + e);
        }
        loadBalance();
        loaded = true;
    }

    private static double skillTerm(class_1297 owner) {
        double attr = 0.0;
        if (owner instanceof class_1309 living) {
            class_1324 inst = living.method_5996(EntityAttributes_RangedWeapon.DAMAGE.attribute); // getAttribute
            if (inst != null) {
                attr = Math.max(0.0, inst.method_6194()); // getValue
            }
        }
        return 1.0 + attr / factor;
    }

    /** ranged-skill part only: 1 + ranged_weapon:damage / factor (tooltip) */
    public static float skillMultiplier(class_1297 owner) {
        load();
        return (float) skillTerm(owner);
    }

    /** Multiplier for damage dealt by a projectile whose owner is {@code owner} (may be null); the per-gun part is separate. */
    public static float multiplier(class_1297 owner) {
        load();
        return (float) (global * skillTerm(owner));
    }

    public static float explosionMultiplier(class_1297 owner, net.minecraft.class_2960 gunId) {
        load();
        float m = (explosions ? multiplier(owner) : (float) global) * gunMultiplier(gunId);
        if (owner instanceof class_1309 living) { // weapon-class skill trees: <class>_explosion_damage
            m *= (float) Math.max(0.1, 1.0 + GunAttrs.get(living, GunClasses.of(gunId), GunAttrs.Stat.EXPLOSION_DAMAGE));
        }
        return m;
    }
}
