package prominence.taczscaling.mixin;

import com.tacz.guns.item.ModernKineticGunScriptAPI;
import net.minecraft.class_1309;
import net.minecraft.class_2960;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;
import prominence.taczscaling.GunPerks;

/** <class>_ammo_save: with that chance the gun script's per-shot ammo reduction is skipped (shot still fires) */
@Mixin(value = ModernKineticGunScriptAPI.class, remap = false)
public abstract class AmmoSaveMixin {
    @Shadow
    private class_1309 shooter;

    @Shadow
    private class_2960 gunId;

    @Inject(method = "reduceAmmoOnce", at = @At("HEAD"), cancellable = true)
    private void prominence$ammoSave(CallbackInfoReturnable<Boolean> cir) {
        if (GunPerks.freeShot(shooter, (ModernKineticGunScriptAPI) (Object) this, gunId)) {
            cir.setReturnValue(true);
        }
    }
}
