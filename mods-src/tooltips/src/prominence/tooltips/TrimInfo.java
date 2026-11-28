package prominence.tooltips;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.class_1074;
import net.minecraft.class_124;
import net.minecraft.class_1792;
import net.minecraft.class_1799;
import net.minecraft.class_2378;
import net.minecraft.class_2561;
import net.minecraft.class_2960;
import net.minecraft.class_310;
import net.minecraft.class_5321;
import net.minecraft.class_6862;
import net.minecraft.class_7923;
import net.minecraft.class_7924;
import net.minecraft.class_8054;

import java.io.Reader;
import java.lang.reflect.Field;
import java.lang.reflect.Method;
import java.lang.reflect.Modifier;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.IdentityHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;

/**
 * Armor trim materials: what the material gives as a trim, per Better Trims 2.3.2, with the numbers of
 * config/bettertrims-server.json. Better Trims decides by the trim material id (path) containing one of its match
 * strings ("iron", "ender", "prismarine"...), read here from its own ArmorTrimEffects by reflection, so the tooltip
 * follows the mod. All The Trims makes every item a trim material; to keep the noise down the line is shown only on the
 * natural materials: items in #minecraft:trim_materials, items named exactly like a match string (coal, ender_pearl...)
 * and "<match>_ingot"/"<match>_gem" (silver/platinum ingots of any mod). Since perf-fixes 1.5.0 the tag itself holds
 * only the materials that do something (TrimFilter), so the smithing table takes nothing else.
 * Texts: prominence_tooltips.trim.<effect> (templates, variables = flattened config, booleans 1/0).
 * Intermediary: class_8054 ArmorTrimMaterial (comp_1209 ingredient), class_6880.comp_349 value, class_7924.field_42083
 * TRIM_MATERIAL, field_41197 ITEM, class_5455.method_30530 get registry, class_2378.method_29722 entrySet.
 */
final class TrimInfo {
    private record Effect(String name, Object material, Method applies, List<String> matches) {
    }

    private static List<Effect> effects;
    private static Map<String, Double> cfg = new HashMap<>();
    private static long cfgStamp = Long.MIN_VALUE;
    private static Object lastRegistry;
    private static final Map<class_1792, String> MATERIAL_PATH = new IdentityHashMap<>();
    /** items whose trim material All The Trims made ("dynamic" asset: colours taken from the item) */
    private static final java.util.Set<class_1792> DYNAMIC = java.util.Collections.newSetFromMap(new IdentityHashMap<>());
    private static final class_6862<class_1792> TRIM_MATERIALS = class_6862.method_40092(class_7924.field_41197, new class_2960("trim_materials"));

    private TrimInfo() {
    }

    static void append(class_1799 stack, List<class_2561> lines, boolean ru) {
        if (!loadEffects()) {
            return;
        }
        class_2960 id = class_7923.field_41178.method_10221(stack.method_7909());
        String path = id.method_12832();
        String material = materialPath(stack.method_7909(), path);
        boolean natural = stack.method_31573(TRIM_MATERIALS);
        List<Effect> hits = new ArrayList<>();
        for (Effect e : effects) {
            boolean named = false;
            for (String m : e.matches) {
                if (path.equals(m) || path.equals(m + "_ingot") || path.equals(m + "_gem")) {
                    named = true;
                    break;
                }
            }
            if ((natural || named) && applies(e, material)) {
                hits.add(e);
            }
        }
        // prominence_trims: the decorative materials it kept got effects of their own (numbers: config/prominence_trims.json)
        String ownKey = "prominence_tooltips.ptrim." + id.method_12836() + "." + path;
        boolean own = natural && class_1074.method_4663(ownKey);
        if (hits.isEmpty() && !own) {
            if (natural && DYNAMIC.contains(stack.method_7909())) { // kept for its colours (prominence_trims TrimFilter): no effect
                lines.add(class_2561.method_43471("prominence_tooltips.trim.header").method_27692(class_124.field_1065));
                Tooltips.addWrapped(lines, Tooltips.raw("prominence_tooltips.trim.none"), class_124.field_1063);
            }
            return;
        }
        Map<String, Double> vars = config();
        lines.add(class_2561.method_43471("prominence_tooltips.trim.header").method_27692(class_124.field_1065));
        for (Effect e : hits) {
            String name = e.name.toLowerCase(Locale.ROOT);
            String key = "prominence_tooltips.trim." + name;
            if (vars.getOrDefault("enable_" + name, 1.0) == 0) {
                if (!own) { // dragon's breath, glowstone: Better Trims' effect is off, ours replaces it
                    Tooltips.addWrapped(lines, Tooltips.raw("prominence_tooltips.trim.off"), class_124.field_1063);
                }
            } else if (class_1074.method_4663(key)) {
                for (String l : Expr.fill(Tooltips.raw(key), vars, ru)) {
                    Tooltips.addWrapped(lines, l, class_124.field_1080);
                }
            }
        }
        if (own) {
            for (String l : Expr.fill(Tooltips.raw(ownKey), ownConfig(), ru)) {
                Tooltips.addWrapped(lines, l, class_124.field_1080);
            }
        }
    }

