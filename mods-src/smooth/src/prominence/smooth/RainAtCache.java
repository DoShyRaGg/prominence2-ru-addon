package prominence.smooth;

import net.minecraft.class_1937;
import net.minecraft.class_2338;
import net.minecraft.class_310;

import java.lang.ref.WeakReference;

/**
 * World.hasRain(pos) on the client. Serene Seasons answers it in SeasonHooks.isRainingAtHook: isRaining, sky visibility,
 * heightmap, biome lookup, dimension whitelist (string building), biome tag checks, season state and seasonal temperature.
 * The client asks for every leaf block the ambient ticks hit (LeavesBlock.randomDisplayTick drips; ~1300 random blocks per
 * tick around the player, more on catch-up ticks) and for Subtle Effects / Particle Rain effects. Session 2026-11-24: at
 * the base under trees in the rain it was the top sample of ~60 slow frames (0.1-0.4 s).
 * A position's answer changes only with the weather, its block column or the season, so on the render thread it is
 * remembered per position for 20 ticks (1 s). world.isRaining() still runs on every call first (the hook's own first
 * check), so rain stopping takes effect at once. Server worlds and other threads are never cached.
 * Statistics for the freeze log: calls, hits, and the measured cost of every 16th real computation.
 */
public final class RainAtCache {
    private static final int SIZE = 1 << 13, MASK = SIZE - 1;
    private static final long EPOCH_TICKS = 20;
    private static final long[] keys = new long[SIZE];
    private static final boolean[] values = new boolean[SIZE];
    private static final int[] epochs = new int[SIZE];
    private static int epoch = 1;
    private static long epochStart = Long.MIN_VALUE;
    private static WeakReference<class_1937> world = new WeakReference<>(null);
    /** the miss being computed by the original hook (render thread only), stored at its return */
    private static long pendingKey;
    private static int pendingSlot = -1;
    private static long pendingStart;
    static long calls, dry, hits, misses, timed, timedNs;
    static volatile boolean used;

    private RainAtCache() {
    }

    /** null = compute it the normal way; FALSE/TRUE = the answer */
    public static Boolean get(class_1937 w, class_2338 pos) {
        pendingSlot = -1;
        if (!SmoothConfig.rainAtCache || w == null || pos == null || !w.method_8608()) {
            return null;
        }
        class_310 mc = class_310.method_1551();
        if (mc == null || !mc.method_18854()) {
            return null;
        }
        used = true;
        calls++;
        if (!w.method_8419()) { // isRaining: same first check as the hook, never cached
            dry++;
            return Boolean.FALSE;
        }
        long now = w.method_8510();
        if (world.get() != w || now < epochStart || now - epochStart >= EPOCH_TICKS) {
            world = new WeakReference<>(w);
            epochStart = now;
            epoch++;
        }
        long key = pos.method_10063();
        int i = (int) (key ^ (key >>> 29) ^ (key >>> 41)) * 0x9E3779B9 >>> 19 & MASK;
        if (epochs[i] == epoch && keys[i] == key) {
            hits++;
            return values[i] ? Boolean.TRUE : Boolean.FALSE;
        }
        pendingKey = key;
        pendingSlot = i;
        pendingStart = (++misses & 15) == 0 ? System.nanoTime() : 0;
        return null;
    }

    /** the original hook returned `value` for the pending miss */
    public static void store(boolean value) {
        int i = pendingSlot;
        if (i < 0) {
            return;
        }
        pendingSlot = -1;
        if (pendingStart != 0) {
            timedNs += System.nanoTime() - pendingStart;
            timed++;
        }
        keys[i] = pendingKey;
        values[i] = value;
        epochs[i] = epoch;
    }

    /** "rain-at answers reused N of M (~X ms saved)" for the freeze log */
    static String stats() {
        long avg = timed == 0 ? 0 : timedNs / timed;
        return "rain-at answers reused " + hits + " of " + (calls - dry) + " asked in rain (" + dry + " more while dry; computing one ~"
                + avg / 1000 + "." + avg % 1000 / 100 + " us, ~" + hits * avg / 1_000_000L + " ms saved)";
    }
}
