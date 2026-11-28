package prominence.anvil;

import com.google.gson.GsonBuilder;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import net.fabricmc.loader.api.FabricLoader;

import java.nio.file.Files;
import java.nio.file.Path;

/** config/prominence_anvil.json */
public final class AnvilConfig {
    /**
     * Highest prior-work penalty (the item's RepairCost) an anvil counts. Vanilla doubles it after every anvil use
     * (0, 1, 3, 7, 15, 31, 63, 127...) and stops at "Too Expensive!" (40 levels); Zenith removes that cap, so a well-used
     * item ends up costing 64-130 levels to repair. 15 keeps the penalty for the first four uses and stops it there.
     * -1 = vanilla behaviour.
     */
    public static int maxPriorWorkPenalty = 15;

    static {
        Path path = FabricLoader.getInstance().getConfigDir().resolve("prominence_anvil.json");
        try {
            if (Files.exists(path)) {
                JsonObject o = JsonParser.parseString(Files.readString(path)).getAsJsonObject();
                if (o.has("maxPriorWorkPenalty")) {
                    maxPriorWorkPenalty = o.get("maxPriorWorkPenalty").getAsInt();
                }
            }
            JsonObject o = new JsonObject();
            o.addProperty("_comment", "Highest prior-work penalty (item RepairCost, in levels) an anvil counts. Vanilla doubles it on every anvil "
                    + "use (1, 3, 7, 15, 31, 63, 127); Zenith removes the 40-level 'Too Expensive' cap, so without this a much-repaired item "
                    + "costs 64-130 levels. -1 = vanilla.");
            o.addProperty("maxPriorWorkPenalty", maxPriorWorkPenalty);
            Files.writeString(path, new GsonBuilder().setPrettyPrinting().create().toJson(o));
        } catch (Exception e) {
            System.err.println("[prominence_anvil] bad config " + path + ": " + e);
        }
    }

    private AnvilConfig() {
    }
}
