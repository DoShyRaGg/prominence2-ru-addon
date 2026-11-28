package prominence.perffixes.mixin;

import einstein.subtle_effects.ticking.GeyserManager;
import net.minecraft.class_1937;
import net.minecraft.class_2338;
import net.minecraft.class_2680;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * Subtle Effects runs GeyserManager.tick for every random display tick block and tests it against its fzzy_config
 * block conditions even though every geyser spawn chance is 0 in config/subtle_effects/environment.toml (~2.7% of the
 * render thread). Geysers are switched off in this pack, so skip the check entirely.
 * To bring geysers back: set the chances in environment.toml AND remove this mixin from the jar.
 */
@Mixin(value = GeyserManager.class, remap = false)
public abstract class GeyserManagerMixin {
    @Inject(method = "tick", at = @At("HEAD"), cancellable = true)
    private static void prominence$geysersOff(class_1937 level, class_2680 state, class_2338 pos, CallbackInfo ci) {
        ci.cancel();
    }
}
