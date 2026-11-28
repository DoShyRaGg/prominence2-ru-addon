package prominence.perffixes.mixin;

import circuitlord.reactivemusic.SongPicker;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * Reactive Music's SongPicker.tickBlockCounterMap scans one 51x51 slice of blocks around the player every client tick
 * (~1.4% of the render thread in a spark profile) only to tell what the player is standing near. Run it every
 * other tick: a full sweep then takes ~5 s instead of ~2.5 s, which music selection does not notice.
 */
@Mixin(value = SongPicker.class, remap = false)
public abstract class ReactiveMusicMixin {
    @Unique
    private static int prominence$tick;

    @Inject(method = "tickBlockCounterMap", at = @At("HEAD"), cancellable = true)
    private static void prominence$everyOtherTick(CallbackInfo ci) {
        if ((prominence$tick++ & 1) != 0) {
            ci.cancel();
        }
    }
}
