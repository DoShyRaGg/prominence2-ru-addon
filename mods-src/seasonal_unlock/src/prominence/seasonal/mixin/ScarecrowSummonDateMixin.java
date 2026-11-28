package prominence.seasonal.mixin;

import net.minecraft.class_2276;
import org.spongepowered.asm.mixin.Mixin;

/**
 * Empty on purpose: it only makes Mixin call SeasonalPlugin.postApply for CarvedPumpkinBlock, after sbprom's
 * CarvedPumpkinBlockMixin has merged its Devious Jack o'Lantern handler. The rewrite itself happens in the plugin.
 */
@Mixin(value = class_2276.class, remap = false)
public abstract class ScarecrowSummonDateMixin {
}
