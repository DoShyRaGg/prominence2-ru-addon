package prominence.taczscaling.mixin;

import com.tacz.guns.resource.modifier.AttachmentPropertyManager;
import net.minecraft.class_1309;
import net.minecraft.class_1799;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import prominence.taczscaling.GunPerks;

/** AttachmentPropertyEvent has no shooter: remember who postChangeEvent is rebuilding the cache for */
@Mixin(value = AttachmentPropertyManager.class, remap = false)
public abstract class AttachmentManagerMixin {
    @Inject(method = "postChangeEvent", at = @At("HEAD"))
    private static void prominence$enter(class_1309 shooter, class_1799 gun, CallbackInfo ci) {
        GunPerks.SHOOTER.set(shooter);
    }

    @Inject(method = "postChangeEvent", at = @At("RETURN"))
    private static void prominence$exit(class_1309 shooter, class_1799 gun, CallbackInfo ci) {
        GunPerks.SHOOTER.remove();
    }
}
