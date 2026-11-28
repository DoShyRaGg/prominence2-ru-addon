package prominence.perffixes.mixin;

import net.minecraft.class_1263;
import net.minecraft.class_1863;
import net.minecraft.class_1937;
import net.minecraft.class_3956;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;
import prominence.perffixes.CraftingIndex;

import java.util.List;

/** Polymorph's recipe lookup (every crafting-grid change): getAllMatches through CraftingIndex instead of a full scan */
@Mixin(targets = "com.illusivesoulworks.polymorph.common.capability.AbstractRecipeData", remap = false)
public abstract class PolymorphRecipeMixin {
    @SuppressWarnings("rawtypes")
    @Redirect(method = "getRecipe", at = @At(value = "INVOKE",
            target = "Lnet/minecraft/class_1863;method_17877(Lnet/minecraft/class_3956;Lnet/minecraft/class_1263;Lnet/minecraft/class_1937;)Ljava/util/List;"),
            require = 0)
    private List prominence$indexedMatches(class_1863 manager, class_3956 type, class_1263 inv, class_1937 world) {
        return CraftingIndex.allMatches(manager, type, inv, world);
    }
}
