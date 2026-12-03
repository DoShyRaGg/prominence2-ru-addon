package prominence.taczscaling.mixin;

import com.llamalad7.mixinextras.injector.wrapmethod.WrapMethod;
import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.tacz.guns.resource.modifier.AttachmentPropertyManager;
import net.minecraft.class_1309;
import net.minecraft.class_1799;
import org.spongepowered.asm.mixin.Mixin;
import prominence.taczscaling.GunPerks;

/**
 * AttachmentPropertyEvent has no shooter: remember who postChangeEvent is rebuilding the cache for. Wrapped in
 * try/finally (MixinExtras @WrapMethod, 0.5.5 ships with Fabric Loader 0.19.5), so an exception inside TACZ can't leave
 * the shooter in the ThreadLocal; the previous value is put back, in case the call is nested.
 */
@Mixin(value = AttachmentPropertyManager.class, remap = false)
public abstract class AttachmentManagerMixin {
    @WrapMethod(method = "postChangeEvent")
    private static void prominence$withShooter(class_1309 shooter, class_1799 gun, Operation<Void> original) {
        class_1309 previous = GunPerks.SHOOTER.get();
        GunPerks.SHOOTER.set(shooter);
        try {
            original.call(shooter, gun);
        } finally {
            if (previous == null) {
                GunPerks.SHOOTER.remove();
            } else {
                GunPerks.SHOOTER.set(previous);
            }
        }
    }
}
