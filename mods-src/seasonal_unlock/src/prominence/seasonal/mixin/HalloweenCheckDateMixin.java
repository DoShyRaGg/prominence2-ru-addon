package prominence.seasonal.mixin;

import org.spongepowered.asm.mixin.Mixin;

/**
 * Empty on purpose: it only makes Mixin call SeasonalPlugin.postApply for sbprom's main class, whose server tick
 * lambda grants prominent:halloween_check. The rewrite itself happens in the plugin.
 */
@Mixin(targets = "com.cleannrooster.sbprom.SpellbladesXProminence", remap = false)
public abstract class HalloweenCheckDateMixin {
}
