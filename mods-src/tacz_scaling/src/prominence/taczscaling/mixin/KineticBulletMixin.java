package prominence.taczscaling.mixin;

import com.tacz.guns.entity.EntityKineticBullet;
import net.minecraft.class_1676;
import net.minecraft.class_243;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.ModifyArg;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;
import prominence.taczscaling.Scaling;

/**
 * remap = false: TACZ's own methods keep their names, and every Minecraft name below is already intermediary
 * (class_1676 Projectile, method_24921 getOwner, class_243 Vec3, class_3965 BlockHitResult, class_1297 Entity).
 */
@Mixin(value = EntityKineticBullet.class, remap = false)
public abstract class KineticBulletMixin {

    // getDamage(Vec3) is the single place TACZ turns gun data + distance falloff into hit damage
    @Inject(method = "getDamage(Lnet/minecraft/class_243;)F", at = @At("RETURN"), cancellable = true)
    private void prominence$scaleDamage(class_243 hitVec, CallbackInfoReturnable<Float> cir) {
        cir.setReturnValue(cir.getReturnValueF() * Scaling.multiplier(((class_1676) (Object) this).method_24921())
                * Scaling.gunMultiplier(((EntityKineticBullet) (Object) this).getGunId())); // per-gun balance (gun_balance.py)
    }

    // rockets, grenade launchers and explosive rounds: scale the damage argument of every explosion the bullet makes
    @ModifyArg(method = {
            "onBulletTick()V",
            "onHitBlock(Lnet/minecraft/class_3965;Lnet/minecraft/class_243;Lnet/minecraft/class_243;)V",
            "onHitEntity(Lcom/tacz/guns/util/TacHitResult;Lnet/minecraft/class_243;Lnet/minecraft/class_243;)V"},
            at = @At(value = "INVOKE", target = "Lcom/tacz/guns/util/ExplodeUtil;createExplosion(Lnet/minecraft/class_1297;Lnet/minecraft/class_1297;FFZZLnet/minecraft/class_243;)V"),
            index = 2)
    private float prominence$scaleExplosion(float damage) {
        return damage * Scaling.explosionMultiplier(((class_1676) (Object) this).method_24921(), ((EntityKineticBullet) (Object) this).getGunId());
    }
}
