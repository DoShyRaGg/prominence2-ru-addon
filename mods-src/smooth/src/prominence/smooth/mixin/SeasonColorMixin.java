package prominence.smooth.mixin;

import com.google.common.collect.Multimap;
import net.minecraft.class_1959;
import net.minecraft.class_6539;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;
import prominence.smooth.SeasonColorFast;
import sereneseasons.season.SeasonColorHandlers;

/**
 * Serene Seasons' grass/foliage resolver lambdas: in a dimension without seasons return the original colour directly
 * instead of running resolveColors (see SeasonColorFast). A redirect, not a cancellable inject: this runs millions of
 * times and must not allocate a callback object per call.
 */
@Mixin(value = SeasonColorHandlers.class, remap = false)
public abstract class SeasonColorMixin {
    @Shadow
    @Final
    private static Multimap<?, ?> resolverOverrides;
    @Shadow
    private static class_6539 originalGrassColorResolver;
    @Shadow
    private static class_6539 originalFoliageColorResolver;

    @Shadow
    private static int resolveColors(SeasonColorHandlers.ResolverType type, class_1959 biome, double x, double z) {
        throw new AssertionError();
    }

    @Redirect(method = {"lambda$registerGrassAndFoliageColorHandlers$0(Lnet/minecraft/class_1959;DD)I",
            "lambda$registerGrassAndFoliageColorHandlers$1(Lnet/minecraft/class_1959;DD)I"}, require = 0,
            at = @At(value = "INVOKE", target = "Lsereneseasons/season/SeasonColorHandlers;resolveColors(Lsereneseasons/season/SeasonColorHandlers$ResolverType;Lnet/minecraft/class_1959;DD)I"))
    private static int prominence$seasonColour(SeasonColorHandlers.ResolverType type, class_1959 biome, double x, double z) {
        if (resolverOverrides.isEmpty()) {
            class_6539 original = type == SeasonColorHandlers.ResolverType.GRASS ? originalGrassColorResolver : originalFoliageColorResolver;
            if (original != null) {
                int colour = original.getColor(biome, x, z);
                if (SeasonColorFast.noSeasonsHere()) {
                    return colour;
                }
                // with seasons: the answer depends on (biome, type, original colour, season) only, see SeasonColorFast
                int t = type.ordinal();
                long m = SeasonColorFast.memoGet(biome, t, colour);
                if (m >= Integer.MIN_VALUE) {
                    return (int) m;
                }
                int r = resolveColors(type, biome, x, z);
                if (m != SeasonColorFast.NO_MEMO) {
                    SeasonColorFast.memoPut(biome, t, colour, m, r);
                }
                return r;
            }
        }
        return resolveColors(type, biome, x, z);
    }
}
