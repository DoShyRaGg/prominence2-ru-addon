package prominence.smooth.mixin;

import net.minecraft.class_276;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import prominence.smooth.ViewportGuard;

/** Framebuffer.clear(boolean) (method_1230) must not leave its own size as the viewport, see ViewportGuard */
@Mixin(value = class_276.class, remap = false)
public abstract class FramebufferClearMixin {
    @Inject(method = "method_1230(Z)V", at = @At("HEAD"))
    private void prominence$saveViewport(boolean mac, CallbackInfo ci) {
        ViewportGuard.beforeClear();
    }

    @Inject(method = "method_1230(Z)V", at = @At("RETURN"))
    private void prominence$restoreViewport(boolean mac, CallbackInfo ci) {
        ViewportGuard.afterClear();
    }
}
