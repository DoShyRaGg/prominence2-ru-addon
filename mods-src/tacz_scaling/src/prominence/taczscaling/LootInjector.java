package prominence.taczscaling;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import net.fabricmc.fabric.api.loot.v2.LootTableEvents;
import net.minecraft.class_2960;
import net.minecraft.class_3298;
import net.minecraft.class_3300;
import net.minecraft.class_44;
import net.minecraft.class_55;
import net.minecraft.class_83;

import java.io.Reader;
import java.lang.ref.WeakReference;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * Data-driven loot injection: every data/<ns>/loot_injections/*.json {"loot_table": id, "targets": [ids]} adds one pool
 * "roll loot_table once" to each target table while loot tables load (Fabric LootTableEvents.MODIFY). The added loot is
 * part of the chest's own table - the original pools always roll too. Written by prominence_patches/tacz_loot.py
 * (period guns in structure chests); it replaced Loot Integrations hooks, whose max_result_itemcount trimmed the
 * original loot away.
 * Intermediary: class_3300 ResourceManager (method_14488 findResources), class_3298 Resource (method_43039 reader),
 * class_55 LootPool (method_347 builder; class_56 method_352 rolls, method_351 with), class_44 constant number
 * (method_32448), class_83 loot-table entry (method_428), class_52$class_53 LootTable.Builder (method_336 pool).
 */
public final class LootInjector {
    private static WeakReference<class_3300> loadedFor = new WeakReference<>(null); // weak: don't keep a closed data reload alive
    private static Map<class_2960, List<class_2960>> injections = Map.of();
    private static int pools, tables;

    private LootInjector() {
    }

    public static void register() {
        LootTableEvents.MODIFY.register((resources, lootManager, id, builder, source) -> {
            List<class_2960> refs = injections(resources).get(id);
            if (refs == null) {
                return;
            }
            for (class_2960 ref : refs) {
                builder.method_336(class_55.method_347().method_352(class_44.method_32448(1.0F)).method_351(class_83.method_428(ref)));
            }
            synchronized (LootInjector.class) {
                pools += refs.size();
                tables++;
            }
        });
        LootTableEvents.ALL_LOADED.register((resources, lootManager) -> {
            synchronized (LootInjector.class) {
                GunPerks.LOG.info("[prominence_tacz_scaling] loot injections: {} pools added to {} loot tables", pools, tables);
                pools = 0;
                tables = 0;
            }
        });
    }

    /** target table -> injected tables, read once per data reload (MODIFY gets the same ResourceManager for every table) */
    private static synchronized Map<class_2960, List<class_2960>> injections(class_3300 resources) {
        if (resources == loadedFor.get()) {
            return injections;
        }
        Map<class_2960, List<class_2960>> map = new HashMap<>();
        int files = 0;
        for (Map.Entry<class_2960, class_3298> e : resources.method_14488("loot_injections", p -> p.method_12832().endsWith(".json")).entrySet()) {
            try (Reader r = e.getValue().method_43039()) {
                JsonObject o = JsonParser.parseReader(r).getAsJsonObject();
                class_2960 table = new class_2960(o.get("loot_table").getAsString());
                JsonArray targets = o.getAsJsonArray("targets");
                for (JsonElement t : targets) {
                    map.computeIfAbsent(new class_2960(t.getAsString()), k -> new ArrayList<>()).add(table);
                }
                files++;
            } catch (Exception ex) {
                GunPerks.LOG.warn("[prominence_tacz_scaling] bad loot injection file {}: {}", e.getKey(), ex.toString());
            }
        }
        GunPerks.LOG.info("[prominence_tacz_scaling] loot injection files: {}, target tables: {}", files, map.size());
        loadedFor = new WeakReference<>(resources);
        injections = map;
        return map;
    }
}
