package prominence.trims;

import net.fabricmc.api.ModInitializer;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;

/**
 * Prominence: Trims. #minecraft:trim_materials holds only the materials that do something or were kept for their
 * looks (TrimFilter + TrimMaterialsTagMixin, moved here from perf-fixes 1.5.0), and those kept materials get effects
 * of their own (TrimEffects). Numbers and the kept list: config/prominence_trims.json (TrimConfig).
 */
public final class Trims implements ModInitializer {
    @Override
    public void onInitialize() {
        TrimConfig.get(); // writes the config with its defaults on the first start
        ServerTickEvents.END_SERVER_TICK.register(TrimEffects::tick);
    }
}
