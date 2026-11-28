package prominence.smooth.mixin;

import net.minecraft.class_761;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import prominence.smooth.FreezeRecorder;

/**
 * WorldRenderer.reload() (method_3279): log who asks for a full chunk re-mesh. Priority 2000 puts this ahead of
 * Sodium's HEAD injection, which cancels the vanilla method.
 */
@Mixin(value = class_761.class, remap = false, priority = 2000)
public abstract class WorldReloadMixin {
    @Inject(method = "method_3279()V", at = @At("HEAD"))
    private void prominence$logReload(CallbackInfo ci) {
        FreezeRecorder.reload();
    }
}
