package prominence.taczscaling;

import net.fabricmc.api.ModInitializer;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.minecraft.class_3222;

/** main entrypoint: attributes + effect (already registered during Bootstrap by PlayerAttributesMixin), TACZ events, cache refresh */
public final class GunsInit implements ModInitializer {
    private static int ticks;

    @Override
    public void onInitialize() {
        GunAttrs.init();
        GunPerks.register();
        SkillsCompat.register(); // prominence:gun_<class> item-stack tests for the trees' experience
        SkillsDas.check(); // gun trees out of Simply Skills mob scaling (SkillsDasMixin)
        LootInjector.register(); // period guns in structure chests (data/prominence_tacz/loot_injections, tacz_loot.py)
        ServerTickEvents.END_SERVER_TICK.register(server -> {
            if (++ticks % 10 != 0) {
                return;
            }
            for (class_3222 p : server.method_3760().method_14571()) { // getPlayerManager().getPlayerList()
                GunPerks.refresh(p, false);
            }
        });
    }
}
