package prominence.ru.mixin;

import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;
import prominence.ru.EditionText;

import java.util.List;

/**
 * FancyMenu 3.10: the random-text placeholder (Prominence II's menu and loading-screen tips, config/fancymenu/assets/tips.txt)
 * reads its file raw, so no language file reaches it. The lines it loads go through EditionText.tips: Russian lines when
 * the game is in Russian, out-of-date seasonal lines removed in any language. The addon core rewrites the file instead.
 */
@Mixin(targets = "de.keksuccino.fancymenu.customization.placeholder.placeholders.other.RandomTextPlaceholder", remap = false)
public abstract class FancyMenuTipsMixin {
    @Inject(method = "loadFromFile", at = @At("RETURN"), cancellable = true, require = 0)
    private static void prominence$tips(String path, CallbackInfoReturnable<List<String>> cir) {
        List<String> in = cir.getReturnValue();
        List<String> out = EditionText.tips(in);
        if (out != in) cir.setReturnValue(out);
    }
}
