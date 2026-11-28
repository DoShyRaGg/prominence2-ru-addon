package prominence.taczscaling.mixin;

import net.minecraft.class_2960;
import net.minecraft.class_3264;
import net.minecraft.class_7367;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;
import prominence.taczscaling.GunPackFilter;

import java.io.InputStream;
import java.util.HashSet;
import java.util.Set;

/**
 * TaCZ serves all gun packs through one DelegatingPackResources (both assets and data): open() and getNamespaces()
 * go through GunPackFilter (hidden namespaces/files, repaired lang/terminal/tag files).
 * Intermediary: class_3262 ResourcePack, method_14405 open(ResourceType, Identifier), method_14406 getNamespaces.
 */
@Mixin(targets = "cn.sh1rocu.tacz.util.forge.DelegatingPackResources", remap = false)
public abstract class GunPackOpenMixin {
    @Inject(method = "method_14405", at = @At("HEAD"), cancellable = true, require = 0)
    private void prominence$hide(class_3264 type, class_2960 id, CallbackInfoReturnable<class_7367<InputStream>> cir) {
        if (GunPackFilter.hide(type, id)) cir.setReturnValue(null);
    }

    @Inject(method = "method_14405", at = @At("RETURN"), cancellable = true, require = 0)
    private void prominence$repair(class_3264 type, class_2960 id, CallbackInfoReturnable<class_7367<InputStream>> cir) {
        class_7367<InputStream> s = cir.getReturnValue();
        if (s != null) {
            class_7367<InputStream> w = GunPackFilter.wrap(type, id, s);
            if (w != s) cir.setReturnValue(w);
        }
    }

    @Inject(method = "method_14406", at = @At("RETURN"), cancellable = true, require = 0)
    private void prominence$namespaces(class_3264 type, CallbackInfoReturnable<Set<String>> cir) {
        Set<String> ns = cir.getReturnValue();
        if (ns == null) return;
        Set<String> out = null;
        for (String n : ns) {
            if (GunPackFilter.hideNamespace(type, n)) {
                if (out == null) out = new HashSet<>(ns);
                out.remove(n);
            }
        }
        if (out != null) cir.setReturnValue(out);
    }
}
