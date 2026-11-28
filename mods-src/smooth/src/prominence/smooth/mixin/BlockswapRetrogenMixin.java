package prominence.smooth.mixin;

import net.minecraft.class_1937;
import net.minecraft.class_2818;
import net.minecraft.class_2826;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import prominence.smooth.BlockswapCompat;

/** Block Swap: skip the full retro-gen scan of a chunk whose section palettes hold nothing to swap (see BlockswapCompat) */
@Mixin(targets = "corgitaco.blockswap.swapper.Swapper", remap = false)
public abstract class BlockswapRetrogenMixin {
    @Inject(method = "runRetroGenerator(Lnet/minecraft/class_1937;[Lnet/minecraft/class_2826;Lnet/minecraft/class_2818;)V",
            at = @At("HEAD"), cancellable = true, require = 0)
    private static void prominence$paletteCheck(class_1937 world, class_2826[] sections, class_2818 chunk, CallbackInfo ci) {
        if (BlockswapCompat.skipRetroGen(sections, chunk)) {
            ci.cancel();
        }
    }
}
