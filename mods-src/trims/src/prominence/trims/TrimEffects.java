package prominence.trims;

import net.minecraft.class_1291;
import net.minecraft.class_1293;
import net.minecraft.class_1304;
import net.minecraft.class_1320;
import net.minecraft.class_1322;
import net.minecraft.class_1324;
import net.minecraft.class_1799;
import net.minecraft.class_2487;
import net.minecraft.class_2960;
import net.minecraft.class_3222;
import net.minecraft.class_7923;
import net.minecraft.server.MinecraftServer;

import java.nio.charset.StandardCharsets;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import java.util.WeakHashMap;

/**
 * Effects of the decorative trim materials (2026-11-26: the pretty materials kept by TrimFilter had no
 * effect; the hard ones stronger). Once a second per player: the trims on the four armor pieces are counted by
 * material (NBT Trim.material = the item id for All The Trims' materials); when the counts change, one temporary
 * attribute modifier per material and attribute is set to (per-piece value x pieces), or removed. Temporary modifiers
 * are not saved, a new player entity (login, respawn) is set up again. Status effects are refreshed while their
 * condition holds (ambient, no particles, 20 s, only when the player has none or ours is running low).
 * Intermediary: class_3222 ServerPlayerEntity, method_6118 getEquippedStack, class_1304 HEAD/CHEST/LEGS/FEET,
 * method_7941 getSubNbt, method_5996 getAttributeInstance, class_1324 (method_6200 removeModifier(UUID),
 * method_26835 addTemporaryModifier), class_1322 EntityAttributeModifier, class_1322.class_1323 Operation
 * (field_6328 ADDITION, 6330 MULTIPLY_BASE, 6331 MULTIPLY_TOTAL), method_6112 getStatusEffect, method_6092
 * addStatusEffect, method_6016 removeStatusEffect, method_5869 isSubmergedInWater, method_5721 isTouchingWaterOrRain.
 */
final class TrimEffects {
    private record Mod(String material, String key, String attribute, class_1322.class_1323 op) {
    }

    private record Status(String material, String key, String effect, int amplifier, int condition) {
    }

    private static final int ALWAYS = 0, SUBMERGED = 1, WET = 2;
    private static final class_1322.class_1323 ADD = class_1322.class_1323.field_6328, BASE = class_1322.class_1323.field_6330,
            TOTAL = class_1322.class_1323.field_6331;

    // operations as the pack's own skill trees and Zenith affixes use these attributes
    private static final List<Mod> MODS = List.of(
            new Mod("minecraft:glowstone_dust", "glowstone_dust_healing_received", "zenith_attributes:healing_received", TOTAL),
            new Mod("minecraft:blaze_powder", "blaze_powder_fire_spell_power", "spell_power:fire", BASE),
            new Mod("minecraft:blaze_powder", "blaze_powder_fire_damage", "zenith_attributes:fire_damage", ADD),
            new Mod("spectrum:citrine_shard", "citrine_shard_luck", "minecraft:generic.luck", ADD),
            new Mod("spectrum:topaz_shard", "topaz_shard_mining_speed", "zenith_attributes:mining_speed", ADD),
            new Mod("botania:manasteel_ingot", "manasteel_ingot_spell_haste", "spell_power:haste", BASE),
            new Mod("minecraft:shulker_shell", "shulker_shell_armor", "minecraft:generic.armor", BASE),
            new Mod("minecraft:heart_of_the_sea", "heart_of_the_sea_max_health", "minecraft:generic.max_health", BASE),
            new Mod("spectrum:onyx_shard", "onyx_shard_crit_damage", "zenith_attributes:crit_damage", ADD),
            new Mod("spectrum:moonstone_shard", "moonstone_shard_dodge", "zenith_attributes:dodge_chance", ADD),
            new Mod("ae2:fluix_crystal", "fluix_crystal_attack_speed", "minecraft:generic.attack_speed", BASE),
            new Mod("archon:glisteel_ingot", "glisteel_ingot_melee_damage", "minecraft:generic.attack_damage", TOTAL),
            new Mod("botania:elementium_ingot", "elementium_ingot_pixie_chance", "botania:pixie_spawn_chance", ADD),
            new Mod("deeperdarker:soul_crystal", "soul_crystal_life_steal", "zenith_attributes:life_steal", ADD),
            new Mod("minecraft:dragon_breath", "dragon_breath_arcane_spell_power", "spell_power:arcane", BASE),
            new Mod("botania:terrasteel_ingot", "terrasteel_ingot_max_health", "minecraft:generic.max_health", BASE),
            new Mod("botania:terrasteel_ingot", "terrasteel_ingot_armor_toughness", "minecraft:generic.armor_toughness", BASE),
            new Mod("minecraft:nether_star", "nether_star_max_health", "minecraft:generic.max_health", BASE),
            new Mod("minecraft:nether_star", "nether_star_melee_damage", "minecraft:generic.attack_damage", TOTAL),
            new Mod("minecraft:nether_star", "nether_star_ranged_damage", "ranged_weapon:damage", TOTAL),
            new Mod("minecraft:nether_star", "nether_star_gun_damage", "prominence:gun_damage", ADD));

