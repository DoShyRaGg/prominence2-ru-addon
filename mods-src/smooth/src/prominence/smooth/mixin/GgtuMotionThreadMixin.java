package prominence.smooth.mixin;

import com.mojang.blaze3d.systems.RenderSystem;
import java.util.List;
import net.minecraft.class_4587;
import net.minecraft.class_4588;
import net.minecraft.class_630;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * Issue #21: GGTU (resolutionscaler) records model motion for its temporal upscaler through MotionVertexConsumer, hooked
 * into ModelPart rendering. Optimized Block Entities (Prominence 4.1.10) renders block-entity models on a Sodium
 * chunk-builder thread to bake them into the chunk mesh; GGTU then calls RenderSystem.getModelViewMatrix(), which asserts
 * the render thread, and the chunk section fails to build ("Chunk build failed"). Its consumer pool is a static array
 * without locking, too. Off the render thread there is no frame to record motion for: the three entry points give the
 * consumer back unwrapped (captureModel does nothing). On the render thread GGTU runs as before.
 * require 0: without GGTU (or after GGTU renames these) nothing applies; MixinCheck reports it as "ggtuMotion".
 */
@Mixin(targets = "com.maxim.resolutionscaler.render.MotionVertexConsumer", remap = false)
public abstract class GgtuMotionThreadMixin {
    @Inject(method = "captureModel(Ljava/util/List;Ljava/lang/Object;Lnet/minecraft/class_4587$class_4665;)V", at = @At("HEAD"),
            cancellable = true, require = 0)
    private static void prominence$ggtuMotionCapture(List<class_630.class_628> cuboids, Object key, class_4587.class_4665 pose, CallbackInfo ci) {
        if (!RenderSystem.isOnRenderThread()) {
            ci.cancel();
        }
    }

    @Inject(method = "model(Lnet/minecraft/class_4588;Ljava/lang/Object;)Lnet/minecraft/class_4588;", at = @At("HEAD"),
            cancellable = true, require = 0)
    private static void prominence$ggtuMotionModel(class_4588 consumer, Object key, CallbackInfoReturnable<class_4588> cir) {
        if (!RenderSystem.isOnRenderThread()) {
            cir.setReturnValue(consumer);
        }
    }

    @Inject(method = "particle(Lnet/minecraft/class_4588;Ljava/lang/Object;)Lnet/minecraft/class_4588;", at = @At("HEAD"),
            cancellable = true, require = 0)
    private static void prominence$ggtuMotionParticle(class_4588 consumer, Object key, CallbackInfoReturnable<class_4588> cir) {
        if (!RenderSystem.isOnRenderThread()) {
            cir.setReturnValue(consumer);
        }
    }
}
