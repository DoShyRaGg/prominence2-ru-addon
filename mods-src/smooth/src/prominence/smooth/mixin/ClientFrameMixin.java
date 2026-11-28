package prominence.smooth.mixin;

import net.minecraft.class_310;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import prominence.smooth.CatchUp;
import prominence.smooth.FreezeRecorder;

/** MinecraftClient.render(boolean) (method_1523): one call per frame; its start time is all the watchdog needs */
@Mixin(value = class_310.class, remap = false)
public abstract class ClientFrameMixin {
    @Inject(method = "method_1523(Z)V", at = @At("HEAD"))
    private void prominence$frameStart(boolean tick, CallbackInfo ci) {
        FreezeRecorder.frameStart();
    }

    /** MinecraftClient.tick() (method_1574): counted per frame, see CatchUp */
    @Inject(method = "method_1574()V", at = @At("HEAD"))
    private void prominence$clientTick(CallbackInfo ci) {
        CatchUp.tick();
    }
}
