package prominence.taczscaling.mixin;

import net.minecraft.class_1657;
import net.minecraft.class_5132;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;
import prominence.taczscaling.GunAttrs;

/** PlayerEntity.createPlayerAttributes (method_26956): give players the gun skill attributes */
@Mixin(value = class_1657.class, remap = false)
public abstract class PlayerAttributesMixin {
    @Inject(method = "method_26956", at = @At("RETURN"))
    private static void prominence$gunAttributes(CallbackInfoReturnable<class_5132.class_5133> cir) {
        GunAttrs.addTo(cir.getReturnValue());
    }
}