    private static final List<Status> STATUS = List.of(
            new Status("minecraft:glow_ink_sac", "glow_ink_sac_underwater_vision_pieces", "minecraft:night_vision", 0, SUBMERGED),
            new Status("minecraft:heart_of_the_sea", "heart_of_the_sea_conduit_pieces", "minecraft:conduit_power", 0, WET),
            new Status("botania:terrasteel_ingot", "terrasteel_ingot_regeneration_pieces", "minecraft:regeneration", 0, ALWAYS));

    private static final class_1304[] ARMOR = {class_1304.field_6169, class_1304.field_6174, class_1304.field_6172, class_1304.field_6166};
    private static final Map<class_3222, Map<String, Integer>> APPLIED = new WeakHashMap<>();
    private static final Set<String> warned = new HashSet<>();
    private static TrimConfig appliedConfig;

    private TrimEffects() {
    }

    static void tick(MinecraftServer server) {
        if (server.method_3780() % 20 != 0) {
            return;
        }
        TrimConfig cfg = TrimConfig.get();
        if (cfg != appliedConfig) { // numbers changed: set everyone up again
            appliedConfig = cfg;
            APPLIED.clear();
        }
        for (class_3222 p : server.method_3760().method_14571()) {
            try {
                update(p, cfg);
            } catch (Throwable t) {
                warn("update", t.toString());
            }
        }
    }

    private static void update(class_3222 p, TrimConfig cfg) {
        Map<String, Integer> counts = new HashMap<>();
        for (class_1304 slot : ARMOR) {
            class_1799 s = p.method_6118(slot);
            if (s.method_7960()) {
                continue;
            }
            class_2487 trim = s.method_7941("Trim");
            if (trim != null) {
                counts.merge(trim.method_10558("material"), 1, Integer::sum);
            }
        }
        if (!counts.equals(APPLIED.get(p))) {
            for (Mod m : MODS) {
                modifier(p, m, counts.getOrDefault(m.material, 0) * cfg.value(m.key));
            }
            if (p.method_6032() > p.method_6063()) {
                p.method_6033(p.method_6063());
            }
            APPLIED.put(p, counts);
        }
        for (Status s : STATUS) {
            int need = (int) cfg.value(s.key);
            int have = counts.getOrDefault(s.material, 0);
            if (need <= 0 || have < need) {
                continue;
            }
            if (s.condition == SUBMERGED && !p.method_5869() || s.condition == WET && !p.method_5721()) {
                continue;
            }
            class_1291 effect = class_7923.field_41174.method_10223(new class_2960(s.effect));
            if (effect == null) {
                continue;
            }
            class_1293 cur = p.method_6112(effect);
            if (cur == null || cur.method_5578() == s.amplifier && cur.method_5584() < 220) {
                p.method_6092(new class_1293(effect, 400, s.amplifier, true, false, true));
            }
        }
        int stars = counts.getOrDefault("minecraft:nether_star", 0);
        int needStars = (int) cfg.value("nether_star_wither_immunity_pieces");
        if (needStars > 0 && stars >= needStars) {
            class_1291 wither = class_7923.field_41174.method_10223(new class_2960("minecraft:wither"));
            if (wither != null && p.method_6112(wither) != null) {
                p.method_6016(wither);
            }
        }
    }

    private static void modifier(class_3222 p, Mod m, double amount) {
        class_1320 attr = class_7923.field_41190.method_10223(new class_2960(m.attribute));
        if (attr == null) {
            warn(m.attribute, "attribute not registered (mod missing?)");
            return;
        }
        class_1324 inst = p.method_5996(attr);
        if (inst == null) {
            return;
        }
        UUID id = UUID.nameUUIDFromBytes(("prominence_trims:" + m.material + ":" + m.attribute).getBytes(StandardCharsets.UTF_8));
        inst.method_6200(id);
        if (amount != 0) {
            inst.method_26835(new class_1322(id, "Prominence trim " + m.material, amount, m.op));
        }
    }

    private static void warn(String what, String why) {
        if (warned.add(what)) {
            System.out.println("[prominence_trims] " + what + ": " + why);
        }
    }
}
