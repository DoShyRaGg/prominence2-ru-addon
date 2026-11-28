package prominence.perffixes.mixin;

import net.minecraft.class_1088;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import prominence.perffixes.ModelCacheKeep;

import java.util.Map;

/** ModernFix's dynamic model provider is built after every resource reload: its caches lose the 5-minute expiry (ModelCacheKeep) */
@Mixin(targets = "org.embeddedt.modernfix.dynamicresources.DynamicBakedModelProvider", remap = false)
public abstract class ModernFixModelCacheMixin {
    @Inject(method = "<init>", at = @At("TAIL"), require = 0)
    private void prominence$keepModels(class_1088 bakery, Map<?, ?> bakedCache, CallbackInfo ci) {
        ModelCacheKeep.keep(bakery, bakedCache);
    }
}
