package prominence.taczscaling;

import com.tacz.guns.api.item.IGun;
import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.fabricmc.fabric.api.client.item.v1.ItemTooltipCallback;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayConnectionEvents;
import net.minecraft.class_124;
import net.minecraft.class_2561;
import net.minecraft.class_2960;
import net.minecraft.class_310;
import net.minecraft.class_746;

import java.util.Locale;

/** client entrypoint: keeps the local player's TACZ property cache in step with skill changes; gun tooltip balance line */
public final class GunsClientInit implements ClientModInitializer {
    private static int ticks;

    @Override
    public void onInitializeClient() {
        ClientPlayConnectionEvents.JOIN.register((handler, sender, client) -> GunClasses.clear()); // the server's gun packs
        ClientTickEvents.END_CLIENT_TICK.register(client -> {
            class_746 p = client.field_1724; // player
            if (p != null && ++ticks % 10 == 0) {
                GunPerks.refresh(p, true);
            }
        });
        // TACZ's own "Damage:" line shows the raw gun-pack number; this line shows what the pack actually applies
        ItemTooltipCallback.EVENT.register((stack, context, lines) -> {
            // hold the key (W) over a gun or an attachment: list of compatible guns/attachments by name (CompatScreen)
            if (CompatScreen.handles(stack)) {
                lines.add(compatHint(CompatHold.onTooltip(stack)));
            }
            IGun gun = IGun.getIGunOrNull(stack);
            if (gun == null) {
                return;
            }
            class_2960 id = gun.getGunId(stack);
            float balance = Scaling.gunMultiplier(id);
            class_746 p = class_310.method_1551().field_1724; // MinecraftClient.getInstance().player
            float skill = p == null ? 1.0f : Scaling.skillMultiplier(p);
            float total = balance * skill * Scaling.globalMultiplier();
            lines.add(class_2561.method_43469("tooltip.prominence.gun_balance", fmt(total), fmt(balance), fmt(skill))
                    .method_27692(class_124.field_1080)); // translatable(...).formatted(GRAY)
        });
    }

    /** "Hold [W]: compatibility" (DARK_GRAY) + a 10-cell progress bar (YELLOW) while held */
    private static class_2561 compatHint(float progress) {
        net.minecraft.class_5250 t = class_2561.method_43469("prominence.compat.hold", CompatHold.label()).method_27692(class_124.field_1063);
        if (progress > 0f) {
            int n = Math.round(progress * 10);
            t.method_10852(class_2561.method_43470(" " + "■".repeat(n) + "□".repeat(10 - n)).method_27692(class_124.field_1054));
        }
        return t;
    }

    private static String fmt(float v) {
        return String.format(Locale.ROOT, "%.2f", v);
    }
}
