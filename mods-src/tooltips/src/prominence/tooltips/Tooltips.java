package prominence.tooltips;

import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.client.item.v1.ItemTooltipCallback;
import net.minecraft.class_124;
import net.minecraft.class_2477;
import net.minecraft.class_2561;
import net.minecraft.class_310;
import net.minecraft.class_327;
import org.apache.logging.log4j.LogManager;
import org.apache.logging.log4j.Logger;

import java.util.List;

/**
 * Prominence: Tooltips (client). Adds to item tooltips:
 * - armor trim materials: the Better Trims effect with its configured numbers (TrimInfo);
 * - enchanted items and books: "hold W" -> what every enchantment does at its level, max level, incompatibilities
 *   (EnchantInfo, HoldKey).
 * Any failure is logged once and the tooltip stays as it was.
 * Intermediary: class_310 MinecraftClient (field_1772 textRenderer, method_1526 language manager -> method_4669 code),
 * class_327.method_1727 text width, class_2561 Text (method_43470 literal, method_43471/43469 translatable),
 * class_5250.method_27692 formatted, class_124 Formatting (field_1080 gray, 1063 dark gray, 1065 gold).
 */
public final class Tooltips implements ClientModInitializer {
    static final Logger LOG = LogManager.getLogger("prominence_tooltips");
    private static final int WRAP_PX = 230;
    private static boolean warned;

    @Override
    public void onInitializeClient() {
        FrontTooltip.register();
        ItemTooltipCallback.EVENT.register((stack, context, lines) -> {
            if (stack.method_7960()) {
                return;
            }
            try {
                boolean ru = class_310.method_1551().method_1526().method_4669().startsWith("ru");
                TrimInfo.append(stack, lines, ru);
                EnchantInfo.append(stack, lines, ru);
            } catch (Throwable t) {
                if (!warned) {
                    warned = true;
                    LOG.warn("tooltip failed for {}", stack, t);
                }
            }
        });
    }

    /** a lang text as written (I18n.translate runs String.format, which breaks on the % of templates and descriptions) */
    static String raw(String key) {
        return class_2477.method_10517().method_48307(key);
    }

    /** one text line, word-wrapped to the tooltip width, indented */
    static void addWrapped(List<class_2561> lines, String text, class_124 color) {
        class_327 font = class_310.method_1551().field_1772;
        String indent = "  ";
        StringBuilder cur = new StringBuilder(indent);
        for (String word : text.split(" ")) {
            String next = cur.length() > indent.length() ? cur + " " + word : cur + word;
            if (font != null && font.method_1727(next) > WRAP_PX && cur.length() > indent.length()) {
                lines.add(class_2561.method_43470(cur.toString()).method_27692(color));
                cur = new StringBuilder(indent + "  " + word);
            } else {
                cur = new StringBuilder(next);
            }
        }
        if (cur.length() > indent.length()) {
            lines.add(class_2561.method_43470(cur.toString()).method_27692(color));
        }
    }
}
