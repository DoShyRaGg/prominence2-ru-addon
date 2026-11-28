package prominence.tooltips;

import net.minecraft.class_1792;
import net.minecraft.class_1799;
import net.minecraft.class_2960;
import net.minecraft.class_310;
import net.minecraft.class_3675;
import net.minecraft.class_7923;

import java.lang.reflect.Method;
import java.util.HashMap;
import java.util.Map;

/**
 * The key held over an item to expand its enchantment details: W, read straight from GLFW like Create's "Hold [W] to
 * Ponder" and our TACZ compatibility list (a KeyBinding on W would steal "walk forward"). Items where W already means
 * something - Create Ponder scenes, TACZ guns and attachments (compatibility list) - use Left Alt instead.
 * Intermediary: class_3675 InputUtil (method_15987 isKeyPressed), class_310 (method_22683 window -> method_4490 handle).
 */
final class HoldKey {
    static final int W = 87, LEFT_ALT = 342;
    private static final Map<class_1792, Boolean> PONDER = new HashMap<>();
    private static Object sceneAccess;
    private static Method scenesExist;
    private static boolean ponderMissing;

    private HoldKey() {
    }

    static int keyFor(class_1799 stack) {
        class_2960 id = class_7923.field_41178.method_10221(stack.method_7909());
        if ("tacz".equals(id.method_12836()) || hasPonder(stack.method_7909(), id)) {
            return LEFT_ALT;
        }
        return W;
    }

    static boolean down(int code) {
        class_310 mc = class_310.method_1551();
        return class_3675.method_15987(mc.method_22683().method_4490(), code);
    }

    static String label(int code) {
        return code == W ? "W" : "Alt";
    }

    private static boolean hasPonder(class_1792 item, class_2960 id) {
        if (ponderMissing) {
            return false;
        }
        Boolean known = PONDER.get(item);
        if (known != null) {
            return known;
        }
        boolean yes = false;
        try {
            if (scenesExist == null) {
                sceneAccess = Class.forName("net.createmod.ponder.foundation.PonderIndex").getMethod("getSceneAccess").invoke(null);
                scenesExist = Class.forName("net.createmod.ponder.api.registration.SceneRegistryAccess")
                        .getMethod("doScenesExistForId", class_2960.class);
            }
            yes = (Boolean) scenesExist.invoke(sceneAccess, id);
        } catch (Throwable t) {
            ponderMissing = true;
        }
        PONDER.put(item, yes);
        return yes;
    }
}
