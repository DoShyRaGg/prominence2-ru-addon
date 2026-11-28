package prominence.taczscaling.mixin;

import net.minecraft.class_3262;
import net.minecraft.class_3264;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.ModifyVariable;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import prominence.taczscaling.GunPackFilter;

/**
 * findResources of TaCZ's gun pack resources (NamespaceFilteredPackResources overrides DelegatingPackResources'):
 * hidden namespaces are skipped, hidden files never reach the consumer, repaired files are served repaired.
 * Intermediary: method_14408 findResources(ResourceType, String namespace, String prefix, ResultConsumer).
 */
@Mixin(targets = {"com.tacz.guns.resource.NamespaceFilteredPackResources", "cn.sh1rocu.tacz.util.forge.DelegatingPackResources"}, remap = false)
public abstract class GunPackFindMixin {
    @Inject(method = "method_14408", at = @At("HEAD"), cancellable = true, require = 0)
    private void prominence$skipNamespace(class_3264 type, String namespace, String prefix, class_3262.class_7664 consumer, CallbackInfo ci) {
        if (GunPackFilter.hideNamespace(type, namespace)) ci.cancel();
    }

    @ModifyVariable(method = "method_14408", at = @At("HEAD"), argsOnly = true, require = 0)
    private class_3262.class_7664 prominence$filter(class_3262.class_7664 consumer, class_3264 type, String namespace, String prefix) {
        if (consumer == null) return null;
        return (id, sup) -> {
            if (!GunPackFilter.hide(type, id)) consumer.accept(id, GunPackFilter.wrap(type, id, sup));
        };
    }
}
