package prominence.trims.mixin;

import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import com.llamalad7.mixinextras.sugar.Local;
import net.minecraft.class_2378;
import net.minecraft.class_5350;
import net.minecraft.class_5455;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import prominence.trims.TrimFilter;

import java.util.Map;

/**
 * DataPackContents.repopulateTags: the tag map goes to Registry.populateTags after All The Trims added every item to
 * #trim_materials (its ModifyExpressionValue on the collect before); TrimFilter keeps only materials that do something.
 */
@Mixin(value = class_5350.class, remap = false)
public abstract class TrimMaterialsTagMixin {
    @SuppressWarnings("rawtypes")
    @WrapOperation(method = "method_40422", at = @At(value = "INVOKE", target = "Lnet/minecraft/class_2378;method_40257(Ljava/util/Map;)V"), require = 0)
    private static void prominence$onlyEffectTrims(class_2378 registry, Map tags, Operation<Void> original, @Local(argsOnly = true) class_5455 drm) {
        original.call(registry, TrimFilter.filter(registry, tags, drm));
    }
}
