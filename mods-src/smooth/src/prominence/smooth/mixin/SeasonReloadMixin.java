package prominence.smooth.mixin;

import net.minecraft.class_761;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;
import prominence.smooth.SmoothHooks;

/** Serene Seasons 9.1: SeasonHandlerClient.onClientTick reloads the whole renderer when the sub-season changes */
@Mixin(targets = "sereneseasons.season.SeasonHandlerClient", remap = false)
public abstract class SeasonReloadMixin {
    @Redirect(method = "onClientTick", at = @At(value = "INVOKE", target = "Lnet/minecraft/class_761;method_3279()V"))
    private static void prominence$seasonChanged(class_761 renderer) {
        SmoothHooks.seasonChanged(renderer);
    }
}
