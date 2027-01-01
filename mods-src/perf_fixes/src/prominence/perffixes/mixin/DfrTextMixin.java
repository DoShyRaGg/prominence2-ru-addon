package prominence.perffixes.mixin;

import net.minecraft.class_1074;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.Constant;
import org.spongepowered.asm.mixin.injection.ModifyConstant;

/**
 * Distraction Free Recipes 1.2.1 draws its "Show Recipes" / "Hide Recipes" button with hard-coded English strings
 * (GuiHelpers, both for the text and for the button width), so no language file can translate them. Each literal goes
 * through I18n here (keys in this mod's lang files); without a translation the original text stays.
 * DFR 2.0 (Prominence II 4.3.1) has these texts in its language file and no GuiHelpers: the mixin finds no target there.
 * Intermediary: class_1074 I18n (method_4663 hasTranslation, method_4662 translate).
 */
@Mixin(targets = "toni.distractionfreerecipes.foundation.GuiHelpers", remap = false)
public abstract class DfrTextMixin {
    @ModifyConstant(method = "*", constant = @Constant(stringValue = "Show Recipes"), require = 0)
    private static String prominence$show(String s) {
        return prominence$tr("prominence_perf_fixes.dfr.show", s);
    }

    @ModifyConstant(method = "*", constant = @Constant(stringValue = "Hide Recipes"), require = 0)
    private static String prominence$hide(String s) {
        return prominence$tr("prominence_perf_fixes.dfr.hide", s);
    }

    @Unique
    private static String prominence$tr(String key, String fallback) {
        return class_1074.method_4663(key) ? class_1074.method_4662(key) : fallback;
    }
}
