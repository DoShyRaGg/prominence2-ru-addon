package prominence.smooth.mixin;

import net.minecraft.class_1937;
import net.minecraft.class_1959;
import net.minecraft.class_2338;
import net.minecraft.class_6880;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;
import prominence.smooth.PrecipitationCache;

/** Particle Rain 4.0.2 VersionUtil.getPrecipitationAt(World, RegistryEntry<Biome>, BlockPos): see PrecipitationCache */
@Mixin(targets = "pigcart.particlerain.VersionUtil", remap = false)
public abstract class ParticleRainPrecipMixin {
    @Inject(method = "getPrecipitationAt(Lnet/minecraft/class_1937;Lnet/minecraft/class_6880;Lnet/minecraft/class_2338;)Lnet/minecraft/class_1959$class_1963;",
            at = @At("HEAD"), cancellable = true, require = 0)
    private static void prominence$cachedPrecip(class_1937 world, class_6880<class_1959> biome, class_2338 pos, CallbackInfoReturnable<class_1959.class_1963> cir) {
        class_1959.class_1963 v = PrecipitationCache.get(world, biome, pos);
        if (v != null) {
            cir.setReturnValue(v);
        }
    }
}
