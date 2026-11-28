package prominence.smooth.mixin;

import net.minecraft.class_2960;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;
import prominence.smooth.XaeroColours;

/** Xaero lib: block texture colour from the block atlas instead of decoding the PNG again, see XaeroColours */
@Mixin(targets = "xaero.lib.client.level.block.BlockTextureColorUtils", remap = false)
public abstract class XaeroColourMixin {
    @Inject(method = "getUncachedTextureColor", at = @At("HEAD"), cancellable = true, require = 0)
    private void prominence$atlasColour(class_2960 file, boolean rejectBlack, CallbackInfoReturnable<Integer> cir) {
        Integer colour = XaeroColours.averageColour(file, rejectBlack);
        if (colour != null) {
            cir.setReturnValue(colour);
        }
    }
}
