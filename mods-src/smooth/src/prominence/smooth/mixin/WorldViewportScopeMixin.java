package prominence.smooth.mixin;

import net.minecraft.class_4587;
import net.minecraft.class_757;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import prominence.smooth.ViewportGuard;

/** GameRenderer.renderWorld (method_3188): world, entities and the held item; the span ViewportGuard watches */
@Mixin(value = class_757.class, remap = false)
public abstract class WorldViewportScopeMixin {
    @Inject(method = "method_3188(FJLnet/minecraft/class_4587;)V", at = @At("HEAD"))
    private void prominence$enter(float tickDelta, long limitTime, class_4587 matrices, CallbackInfo ci) {
        ViewportGuard.enter();
    }

    @Inject(method = "method_3188(FJLnet/minecraft/class_4587;)V", at = @At("RETURN"))
    private void prominence$exit(float tickDelta, long limitTime, class_4587 matrices, CallbackInfo ci) {
        ViewportGuard.exit();
    }
}
