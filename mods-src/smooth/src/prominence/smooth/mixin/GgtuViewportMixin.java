package prominence.smooth.mixin;

import net.minecraft.class_276;
import net.minecraft.class_761;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import prominence.smooth.ViewportGuard;

/**
 * GGTU (resolutionscaler) LevelViewportMixin merges resolutionScaler$viewportTo(RenderTarget) into WorldRenderer; it is
 * GGTU's only direct GlStateManager._viewport call. Marking it lets ViewportGuard skip GGTU's own calls without walking
 * the stack every frame (1.4.8 walked once per frame while entity outlines were drawn). Priority 1500 so GGTU's method
 * is already merged when this applies; require 0: without GGTU, ViewportGuard falls back to the stack walk.
 */
@Mixin(value = class_761.class, priority = 1500, remap = false)
public abstract class GgtuViewportMixin {
    @Inject(method = "resolutionScaler$viewportTo(Lnet/minecraft/class_276;)V", at = @At("HEAD"), require = 0)
    private static void prominence$ggtuIn(class_276 target, CallbackInfo ci) {
        ViewportGuard.ggtuEnter();
    }

    @Inject(method = "resolutionScaler$viewportTo(Lnet/minecraft/class_276;)V", at = @At("RETURN"), require = 0)
    private static void prominence$ggtuOut(class_276 target, CallbackInfo ci) {
        ViewportGuard.ggtuExit();
    }
}
