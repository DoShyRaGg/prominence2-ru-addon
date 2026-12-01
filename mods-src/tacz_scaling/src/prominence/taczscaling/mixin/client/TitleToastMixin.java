package prominence.taczscaling.mixin.client;

import net.minecraft.class_332;
import net.minecraft.class_442;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import prominence.taczscaling.MixinReport;

/** TitleScreen.render (class_442.method_25394): shows MixinReport's toast once, when a fix did not apply */
@Mixin(value = class_442.class, remap = false)
public abstract class TitleToastMixin {
    @Inject(method = "method_25394", at = @At("HEAD"), require = 0)
    private void prominence$mixinToast(class_332 context, int mouseX, int mouseY, float delta, CallbackInfo ci) {
        MixinReport.titleFrame();
    }
}
