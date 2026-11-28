package prominence.perffixes.mixin;

import de.keksuccino.fancymenu.util.mcef.MCEFUtil;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * FancyMenu 3.7.0 calls MCEFUtil.isMCEFLoaded() every client tick and on every mouse move; each call is a Class.forName
 * that searches all mod jars for a class that does not exist (MCEF is not installed) - ~3% of the render thread in the
 * spark profile. Whether a mod is loaded cannot change while the game runs, so answer from the first result.
 */
@Mixin(value = MCEFUtil.class, remap = false)
public abstract class MCEFUtilMixin {
    @Unique
    private static Boolean prominence$cached;

    @Inject(method = "isMCEFLoaded", at = @At("HEAD"), cancellable = true)
    private static void prominence$useCached(CallbackInfoReturnable<Boolean> cir) {
        if (prominence$cached != null) {
            cir.setReturnValue(prominence$cached);
        }
    }

    @Inject(method = "isMCEFLoaded", at = @At("RETURN"))
    private static void prominence$remember(CallbackInfoReturnable<Boolean> cir) {
        prominence$cached = cir.getReturnValueZ();
    }
}
