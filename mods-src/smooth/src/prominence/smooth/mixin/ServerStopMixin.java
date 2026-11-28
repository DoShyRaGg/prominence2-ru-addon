package prominence.smooth.mixin;

import net.minecraft.server.MinecraftServer;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import prominence.smooth.SavedDataWriter;

/** MinecraftServer.shutdown(): wait for the background saved-data writes before the world is closed */
@Mixin(value = MinecraftServer.class, remap = false)
public abstract class ServerStopMixin {
    @Inject(method = "method_3782()V", at = @At("RETURN"), require = 0)
    private void prominence$flushSavedData(CallbackInfo ci) {
        SavedDataWriter.flush(30_000);
    }
}
