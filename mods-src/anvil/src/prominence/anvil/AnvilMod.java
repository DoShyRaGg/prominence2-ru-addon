package prominence.anvil;

import net.fabricmc.api.ModInitializer;

/** Loads config/prominence_anvil.json at start (like Prominence: Trims), so a bad file is reported when the game starts. */
public final class AnvilMod implements ModInitializer {
    @Override
    public void onInitialize() {
        AnvilConfig.load();
    }
}
