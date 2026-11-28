package prominence.perffixes;

import dev.lambdaurora.lambdynlights.LambDynLights;
import dev.lambdaurora.lambdynlights.api.item.ItemLightSourceManager;
import dev.lambdaurora.lambdynlights.compat.CompatLayer;
import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.class_1799;
import net.minecraft.class_2338;
import net.minecraft.class_310;
import net.minecraft.class_746;
import org.apache.logging.log4j.LogManager;

import java.lang.reflect.Field;
import java.lang.reflect.Method;

/**
 * Light the local player carries outside the hands, as LambDynLights computes it: armor items, Trinkets / Accessories /
 * Curios slots (LambDynLights compat layers) and entity light sources registered for the player (Traveler's Backpack
 * light upgrade, Immersive Lanterns, ...). Independent of LambDynLights' "self" switch. Shader packs only get the two
 * held items from Iris, so this value is folded into the off-hand light (see IrisEquipmentLightMixin).
 */
public final class EquipmentLight {
    private static final boolean LDL = FabricLoader.getInstance().isModLoaded("lambdynlights");
    private static boolean broken;
    private static long lastTime = Long.MIN_VALUE;
    private static int cached;
    private static Field entitySourcesField;
    private static Method entityLuminance;

    private EquipmentLight() {
    }

    public static int get() {
        if (!LDL || broken) return 0;
        class_746 player = class_310.method_1551().field_1724;
        if (player == null) return 0;
        long time = player.method_37908().method_8510();
        if (time == lastTime) return cached;
        lastTime = time;
        try {
            cached = compute(player);
        } catch (Throwable t) {
            broken = true;
            cached = 0;
            LogManager.getLogger("prominence_perf_fixes").warn("equipment light for shaders disabled", t);
        }
        return cached;
    }

    private static int compute(class_746 player) throws ReflectiveOperationException {
        LambDynLights ldl = LambDynLights.get();
        if (ldl == null) return 0;
        ItemLightSourceManager items = ldl.itemLightSourceManager();
        boolean submerged = !player.method_37908().method_8316(
                class_2338.method_49637(player.method_23317(), player.method_23320(), player.method_23321())).method_15769();
        int lum = 0;
        for (class_1799 stack : player.method_5661()) {
            if (!stack.method_7960()) lum = Math.max(lum, items.getLuminance(stack, submerged));
        }
        for (CompatLayer layer : CompatLayer.LAYERS) {
            lum = Math.max(lum, layer.getLivingEntityLuminanceFromItems(items, player, submerged));
        }
        if (entitySourcesField == null) {
            Field f = LambDynLights.class.getDeclaredField("entityLightSources");
            f.setAccessible(true);
            entitySourcesField = f;
        }
        Object sources = entitySourcesField.get(ldl);
        if (sources != null) {
            if (entityLuminance == null) entityLuminance = sources.getClass().getMethod("getLuminance", net.minecraft.class_1297.class);
            lum = Math.max(lum, (Integer) entityLuminance.invoke(sources, player));
        }
        return Math.min(lum, 15);
    }
}
