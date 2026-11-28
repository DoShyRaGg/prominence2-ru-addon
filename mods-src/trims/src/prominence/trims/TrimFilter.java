package prominence.trims;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.class_1792;
import net.minecraft.class_2378;
import net.minecraft.class_2960;
import net.minecraft.class_3489;
import net.minecraft.class_5321;
import net.minecraft.class_5455;
import net.minecraft.class_6862;
import net.minecraft.class_6880;
import net.minecraft.class_7923;
import net.minecraft.class_7924;
import net.minecraft.class_8054;

import java.io.Reader;
import java.lang.reflect.Field;
import java.lang.reflect.Modifier;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Collections;
import java.util.HashMap;
import java.util.HashSet;
import java.util.IdentityHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Set;

/**
 * All The Trims puts every item of the game into #minecraft:trim_materials, so the smithing table took anything as a
 * trim material and EMI listed the armor-trim recipes under every item. Only a few materials do something (Better Trims).
 * Kept in the tag (2026-11-26): the materials of data packs (vanilla ten, Illager Invasion platinum, Create
 * Goggles) and the items Better Trims gives an effect that is switched on in config/bettertrims-server.json (named like
 * one of its match strings, or "<match>_ingot"/"<match>_gem" for silver/platinum of any mod), and the good-looking ones
 * listed in config/prominence_trims.json (dragon's breath, glowstone, Botania/Spectrum gems...). The trim material registry
 * is left alone: armor already trimmed with another material keeps its trim.
 * Intermediary: class_5455 DynamicRegistryManager (method_30530 get), class_7924.field_42083 TRIM_MATERIAL,
 * class_8054 ArmorTrimMaterial (comp_1208 assetName, "dynamic" for All The Trims' own; comp_1209 ingredient),
 * class_3489.field_41891 #trim_materials, class_6880.comp_349 value.
 */
public final class TrimFilter {
    private TrimFilter() {
    }

    @SuppressWarnings({"unchecked", "rawtypes"})
    public static Map filter(class_2378<?> registry, Map tags, class_5455 drm) {
        if (registry != class_7923.field_41178 || tags == null || !tags.containsKey(class_3489.field_41891)
                || !FabricLoader.getInstance().isModLoaded("allthetrims")) {
            return tags;
        }
        try {
            List<class_6880<class_1792>> all = (List<class_6880<class_1792>>) tags.get(class_3489.field_41891);
            Set<class_1792> data = Collections.newSetFromMap(new IdentityHashMap<>());
            class_2378<class_8054> mats = drm.method_30530(class_7924.field_42083);
            for (Map.Entry<class_5321<class_8054>, class_8054> en : mats.method_29722()) {
                if (!"dynamic".equals(en.getValue().comp_1208())) {
                    data.add(en.getValue().comp_1209().comp_349());
                }
            }
            Set<String> names = effectNames();
            if (names == null) {
                return tags; // Better Trims not readable: leave the tag as All The Trims made it
            }
            Set<String> extra = new HashSet<>(TrimConfig.get().extras);
            List<class_6880<class_1792>> kept = new ArrayList<>();
            for (class_6880<class_1792> e : all) {
                class_1792 item = e.comp_349();
                class_2960 id = class_7923.field_41178.method_10221(item);
                if (data.contains(item) || names.contains(id.method_12832()) || extra.contains(id.toString())) {
                    kept.add(e);
                }
            }
            Map out = new HashMap(tags);
            out.put(class_3489.field_41891, List.copyOf(kept));
            System.out.println("[prominence_trims] trim materials: " + kept.size() + " of " + all.size()
                    + " items kept (data-pack materials + Better Trims effects that are on + " + extra.size() + " in prominence_trims.json)");
            return Collections.unmodifiableMap(out);
        } catch (Throwable t) {
            System.out.println("[prominence_trims] trim materials left as they are: " + t);
            return tags;
        }
    }

    /** item paths that get an enabled Better Trims effect: its match strings, plus "_ingot"/"_gem" forms */
    @SuppressWarnings("unchecked")
    private static Set<String> effectNames() throws Exception {
        if (!FabricLoader.getInstance().isModLoaded("bettertrims")) {
            return null;
        }
        Map<String, Boolean> enabled = new HashMap<>();
        Path cfg = FabricLoader.getInstance().getConfigDir().resolve("bettertrims-server.json");
        if (Files.exists(cfg)) {
            try (Reader r = Files.newBufferedReader(cfg)) {
                for (Map.Entry<String, JsonElement> en : JsonParser.parseReader(r).getAsJsonObject().entrySet()) {
                    if (en.getKey().startsWith("enable_") && en.getValue().isJsonPrimitive() && en.getValue().getAsJsonPrimitive().isBoolean()) {
                        enabled.put(en.getKey().substring(7), en.getValue().getAsBoolean());
                    }
                }
            }
        }
        Set<String> out = new HashSet<>();
        Class<?> c = Class.forName("com.bawnorton.bettertrims.effect.ArmorTrimEffects");
        for (Field f : c.getFields()) {
            if (!Modifier.isStatic(f.getModifiers()) || !f.getType().getSimpleName().equals("ArmorTrimEffect")) {
                continue;
            }
            if (!enabled.getOrDefault(f.getName().toLowerCase(Locale.ROOT), true)) {
                continue;
            }
            Object effect = f.get(null);
            Field mf = effect.getClass().getDeclaredField("material");
            mf.setAccessible(true);
            Object material = mf.get(effect);
            Field ml = material.getClass().getDeclaredField("matches");
            ml.setAccessible(true);
            for (String m : (List<String>) ml.get(material)) {
                out.add(m);
                out.add(m + "_ingot");
                out.add(m + "_gem");
            }
        }
        return out;
    }
}
