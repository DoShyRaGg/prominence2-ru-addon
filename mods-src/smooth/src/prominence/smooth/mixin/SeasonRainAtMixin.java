package prominence.smooth.mixin;

import net.minecraft.class_1937;
import net.minecraft.class_2338;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;
import prominence.smooth.RainAtCache;

/** Serene Seasons 9.1 SeasonHooks.isRainingAtHook(World, BlockPos) - World.hasRain with seasons: see RainAtCache */
@Mixin(targets = "sereneseasons.season.SeasonHooks", remap = false)
public abstract class SeasonRainAtMixin {
    @Inject(method = "isRainingAtHook(Lnet/minecraft/class_1937;Lnet/minecraft/class_2338;)Z", at = @At("HEAD"), cancellable = true, require = 0)
    private static void prominence$rainAt(class_1937 world, class_2338 pos, CallbackInfoReturnable<Boolean> cir) {
        Boolean v = RainAtCache.get(world, pos);
        if (v != null) {
            cir.setReturnValue(v);
        }
    }

    @Inject(method = "isRainingAtHook(Lnet/minecraft/class_1937;Lnet/minecraft/class_2338;)Z", at = @At("RETURN"), require = 0)
    private static void prominence$rainAtStore(class_1937 world, class_2338 pos, CallbackInfoReturnable<Boolean> cir) {
        RainAtCache.store(cir.getReturnValueZ());
    }
}
