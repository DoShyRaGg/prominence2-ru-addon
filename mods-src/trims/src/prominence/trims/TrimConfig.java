package prominence.trims;

import com.google.gson.GsonBuilder;
import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import net.fabricmc.loader.api.FabricLoader;

import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * config/prominence_trims.json: the extra trim materials kept in #minecraft:trim_materials (TrimFilter) and the numbers
 * of their effects (TrimEffects; the tooltip mod reads the same numbers). Re-read when the file changes; keys missing
 * from an older file are added with their defaults.
 * Balance (2026-11-26): a skill-tree node of the pack gives +2.5..5% of a stat, a Zenith affix +10..20% per item,
 * Better Trims' diamond trim 2.5% less damage per piece. Common materials ~2-5% per piece, mid ~2-4% with rarer
 * stats, the hardest (terrasteel, nether star) several stats or a set bonus.
 */
public final class TrimConfig {
    static final List<String> DEFAULT_EXTRAS = List.of(
            "minecraft:dragon_breath", "minecraft:glowstone_dust", "minecraft:blaze_powder", "minecraft:nether_star",
            "minecraft:prismarine_crystals", "minecraft:glow_ink_sac", "minecraft:heart_of_the_sea", "minecraft:shulker_shell",
            "botania:manasteel_ingot", "botania:terrasteel_ingot", "botania:elementium_ingot", "botania:mana_diamond",
            "spectrum:topaz_shard", "spectrum:citrine_shard", "spectrum:onyx_shard", "spectrum:moonstone_shard",
            "ae2:fluix_crystal", "create:polished_rose_quartz", "archon:glisteel_ingot", "deeperdarker:soul_crystal");

    /** per piece unless the key ends with _pieces (pieces needed for a status effect) */
    static final Map<String, Double> DEFAULTS = new LinkedHashMap<>();

    static {
        DEFAULTS.put("glowstone_dust_healing_received", 0.04);
        DEFAULTS.put("glow_ink_sac_underwater_vision_pieces", 2.0);
        DEFAULTS.put("blaze_powder_fire_spell_power", 0.03);
        DEFAULTS.put("blaze_powder_fire_damage", 0.5);
        DEFAULTS.put("citrine_shard_luck", 0.5);
        DEFAULTS.put("topaz_shard_mining_speed", 0.05);
        DEFAULTS.put("manasteel_ingot_spell_haste", 0.02);
        DEFAULTS.put("shulker_shell_armor", 0.04);
        DEFAULTS.put("heart_of_the_sea_max_health", 0.02);
        DEFAULTS.put("heart_of_the_sea_conduit_pieces", 4.0);
        DEFAULTS.put("onyx_shard_crit_damage", 0.05);
        DEFAULTS.put("moonstone_shard_dodge", 0.02);
        DEFAULTS.put("fluix_crystal_attack_speed", 0.03);
        DEFAULTS.put("glisteel_ingot_melee_damage", 0.025);
        DEFAULTS.put("elementium_ingot_pixie_chance", 0.04);
        DEFAULTS.put("soul_crystal_life_steal", 0.02);
        DEFAULTS.put("dragon_breath_arcane_spell_power", 0.04);
        DEFAULTS.put("terrasteel_ingot_max_health", 0.03);
        DEFAULTS.put("terrasteel_ingot_armor_toughness", 0.05);
        DEFAULTS.put("terrasteel_ingot_regeneration_pieces", 4.0);
        DEFAULTS.put("nether_star_max_health", 0.04);
        DEFAULTS.put("nether_star_melee_damage", 0.04);
        DEFAULTS.put("nether_star_ranged_damage", 0.04);
        DEFAULTS.put("nether_star_gun_damage", 0.04);
        DEFAULTS.put("nether_star_wither_immunity_pieces", 2.0);
    }

    public final List<String> extras;
    public final Map<String, Double> values;
    private static TrimConfig current;
    private static long stamp = Long.MIN_VALUE;

    private TrimConfig(List<String> extras, Map<String, Double> values) {
        this.extras = Collections.unmodifiableList(extras);
        this.values = Collections.unmodifiableMap(values);
    }

    public double value(String key) {
        return values.getOrDefault(key, DEFAULTS.getOrDefault(key, 0.0));
    }

    static Path file() {
        return FabricLoader.getInstance().getConfigDir().resolve("prominence_trims.json");
    }

    public static synchronized TrimConfig get() {
        Path file = file();
        try {
            long now = Files.exists(file) ? Files.getLastModifiedTime(file).toMillis() : -1;
            if (current != null && now == stamp) {
                return current;
            }
            List<String> extras = new ArrayList<>(DEFAULT_EXTRAS);
            Map<String, Double> values = new LinkedHashMap<>(DEFAULTS);
            boolean complete = false;
            if (now >= 0) {
                JsonObject o = JsonParser.parseString(Files.readString(file)).getAsJsonObject();
                if (o.has("extra_trim_materials")) {
                    extras.clear();
                    for (JsonElement e : o.getAsJsonArray("extra_trim_materials")) {
                        extras.add(e.getAsString());
                    }
                }
                complete = o.has("extra_trim_materials") && o.has("effects");
                if (o.has("effects")) {
                    JsonObject eff = o.getAsJsonObject("effects");
                    for (String k : DEFAULTS.keySet()) {
                        if (eff.has(k)) {
                            values.put(k, eff.get(k).getAsDouble());
                        } else {
                            complete = false;
                        }
                    }
                }
            }
            if (!complete) {
                write(file, extras, values);
                now = Files.getLastModifiedTime(file).toMillis();
            }
            current = new TrimConfig(extras, values);
            stamp = now;
        } catch (Exception e) {
            System.out.println("[prominence_trims] config/prominence_trims.json not readable, defaults used: " + e);
            if (current == null) {
                current = new TrimConfig(new ArrayList<>(DEFAULT_EXTRAS), new LinkedHashMap<>(DEFAULTS));
            }
        }
        return current;
    }

    private static void write(Path file, List<String> extras, Map<String, Double> values) throws Exception {
        JsonObject o = new JsonObject();
        o.addProperty("_comment", "Prominence trims. extra_trim_materials: items kept as armor-trim materials besides the vanilla/data-pack ones "
                + "and those with a Better Trims effect (applies on world load or /reload). effects: numbers of the trim effects of "
                + "prominence_trims, per armor piece (0.04 = 4%), keys ending in _pieces = pieces needed for that status effect (0 = off).");
        JsonArray a = new JsonArray();
        extras.forEach(a::add);
        o.add("extra_trim_materials", a);
        JsonObject eff = new JsonObject();
        values.forEach(eff::addProperty);
        o.add("effects", eff);
        Files.writeString(file, new GsonBuilder().setPrettyPrinting().create().toJson(o));
    }
}
