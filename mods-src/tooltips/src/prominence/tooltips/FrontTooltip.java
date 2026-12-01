package prominence.tooltips;

import net.fabricmc.fabric.api.client.screen.v1.ScreenEvents;
import net.minecraft.class_1735;
import net.minecraft.class_1799;
import net.minecraft.class_1890;
import net.minecraft.class_310;
import net.minecraft.class_332;
import net.minecraft.class_437;
import net.minecraft.class_465;

import java.lang.reflect.Field;

/**
 * Issue #7: the expanded "hold W" enchantment tooltip is long, and on some screens (Accessories: its slot-group tabs)
 * parts of the screen end up drawn over it. While the expanded tooltip is shown, it is drawn once more after the whole
 * screen (Fabric ScreenEvents.afterRender) and 500 higher in z, so nothing the screen draws can cover it.
 * Only container screens, only an enchanted item under the mouse with the key held and nothing on the cursor (when
 * vanilla draws the item tooltip at all). Any failure switches this off for the session and is logged once.
 * Intermediary: class_465 HandledScreen (field_2787 focusedSlot, method_17577 handler), class_1703.method_34255 cursor
 * stack, class_1735 Slot (method_7681 hasStack, method_7677 stack), class_437.method_25408 tooltip lines,
 * class_332.method_51437 drawTooltip(font, lines, data, x, y), class_1799.method_32347 tooltip data,
 * class_4587 (method_22903 push, method_46416 translate, method_22909 pop).
 */
final class FrontTooltip {
    private static Field focused;
    private static boolean off;

    private FrontTooltip() {
    }

    static void register() {
        ScreenEvents.AFTER_INIT.register((client, screen, w, h) -> {
            if (screen instanceof class_465<?>) {
                ScreenEvents.afterRender(screen).register(FrontTooltip::after);
            }
        });
    }

    private static void after(class_437 screen, class_332 g, int mouseX, int mouseY, float delta) {
        if (off) {
            return;
        }
        try {
            class_465<?> hs = (class_465<?>) screen;
            if (focused == null) {
                focused = class_465.class.getDeclaredField("field_2787");
                focused.setAccessible(true);
            }
            class_1735 slot = (class_1735) focused.get(hs);
            if (slot == null || !slot.method_7681() || !hs.method_17577().method_34255().method_7960()) {
                return;
            }
            class_1799 stack = slot.method_7677();
            if (class_1890.method_8222(stack).isEmpty() || !HoldKey.down(HoldKey.keyFor(stack))) {
                return;
            }
            class_310 mc = class_310.method_1551();
            g.method_51448().method_22903();
            g.method_51448().method_46416(0.0F, 0.0F, 500.0F);
            g.method_51437(mc.field_1772, class_437.method_25408(mc, stack), stack.method_32347(), mouseX, mouseY);
            g.method_51448().method_22909();
        } catch (Throwable t) {
            off = true;
            Tooltips.LOG.warn("expanded tooltip on top of the screen switched off", t);
        }
    }
}
