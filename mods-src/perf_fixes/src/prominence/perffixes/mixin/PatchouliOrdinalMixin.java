package prominence.perffixes.mixin;

import net.minecraft.class_1074;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * Patchouli 1.20.1-85 builds a book's subtitle as "Edition %s" with an English ordinal made in code
 * (Book.numberToOrdinal: 1st, 2nd, 3rd...), so a Russian book showed "Издание 3rd". When the current language has
 * the key prominence_perf_fixes.patchouli.ordinal (only our ru_ru.json does), the number goes through it instead;
 * the Russian edition string in the addon's resource pack is "%s-е издание". Other languages keep the original.
 * Intermediary: class_1074 I18n (method_4663 hasTranslation, method_4662 translate).
 */
@Mixin(targets = "vazkii.patchouli.common.book.Book", remap = false)
public abstract class PatchouliOrdinalMixin {
    @Inject(method = "numberToOrdinal", at = @At("HEAD"), cancellable = true, require = 0)
    private static void prominence$ordinal(int i, CallbackInfoReturnable<String> cir) {
        if (class_1074.method_4663("prominence_perf_fixes.patchouli.ordinal")) {
            cir.setReturnValue(class_1074.method_4662("prominence_perf_fixes.patchouli.ordinal", i));
        }
    }
}
