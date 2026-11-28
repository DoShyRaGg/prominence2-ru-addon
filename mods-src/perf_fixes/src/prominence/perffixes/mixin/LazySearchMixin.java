package prominence.perffixes.mixin;

import net.minecraft.class_1123;
import net.minecraft.class_1124;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import prominence.perffixes.LazySearch;

import java.util.List;

/**
 * Vanilla's creative-tab and recipe-book search trees (SearchManager instance, class_1124$class_7457.method_43807
 * setEntries) are built on the client thread as soon as their entries arrive: the recipe book's at every join, the
 * creative one whenever the item groups refresh, which EMI forces at every join ("Reloading item groups on client
 * thread took 13051ms"). Each build reads the tooltip of every item/recipe result and sorts it into a suffix array.
 * In survival with EMI neither search is typed into, so the tree is now built the first time it is searched.
 * Intermediary: field_39203 the provider factory, field_39204 the current provider.
 */
@Mixin(targets = "net.minecraft.class_1124$class_7457", remap = false)
public abstract class LazySearchMixin {
    @Shadow
    @Final
    private class_1124.class_7456<?> field_39203;
    @Shadow
    class_1123<?> field_39204;

    @SuppressWarnings({"unchecked", "rawtypes"})
    @Inject(method = "method_43807(Ljava/util/List;)V", at = @At("HEAD"), cancellable = true, require = 0)
    private void prominence$lazy(List<?> values, CallbackInfo ci) {
        ci.cancel();
        this.field_39204 = new LazySearch((class_1124.class_7456) this.field_39203, values);
    }
}
