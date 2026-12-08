package prominence.ru;

import net.fabricmc.loader.api.FabricLoader;
import net.fabricmc.loader.api.SemanticVersion;
import net.fabricmc.loader.api.Version;

import java.nio.file.Files;
import java.nio.file.Path;

/**
 * Who else translates this game. The full Prominence II RU addon (both profiles, full and lite) brings its own Russian
 * pack, writes the hash keys into the quest, skill and menu files and ships Performance &amp; Stability Fixes, which
 * has the same mixins (hash translation since 1.5.5, the other text fixes earlier). With the addon this mod stays off
 * entirely; with perf-fixes alone, only the mixins perf-fixes already has are off. Decided once per start.
 */
public final class Compat {
    private Compat() {
    }

    private static Boolean addon;

    /** the addon is installed in this game folder (its core, or its settings file) */
    public static synchronized boolean addon() {
        if (addon == null) {
            Path dir = FabricLoader.getInstance().getGameDir();
            addon = Files.exists(dir.resolve("prominence-addon").resolve("addon-core.jar"))
                    || Files.exists(dir.resolve("config").resolve("prominence-addon.json"));
        }
        return addon;
    }

    /** Performance & Stability Fixes is loaded and at least this version (null: any version) */
    public static boolean perfFixes(String min) {
        var c = FabricLoader.getInstance().getModContainer("prominence_perf_fixes");
        if (c.isEmpty()) return false;
        if (min == null) return true;
        try {
            Version v = c.get().getMetadata().getVersion();
            return v.compareTo(SemanticVersion.parse(min)) >= 0;
        } catch (Exception e) {
            return true;
        }
    }

    public static String perfFixesVersion() {
        return FabricLoader.getInstance().getModContainer("prominence_perf_fixes")
                .map(c -> c.getMetadata().getVersion().getFriendlyString()).orElse("not installed");
    }
}