    private static Map<String, Double> own = new HashMap<>();
    private static long ownStamp = Long.MIN_VALUE;

    /** "effects" of config/prominence_trims.json (written by prominence_trims on its first start) */
    private static Map<String, Double> ownConfig() {
        Path file = FabricLoader.getInstance().getConfigDir().resolve("prominence_trims.json");
        try {
            long stamp = Files.exists(file) ? Files.getLastModifiedTime(file).toMillis() : -1;
            if (stamp != ownStamp) {
                ownStamp = stamp;
                Map<String, Double> m = new HashMap<>();
                if (stamp >= 0) {
                    try (Reader r = Files.newBufferedReader(file)) {
                        JsonObject o = JsonParser.parseReader(r).getAsJsonObject();
                        if (o.has("effects")) {
                            flatten("", o.getAsJsonObject("effects"), m);
                        }
                    }
                }
                own = m;
            }
        } catch (Exception e) {
            Tooltips.LOG.warn("prominence_trims.json not readable: {}", e.toString());
        }
        return own;
    }

    private static boolean applies(Effect e, String material) {
        try {
            return (Boolean) e.applies.invoke(e.material, (Object) new String[]{material});
        } catch (ReflectiveOperationException ex) {
            return false;
        }
    }

    @SuppressWarnings("unchecked")
    private static boolean loadEffects() {
        if (effects != null) {
            return !effects.isEmpty();
        }
        effects = new ArrayList<>();
        if (!FabricLoader.getInstance().isModLoaded("bettertrims")) {
            return false;
        }
        try {
            Class<?> c = Class.forName("com.bawnorton.bettertrims.effect.ArmorTrimEffects");
            for (Field f : c.getFields()) {
                if (!Modifier.isStatic(f.getModifiers()) || !f.getType().getSimpleName().equals("ArmorTrimEffect")) {
                    continue;
                }
                Object effect = f.get(null);
                Field mf = effect.getClass().getDeclaredField("material");
                mf.setAccessible(true);
                Object material = mf.get(effect);
                Field ml = material.getClass().getDeclaredField("matches");
                ml.setAccessible(true);
                Method applies = material.getClass().getMethod("appliesTo", String[].class);
                effects.add(new Effect(f.getName(), material, applies, new ArrayList<>((List<String>) ml.get(material))));
            }
        } catch (Throwable t) {
            Tooltips.LOG.warn("Better Trims effects not readable, trim tooltips off: {}", t.toString());
            effects.clear();
        }
        return !effects.isEmpty();
    }

    /** the trim material id path an item gives: from the trim material registry, else the item's own path */
    private static String materialPath(class_1792 item, String fallback) {
        class_310 mc = class_310.method_1551();
        if (mc.field_1687 == null) {
            return fallback;
        }
        class_2378<class_8054> reg = mc.field_1687.method_30349().method_30530(class_7924.field_42083);
        if (reg != lastRegistry) {
            lastRegistry = reg;
            MATERIAL_PATH.clear();
            DYNAMIC.clear();
            for (Map.Entry<class_5321<class_8054>, class_8054> en : reg.method_29722()) {
                MATERIAL_PATH.putIfAbsent(en.getValue().comp_1209().comp_349(), en.getKey().method_29177().method_12832());
                if ("dynamic".equals(en.getValue().comp_1208())) {
                    DYNAMIC.add(en.getValue().comp_1209().comp_349());
                }
            }
        }
        return MATERIAL_PATH.getOrDefault(item, fallback);
    }

    private static Map<String, Double> config() {
        Path file = FabricLoader.getInstance().getConfigDir().resolve("bettertrims-server.json");
        try {
            long stamp = Files.exists(file) ? Files.getLastModifiedTime(file).toMillis() : -1;
            if (stamp != cfgStamp) {
                cfgStamp = stamp;
                Map<String, Double> m = new HashMap<>();
                if (stamp >= 0) {
                    try (Reader r = Files.newBufferedReader(file)) {
                        flatten("", JsonParser.parseReader(r).getAsJsonObject(), m);
                    }
                }
                cfg = m;
            }
        } catch (Exception e) {
            Tooltips.LOG.warn("bettertrims-server.json not readable: {}", e.toString());
        }
        return cfg;
    }

    private static void flatten(String prefix, JsonObject o, Map<String, Double> out) {
        for (Map.Entry<String, JsonElement> en : o.entrySet()) {
            String k = prefix + en.getKey();
            JsonElement v = en.getValue();
            if (v.isJsonObject()) {
                flatten(k + "_", v.getAsJsonObject(), out);
            } else if (v.isJsonPrimitive() && v.getAsJsonPrimitive().isBoolean()) {
                out.put(k, v.getAsBoolean() ? 1.0 : 0.0);
            } else if (v.isJsonPrimitive() && v.getAsJsonPrimitive().isNumber()) {
                out.put(k, v.getAsDouble());
            }
        }
    }
}
