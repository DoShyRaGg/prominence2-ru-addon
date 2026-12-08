package prominence.ru;

import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.resource.ResourceManagerHelper;
import net.fabricmc.fabric.api.resource.ResourcePackActivationType;
import net.fabricmc.fabric.api.resource.SimpleSynchronousResourceReloadListener;
import net.fabricmc.loader.api.FabricLoader;
import net.fabricmc.loader.api.ModContainer;
import net.minecraft.class_2561;
import net.minecraft.class_2960;
import net.minecraft.class_3264;
import net.minecraft.class_3298;
import net.minecraft.class_3300;

import java.io.BufferedReader;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;

/**
 * Registers the translation as Fabric built-in resource packs (resourcepacks/russian and resourcepacks/guides_ru in
 * this jar). A built-in pack sits above the mods' own resources ("Fabric Mods"), so our fixes win over a mod's own
 * ru_ru.json where we have them. "russian" is always on (it only holds ru_ru files plus a few keys every language
 * needs); "guides_ru" replaces the English AE2 / ExtendedAE guide pages (they have no language folders), so it is on
 * only when the game starts in Russian. With the full addon installed (Compat) nothing is registered: the addon's own
 * pack does the same. Intermediary: class_2960 Identifier, class_2561 Text (method_43470 literal), class_3264
 * ResourceType (field_14188 CLIENT_RESOURCES), class_3300 ResourceManager (method_14489 getAllResources),
 * class_3298 Resource (method_14480 getPackId, method_43039 getReader).
 */
public class RuMod implements ClientModInitializer {
    private static final org.apache.logging.log4j.Logger LOG = org.apache.logging.log4j.LogManager.getLogger("prominence_ru");

    @Override
    public void onInitializeClient() {
        ModContainer me = FabricLoader.getInstance().getModContainer("prominence_ru").orElseThrow();
        String version = me.getMetadata().getVersion().getFriendlyString();
        if (Compat.addon()) {
            LOG.info("[prominence_ru] {}: the Prominence II RU addon is installed (full or lite): its translation is used, this mod stays off", version);
            return;
        }
        boolean ru = gameLanguage().startsWith("ru");
        ResourceManagerHelper.registerBuiltinResourcePack(new class_2960("prominence_ru", "russian"), me,
                class_2561.method_43470("Prominence II — русский перевод"), ResourcePackActivationType.ALWAYS_ENABLED);
        if (ru) {
            ResourceManagerHelper.registerBuiltinResourcePack(new class_2960("prominence_ru", "guides_ru"), me,
                    class_2561.method_43470("Prominence II — русские гайды AE2"), ResourcePackActivationType.ALWAYS_ENABLED);
        }
        boolean fancy = FabricLoader.getInstance().isModLoaded("fancymenu");
        if (fancy) FancyMenuHook.register();
        LOG.info("[prominence_ru] {}: Russian pack on{}; FancyMenu menu texts {}; quests/skills by hash: {}", version,
                ru ? ", AE2 guides in Russian (game language Russian)" : ", AE2 guides stay English (game language is not Russian)",
                fancy ? "on" : "- (no FancyMenu)",
                Compat.perfFixes("1.5.5") ? "done by Performance & Stability Fixes " + Compat.perfFixesVersion() : "on");
        String probe = System.getProperty("prominence_ru.probe");
        if (probe != null && !probe.isBlank()) probe(probe);
    }

    /** options.txt lang (the client options are not loaded yet when entrypoints run) */
    private static String gameLanguage() {
        Path f = FabricLoader.getInstance().getGameDir().resolve("options.txt");
        try {
            if (Files.exists(f)) for (String line : Files.readAllLines(f)) if (line.startsWith("lang:")) return line.substring(5).trim().toLowerCase();
        } catch (Exception ignored) {
        }
        return "en_us";
    }

    /**
     * Test aid: -Dprominence_ru.probe=ns:key,ns:key logs, after each resource reload, every pack that has ru_ru for the
     * key's namespace in priority order (last = wins) with its value, to check that our pack is above the mods' own.
     */
    private static void probe(String spec) {
        ResourceManagerHelper.get(class_3264.field_14188).registerReloadListener(new SimpleSynchronousResourceReloadListener() {
            @Override
            public class_2960 getFabricId() {
                return new class_2960("prominence_ru", "probe");
            }

            @Override
            public void method_14491(class_3300 manager) {
                for (String one : spec.split(",")) {
                    int c = one.indexOf(':');
                    if (c < 0) continue;
                    String ns = one.substring(0, c).trim(), key = one.substring(c + 1).trim();
                    List<String> seen = new ArrayList<>();
                    try {
                        for (class_3298 r : manager.method_14489(new class_2960(ns, "lang/ru_ru.json"))) {
                            String val = "-";
                            try (BufferedReader br = r.method_43039()) {
                                var m = com.google.gson.JsonParser.parseReader(br).getAsJsonObject();
                                if (m.has(key)) val = m.get(key).getAsString();
                            } catch (Exception e) {
                                val = "unreadable: " + e;
                            }
                            seen.add(r.method_14480() + " = " + val);
                        }
                    } catch (Exception e) {
                        seen.add("error: " + e);
                    }
                    LOG.info("[prominence_ru] probe {}:{} (lowest first, last wins): {}", ns, key, seen);
                }
            }
        });
    }
}
