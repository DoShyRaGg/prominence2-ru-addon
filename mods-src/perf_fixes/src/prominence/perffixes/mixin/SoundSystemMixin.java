package prominence.perffixes.mixin;

import com.llamalad7.mixinextras.injector.wrapmethod.WrapMethod;
import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import net.minecraft.class_1140;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;

import java.util.ConcurrentModificationException;

/**
 * SoundSystem (class_1140) private tick() = method_4857 iterates its playing-sound maps. A mod that starts or stops a
 * sound off the render thread changes those maps mid-iteration and the game crashes with ConcurrentModificationException
 * (crash 2026-11-06 19:02). Skip that one sound tick instead: the next tick (50 ms later) does the same work again.
 */
@Mixin(value = class_1140.class, remap = false)
public abstract class SoundSystemMixin {
    @Unique
    private static int prominence$skipped;

    @WrapMethod(method = "method_4857")
    private void prominence$guardTick(Operation<Void> original) {
        try {
            original.call();
        } catch (ConcurrentModificationException e) {
            if (prominence$skipped++ < 5) {
                System.err.println("[prominence_perf_fixes] skipped a sound tick: a mod changed the sound list from another thread");
            }
        }
    }
}
