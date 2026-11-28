package prominence.perffixes.mixin;

import net.minecraft.class_746;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * AdventureZ 1.4.20 checks its dragon keys (fly down = Left Alt, fire breath = `) on every client tick and passes
 * MinecraftClient.player straight to these helpers without a null check. Pressing Alt while the game is still loading
 * (Alt+Tab is enough) crashed the client with "player is null" (crash-2026-11-10_01.54.32). With no player there is no
 * dragon to steer, so just skip the call.
 */
@Mixin(targets = "net.adventurez.entity.DragonEntity", remap = false)
public abstract class AdventurezKeysMixin {
    @Inject(method = "flyDragonDown(Lnet/minecraft/class_746;Ljava/lang/String;)V", at = @At("HEAD"), cancellable = true, require = 0)
    private static void prominence$flyDownWithoutPlayer(class_746 player, String key, CallbackInfo ci) {
        if (player == null) ci.cancel();
    }

    @Inject(method = "dragonFireBreath(Lnet/minecraft/class_746;)V", at = @At("HEAD"), cancellable = true, require = 0)
    private static void prominence$fireBreathWithoutPlayer(class_746 player, CallbackInfo ci) {
        if (player == null) ci.cancel();
    }
}
