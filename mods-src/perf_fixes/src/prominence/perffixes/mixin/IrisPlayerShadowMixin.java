package prominence.perffixes.mixin;

import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * Complementary Reimagined turns entity shadows off with ENTITY_SHADOW=-1 but still declares shadowPlayer=true, so
 * Iris renders the player model into the shadow map every frame (4.9% of the render thread in the 2026-11-10 blood moon
 * profile). Design choice: no shadow of the player's own model: answer "no" for every shader pack. Iris reads this once when
 * the shader pack loads (ShadowRenderer constructor). Remove this mixin from the config to get the shadow back.
 */
@Mixin(targets = "net.irisshaders.iris.shaderpack.properties.PackShadowDirectives", remap = false)
public abstract class IrisPlayerShadowMixin {
    @Inject(method = "shouldRenderPlayer", at = @At("HEAD"), cancellable = true, require = 0)
    private void prominence$noPlayerShadow(CallbackInfoReturnable<Boolean> cir) {
        cir.setReturnValue(false);
    }
}
