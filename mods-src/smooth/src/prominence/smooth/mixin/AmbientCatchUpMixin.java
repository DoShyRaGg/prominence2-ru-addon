package prominence.smooth.mixin;

import net.minecraft.class_638;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import prominence.smooth.CatchUp;

/** ClientWorld.doRandomBlockDisplayTicks(int, int, int) (method_2941): ambient block particles, skipped on catch-up ticks (see CatchUp) */
@Mixin(value = class_638.class, remap = false)
public abstract class AmbientCatchUpMixin {
    @Inject(method = "method_2941(III)V", at = @At("HEAD"), cancellable = true)
    private void prominence$catchUp(int x, int y, int z, CallbackInfo ci) {
        if (!CatchUp.animate()) {
            ci.cancel();
        }
    }
}
