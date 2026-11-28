package prominence.taczscaling;

import net.minecraft.class_1799;
import net.minecraft.class_310;
import net.minecraft.class_3675;
import net.minecraft.class_437;

/**
 * Hold-to-open for CompatScreen, like Create's "Hold [W] to Ponder": the tooltip of a TACZ gun or attachment is drawn
 * every frame while it is hovered, so the tooltip callback measures how long the key has been held over the same item.
 * The key is read straight from GLFW (no KeyBinding): a second binding on W would steal it from "walk forward"
 * (vanilla maps one binding per key). Key and hold time: prominence_tacz_scaling.json compatKey / compatHoldMs.
 * Intermediary: class_3675 InputUtil (method_15981 fromTranslationKey, method_15987 isKeyPressed), class_3675$class_306
 * Key (method_1444 code, method_27445 localized text), class_310 (method_22683 window -> class_1041.method_4490 handle,
 * field_1755 current screen, method_1507 setScreen), class_1799 (method_7909 item, method_7969 nbt, method_7972 copy).
 */
public final class CompatHold {
    private static final long FRESH_NS = 150_000_000L; // tooltip not drawn for longer = the item was left
    private static int code = -2;
    private static String label = "W";
    private static long holdStart, lastSeen;
    private static String lastItem;
    private static boolean opened;

    private CompatHold() {
    }

    private static void load() {
        if (code != -2) {
            return;
        }
        try {
            class_3675.class_306 key = class_3675.method_15981(Scaling.compatKey());
            code = key.method_1444();
            label = key.method_27445().getString();
        } catch (RuntimeException e) {
            code = 87; // GLFW_KEY_W
            label = "W";
        }
    }

    static int keyCode() {
        load();
        return code;
    }

    static String label() {
        load();
        return label;
    }

    /** called each frame the tooltip of a gun/attachment is drawn: hold progress 0..1; opens the list at 1 */
    static float onTooltip(class_1799 stack) {
        load();
        class_310 mc = class_310.method_1551();
        long now = System.nanoTime();
        String item = stack.method_7909() + "|" + stack.method_7969();
        boolean down = code >= 0 && class_3675.method_15987(mc.method_22683().method_4490(), code);
        if (!down) {
            opened = false;
            holdStart = 0;
        } else if (holdStart == 0 || !item.equals(lastItem) || now - lastSeen > FRESH_NS) {
            holdStart = now;
        }
        lastItem = item;
        lastSeen = now;
        if (!down || opened) {
            return 0f;
        }
        float p = Math.min(1f, (now - holdStart) / (Scaling.compatHoldMs() * 1_000_000f));
        if (p >= 1f && !(mc.field_1755 instanceof CompatScreen)) {
            opened = true;
            class_1799 subject = stack.method_7972();
            class_437 parent = mc.field_1755;
            mc.execute(() -> mc.method_1507(new CompatScreen(parent, subject)));
        }
        return p;
    }

    /** the list was closed: do not reopen until the key is released */
    static void closed() {
        opened = true;
    }
}
