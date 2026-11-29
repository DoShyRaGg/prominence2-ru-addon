package prominence.anvil;

import com.google.gson.GsonBuilder;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import net.fabricmc.loader.api.FabricLoader;
import org.apache.logging.log4j.LogManager;
import org.apache.logging.log4j.Logger;

import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardCopyOption;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;

/** config/prominence_anvil.json, loaded once at start by {@link AnvilMod} (not lazily from the mixin). */
public final class AnvilConfig {
    static final Logger LOG = LogManager.getLogger("prominence_anvil");

    /**
     * Highest prior-work penalty (the item's RepairCost) an anvil counts. Vanilla doubles it after every anvil use
     * (0, 1, 3, 7, 15, 31, 63, 127...) and stops at "Too Expensive!" (40 levels); Zenith removes that cap, so a well-used
     * item ends up costing 64-130 levels to repair. 15 keeps the penalty for the first four uses and stops it there.
     * -1 = vanilla behaviour.
     */
    public static volatile int maxPriorWorkPenalty = 15;

    private AnvilConfig() {
    }

    /**
     * Reads the file, then writes it back with every key and the comment. A file that can't be read (broken JSON, a
     * value of the wrong type) is never overwritten silently: it is copied to prominence_anvil.json.broken-<time>, a
     * warning names the copy, and only then the defaults are written.
     */
    static void load() {
        Path path = FabricLoader.getInstance().getConfigDir().resolve("prominence_anvil.json");
        int value = 15;
        if (Files.exists(path)) {
            try {
                JsonObject o = JsonParser.parseString(Files.readString(path)).getAsJsonObject();
                if (o.has("maxPriorWorkPenalty")) {
                    value = o.get("maxPriorWorkPenalty").getAsInt();
                }
            } catch (Exception e) {
                Path broken = path.resolveSibling("prominence_anvil.json.broken-"
                        + LocalDateTime.now().format(DateTimeFormatter.ofPattern("yyyyMMdd-HHmmss")));
                try {
                    Files.copy(path, broken, StandardCopyOption.REPLACE_EXISTING);
                    LOG.warn("[prominence_anvil] config/prominence_anvil.json is not readable ({}); kept it as {} and wrote the defaults", e.toString(), broken.getFileName());
                } catch (Exception copyFailed) {
                    LOG.error("[prominence_anvil] config/prominence_anvil.json is not readable ({}) and could not be copied aside ({}); left it as it is, defaults used",
                            e.toString(), copyFailed.toString());
                    maxPriorWorkPenalty = value;
                    return;
                }
            }
        }
        maxPriorWorkPenalty = value;
        try {
            JsonObject o = new JsonObject();
            o.addProperty("_comment", "Highest prior-work penalty (item RepairCost, in levels) an anvil counts. Vanilla doubles it on every anvil "
                    + "use (1, 3, 7, 15, 31, 63, 127); Zenith removes the 40-level 'Too Expensive' cap, so without this a much-repaired item "
                    + "costs 64-130 levels. -1 = vanilla.");
            o.addProperty("maxPriorWorkPenalty", value);
            Files.writeString(path, new GsonBuilder().setPrettyPrinting().create().toJson(o));
        } catch (Exception e) {
            LOG.error("[prominence_anvil] could not write config/prominence_anvil.json: {}", e.toString());
        }
        LOG.info("[prominence_anvil] prior-work penalty cap: {}", value < 0 ? "vanilla" : value + " levels");
    }
}
