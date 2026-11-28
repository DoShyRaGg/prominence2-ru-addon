package prominence.anvil.mixin;

import net.minecraft.class_1799;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;
import prominence.anvil.AnvilConfig;

/**
 * ItemStack.getRepairCost() (method_7928): the prior-work penalty every anvil calculation reads (vanilla and the mods
 * that hook the anvil). Capped here, so items that already carry 63 or 127 are cheap again too; the stored value may keep
 * growing, but every read is capped.
 */
@Mixin(value = class_1799.class, remap = false)
public abstract class RepairCostMixin {
    @Inject(method = "method_7928()I", at = @At("RETURN"), cancellable = true)
    private void prominence$capRepairCost(CallbackInfoReturnable<Integer> cir) {
        int cap = AnvilConfig.maxPriorWorkPenalty;
        if (cap >= 0 && cir.getReturnValueI() > cap) {
            cir.setReturnValue(cap);
        }
    }
}
