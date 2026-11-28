package prominence.perffixes.mixin;

import net.minecraft.class_1657;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * Dynamic Resource Bars 0.8.1 HealthBarRenderer.getTemperatureScale looks up thermoo$getTemperatureScale by
 * reflection on every frame and, unlike its other Thermoo helpers, does not check whether Thermoo is installed.
 * Thermoo is not in this pack, so every frame throws and catches a NoSuchMethodException and returns 0
 * (0.34% of the render thread). Return that 0 directly when Thermoo is absent.
 */
@Mixin(targets = "dev.muon.dynamic_resource_bars.render.HealthBarRenderer", remap = false)
public abstract class DrbThermooMixin {
    @Unique
    private static final boolean PROMINENCE$THERMOO = net.fabricmc.loader.api.FabricLoader.getInstance().isModLoaded("thermoo");

    @Inject(method = "getTemperatureScale", at = @At("HEAD"), cancellable = true, require = 0)
    private static void prominence$noThermoo(class_1657 player, CallbackInfoReturnable<Float> cir) {
        if (!PROMINENCE$THERMOO) cir.setReturnValue(0.0f);
    }
}
