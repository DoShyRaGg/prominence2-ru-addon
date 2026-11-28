package prominence.smooth.mixin;

import net.minecraft.class_1132;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.Redirect;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import prominence.smooth.SmoothHooks;

import java.util.function.BooleanSupplier;

/**
 * IntegratedServer.tick (class_1132.method_3748): every pause (Esc, losing window focus) runs saveAll (method_39218),
 * which serializes every loaded chunk of every dimension on the server thread: ~2.3 s here, 31 times in one session.
 * The save now runs at most once per pauseSaveMinIntervalSec; a skipped one is done later if the game is still paused.
 */
@Mixin(value = class_1132.class, remap = false)
public abstract class PauseSaveMixin {
    @Redirect(method = "method_3748(Ljava/util/function/BooleanSupplier;)V",
            at = @At(value = "INVOKE", target = "Lnet/minecraft/class_1132;method_39218(ZZZ)Z"))
    private boolean prominence$pauseSave(class_1132 self, boolean suppressLogs, boolean flush, boolean force) {
        return SmoothHooks.pauseSaveNow() && self.method_39218(suppressLogs, flush, force);
    }

    @Inject(method = "method_3748(Ljava/util/function/BooleanSupplier;)V", at = @At("HEAD"))
    private void prominence$deferredPauseSave(BooleanSupplier shouldKeepTicking, CallbackInfo ci) {
        if (SmoothHooks.pauseSaveDue()) {
            ((class_1132) (Object) this).method_39218(false, false, false);
        }
    }
}
