package prominence.perffixes.mixin;

import com.llamalad7.mixinextras.injector.wrapmethod.WrapMethod;
import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import net.minecraft.class_1140;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import prominence.perffixes.PerfLog;

import java.util.ConcurrentModificationException;

/**
 * SoundSystem (class_1140) private tick() = method_4857 iterates its playing-sound maps. A mod that starts or stops a
 * sound off the render thread changes those maps mid-iteration and the game crashes with ConcurrentModificationException
 * (crash 2026-11-06 19:02). Skip that one sound tick instead: the next tick (50 ms later) does the same work again.
 * Logged through the mod's logger at most once every 30 s, with the number of skips since the last line.
 */
@Mixin(value = class_1140.class, remap = false)
public abstract class SoundSystemMixin {
    @Unique
    private static final long PROMINENCE$LOG_EVERY_MS = 30_000;
    @Unique
    private static long prominence$lastLog = Long.MIN_VALUE / 2;
    @Unique
    private static int prominence$unlogged;
    @Unique
    private static long prominence$total;

    @WrapMethod(method = "method_4857")
    private void prominence$guardTick(Operation<Void> original) {
        try {
            original.call();
        } catch (ConcurrentModificationException e) {
            prominence$total++;
            long now = System.currentTimeMillis();
            if (now - prominence$lastLog >= PROMINENCE$LOG_EVERY_MS) {
                PerfLog.LOG.warn("[prominence_perf_fixes] skipped a sound tick: a mod changed the sound list from another thread ({} more since the last line, {} in total)",
                        prominence$unlogged, prominence$total);
                prominence$lastLog = now;
                prominence$unlogged = 0;
            } else {
                prominence$unlogged++;
            }
        }
    }
}
