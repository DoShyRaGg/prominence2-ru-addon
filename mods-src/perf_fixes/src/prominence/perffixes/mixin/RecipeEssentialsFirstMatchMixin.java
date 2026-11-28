package prominence.perffixes.mixin;

import net.minecraft.class_1263;
import net.minecraft.class_1863;
import net.minecraft.class_1937;
import net.minecraft.class_3956;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;
import prominence.perffixes.CraftingIndex;

import java.util.Optional;

/**
 * The server's RecipeManager is Recipe Essentials' subclass; its getFirstMatch override runs before its cache, before
 * vanilla and before BCLib's full-scan sort. CRAFTING lookups are answered from CraftingIndex: The Graveyard's
 * staff-recipe check did a getFirstMatch on every crafting-grid change, which missed Recipe Essentials' cache (then it
 * also ran getAllMatches) and went through BCLib's scan of every recipe: 250-280 ms server ticks per click (2026-11-26).
 */
@Mixin(targets = "com.recipeessentials.recipecache.RecipeManager", remap = false)
public abstract class RecipeEssentialsFirstMatchMixin {
    @SuppressWarnings({"rawtypes", "unchecked"})
    @Inject(method = "method_8132", at = @At("HEAD"), cancellable = true, require = 0)
    private void prominence$indexedFirstMatch(class_3956 type, class_1263 inv, class_1937 world, CallbackInfoReturnable<Optional> cir) {
        if (type == class_3956.field_17545) {
            Optional r = CraftingIndex.firstMatch((class_1863) (Object) this, inv, world);
            if (r != null) {
                cir.setReturnValue(r);
            }
        }
    }
}
