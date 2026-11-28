package prominence.smooth.mixin;

import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Coerce;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;
import prominence.smooth.SmoothHooks;

/**
 * Sodium 0.5.13 RenderSectionManager.scheduleRebuild makes a rebuild frame-blocking if (important || shouldPrioritizeRebuild),
 * where shouldPrioritizeRebuild = "within 32 blocks of the camera". So snow, crops, water, explosions and machines near
 * the player all stall the frame. The player's own block changes already arrive with important = true (vanilla flag 8),
 * so they stay instant; everything else is meshed in the background.
 */
@Mixin(targets = "me.jellysquid.mods.sodium.client.render.chunk.RenderSectionManager", remap = false)
public abstract class AmbientRebuildMixin {
    @Inject(method = "shouldPrioritizeRebuild", at = @At("HEAD"), cancellable = true)
    private void prominence$ambientInBackground(@Coerce Object section, CallbackInfoReturnable<Boolean> cir) {
        if (SmoothHooks.ambientRebuildsInBackground()) {
            cir.setReturnValue(false);
        }
    }
}
