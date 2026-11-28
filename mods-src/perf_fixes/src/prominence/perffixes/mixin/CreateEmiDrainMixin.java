package prominence.perffixes.mixin;

import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import io.github.fabricators_of_create.porting_lib.transfer.MutableContainerItemContext;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;

/**
 * Create 6.0.8 CreateEmiPlugin.addDeferredRecipes builds a "drain" EMI recipe for every fluid-holding item: it drains the
 * item in a MutableContainerItemContext and asks getItemVariant().toStack(getAmount()). An item that is used up entirely
 * by draining leaves a blank variant, and ContainerItemContext.getAmount() throws on a blank variant, which aborted the
 * whole method: every spout/drain recipe after that item was missing from EMI (since the 2026-11-25 content mods,
 * "Exception loading late recipes for plugins" in the log). A blank context now reports 0, toStack(0) is empty and
 * Create's own isEmpty check skips just that one item.
 */
@Mixin(targets = "com.simibubi.create.compat.emi.CreateEmiPlugin", remap = false)
public abstract class CreateEmiDrainMixin {
    @WrapOperation(method = "addDeferredRecipes", at = @At(value = "INVOKE",
            target = "Lio/github/fabricators_of_create/porting_lib/transfer/MutableContainerItemContext;getAmount()J"), require = 0)
    private long prominence$blankIsEmpty(MutableContainerItemContext ctx, Operation<Long> original) {
        return ctx.getItemVariant().isBlank() ? 0L : original.call(ctx);
    }
}
