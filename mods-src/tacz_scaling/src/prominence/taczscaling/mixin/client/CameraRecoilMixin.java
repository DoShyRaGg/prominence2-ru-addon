package prominence.taczscaling.mixin.client;

import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.ModifyArg;
import prominence.taczscaling.GunPerksClient;

/**
 * gun_recoil: CameraSetupEvent.initialCameraRecoil (client, on every shot) feeds the cached recoil multiplier into
 * GunRecoil.genPitch/YawSplineFunction(float); scale that argument for the local player.
 */
@Mixin(targets = "com.tacz.guns.client.event.CameraSetupEvent", remap = false)
public abstract class CameraRecoilMixin {
    @ModifyArg(method = "initialCameraRecoil", at = @At(value = "INVOKE",
            target = "Lcom/tacz/guns/resource/pojo/data/gun/GunRecoil;genPitchSplineFunction(F)Lorg/apache/commons/math3/analysis/polynomials/PolynomialSplineFunction;"))
    private static float prominence$pitch(float modifier) {
        return modifier * GunPerksClient.recoilFactor();
    }

    @ModifyArg(method = "initialCameraRecoil", at = @At(value = "INVOKE",
            target = "Lcom/tacz/guns/resource/pojo/data/gun/GunRecoil;genYawSplineFunction(F)Lorg/apache/commons/math3/analysis/polynomials/PolynomialSplineFunction;"))
    private static float prominence$yaw(float modifier) {
        return modifier * GunPerksClient.recoilFactor();
    }
}
