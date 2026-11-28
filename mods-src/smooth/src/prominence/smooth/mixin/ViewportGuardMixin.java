package prominence.smooth.mixin;

import com.mojang.blaze3d.platform.GlStateManager;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import prominence.smooth.ViewportGuard;

/** GlStateManager._viewport: a full-window viewport while the world renders into a smaller target, see ViewportGuard */
@Mixin(value = GlStateManager.class, remap = false)
public abstract class ViewportGuardMixin {
    @Inject(method = "_viewport(IIII)V", at = @At("HEAD"), cancellable = true)
    private static void prominence$guard(int x, int y, int w, int h, CallbackInfo ci) {
        int[] size = ViewportGuard.check(x, y, w, h);
        if (size != null) {
            ci.cancel();
            GlStateManager._viewport(0, 0, size[0], size[1]);
        }
    }
}
