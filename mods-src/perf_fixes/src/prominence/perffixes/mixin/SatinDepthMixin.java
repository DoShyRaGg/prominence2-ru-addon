package prominence.perffixes.mixin;

import net.irisshaders.iris.api.v0.IrisApi;
import net.minecraft.class_276;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * Satin 1.14 (bundled by Blur, Effective and Wakes) adds freezeDepthMap() to Framebuffer and calls it for the main
 * framebuffer after every world render: glCopyTexSubImage2D of the whole depth buffer into its "still depth" texture,
 * whether or not any mod reads it. With an Iris shader pack the world is drawn into Iris' own targets, so the copy is
 * useless, and in spark profiles it was 15-17% of the render thread (the driver stalls on it).
 * Skip the copy while a shader pack is active; without shaders Satin behaves as before (Estrogen's post effects need it).
 * priority 1500: applied after Satin's mixin (1000), so the merged method already exists in the target class.
 */
@Mixin(value = class_276.class, priority = 1500, remap = false)
public abstract class SatinDepthMixin {
    @Inject(method = "freezeDepthMap", at = @At("HEAD"), cancellable = true, remap = false, require = 0)
    private void prominence$skipWithShaders(CallbackInfo ci) {
        if (IrisApi.getInstance().isShaderPackInUse()) {
            ci.cancel();
        }
    }
}
