package prominence.smooth.mixin;

import net.minecraft.class_1959;
import net.minecraft.class_2338;
import net.minecraft.class_638;
import net.minecraft.class_6880;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;
import prominence.smooth.ParticleRainCompat;

/** Particle Rain: the biome of one block position is looked up once per tick, not once per particle type. */
@Mixin(targets = "pigcart.particlerain.ParticleSpawner", remap = false)
public abstract class ParticleRainBiomeMixin {
    @Redirect(method = "tickBlockFX", require = 0,
            at = @At(value = "INVOKE", target = "Lnet/minecraft/class_638;method_23753(Lnet/minecraft/class_2338;)Lnet/minecraft/class_6880;"))
    private static class_6880<class_1959> prominence$biome(class_638 world, class_2338 pos) {
        return ParticleRainCompat.biome(world, pos);
    }
}
