package prominence.perffixes.mixin;

import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Coerce;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;
import prominence.perffixes.LdlBackgroundRebuild;

/**
 * Sodium 0.5.13 RenderSectionManager.scheduleRebuild: IMPORTANT_REBUILD if (important || shouldPrioritizeRebuild(section)).
 * For rebuilds requested by LambDynLights (important=false) skip the "near the camera" promotion, so they are built in
 * the background instead of blocking the frame. See {@link LdlBackgroundRebuild}.
 */
@Mixin(targets = "me.jellysquid.mods.sodium.client.render.chunk.RenderSectionManager", remap = false)
public abstract class SodiumLightRebuildMixin {
    @Inject(method = "shouldPrioritizeRebuild", at = @At("HEAD"), cancellable = true, require = 0)
    private void prominence$notForDynamicLights(@Coerce Object section, CallbackInfoReturnable<Boolean> cir) {
        if (LdlBackgroundRebuild.depth > 0) cir.setReturnValue(false);
    }
}
