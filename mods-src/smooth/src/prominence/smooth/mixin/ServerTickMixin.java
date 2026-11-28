package prominence.smooth.mixin;

import net.minecraft.server.MinecraftServer;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import prominence.smooth.FreezeRecorder;

import java.util.function.BooleanSupplier;

/** MinecraftServer.tick (method_3748): start and end of every real (not paused) server tick */
@Mixin(value = MinecraftServer.class, remap = false)
public abstract class ServerTickMixin {
    @Inject(method = "method_3748(Ljava/util/function/BooleanSupplier;)V", at = @At("HEAD"))
    private void prominence$tickStart(BooleanSupplier shouldKeepTicking, CallbackInfo ci) {
        FreezeRecorder.serverTickStart();
    }

    @Inject(method = "method_3748(Ljava/util/function/BooleanSupplier;)V", at = @At("RETURN"))
    private void prominence$tickEnd(BooleanSupplier shouldKeepTicking, CallbackInfo ci) {
        FreezeRecorder.serverTickEnd();
    }
}
