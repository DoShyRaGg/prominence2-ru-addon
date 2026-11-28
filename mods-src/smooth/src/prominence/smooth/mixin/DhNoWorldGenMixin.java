package prominence.smooth.mixin;

import com.seibel.distanthorizons.core.wrapperInterfaces.world.IServerLevelWrapper;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;
import prominence.smooth.DhWorldGenFilter;

/**
 * Distant Horizons 3.3.2: AbstractDhServerLevel.shouldDoWorldGen() only reads the global generatorPlan, and
 * LodRequestModule asks it every tick to start/stop the distant generator of that level. For the dimensions in
 * SmoothConfig.dhNoWorldGenDimensions it answers false: no background chunk generation there, while LODs of chunks the
 * player loads (and the ones already in the database) still render. DhServerLevel calls super, DhClientServerLevel
 * (singleplayer) inherits it, so one injection covers both.
 */
@Mixin(targets = "com.seibel.distanthorizons.core.level.AbstractDhServerLevel", remap = false)
public abstract class DhNoWorldGenMixin {
    @Unique
    private int prominence$genState; // 0 not checked, 1 allowed, -1 blocked

    @Shadow
    public abstract IServerLevelWrapper getServerLevelWrapper();

    @Inject(method = "shouldDoWorldGen()Z", at = @At("HEAD"), cancellable = true, require = 0)
    private void prominence$noWorldGen(CallbackInfoReturnable<Boolean> cir) {
        if (prominence$genState == 0) {
            String dim;
            try {
                IServerLevelWrapper w = getServerLevelWrapper();
                dim = w == null ? null : w.getDimensionName();
            } catch (Throwable t) {
                dim = null;
            }
            if (dim == null) {
                return; // not ready yet, ask again next tick
            }
            prominence$genState = DhWorldGenFilter.blocked(dim) ? -1 : 1;
        }
        if (prominence$genState < 0) {
            cir.setReturnValue(false);
        }
    }
}
