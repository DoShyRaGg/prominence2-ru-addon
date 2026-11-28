package prominence.smooth.mixin;

import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.ModifyArg;
import prominence.smooth.SmoothConfig;

/**
 * Estrogen (with a shader pack) switches between its window-sized targets and the main framebuffer with
 * beginWrite(false), keeping whatever viewport was set before. With an upscaler the main framebuffer is smaller
 * than the window, so the viewport is wrong for one side of every switch. beginWrite(true) sets the viewport to the
 * target actually bound; without an upscaler every target is window-sized and nothing changes.
 */
@Mixin(targets = "dev.mayaqq.estrogen.client.content.EstrogenRenderer", remap = false)
public abstract class EstrogenViewportMixin {
    @ModifyArg(method = {"afterEntities$estrogen_fabric", "afterParticles$estrogen_fabric", "onEndRender$estrogen_fabric",
            "drawCelOutlineOutsideLevelRender", "beginShaderpackBypass", "endShaderpackBypass"},
            at = @At(value = "INVOKE", target = "Lnet/minecraft/class_276;method_1235(Z)V"), require = 0)
    private boolean prominence$setViewport(boolean setViewport) {
        return setViewport || SmoothConfig.viewportGuard;
    }
}
