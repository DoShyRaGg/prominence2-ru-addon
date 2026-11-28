package prominence.smooth;

import net.minecraft.class_1959;
import net.minecraft.class_2338;
import net.minecraft.class_638;
import net.minecraft.class_6880;

import java.lang.ref.WeakReference;

/**
 * Particle Rain's ParticleSpawner.tickBlockFX runs for every block of the vanilla random display tick (~1300 per tick) and,
 * for each of its ~16 particle types whose weather is current, asks the world for the biome at the same position again
 * (a fuzzy biome lookup + chunk lookup each time): 4-6 % of the render thread in the spark profile. The same position in
 * the same tick has the same biome, so repeated questions get the stored answer. Render thread only.
 * Intermediary: class_2338.method_10063 asLong, class_1937.method_8510 getTime, class_4538.method_23753 getBiome.
 */
public final class ParticleRainCompat {
    private static final int SIZE = 16;
    private static final long[] keys = new long[SIZE];
    private static final long[] times = new long[SIZE];
    @SuppressWarnings("unchecked")
    private static final class_6880<class_1959>[] values = new class_6880[SIZE];
    private static WeakReference<class_638> world = new WeakReference<>(null);
    static long calls, hits;
    static volatile boolean used;

    private ParticleRainCompat() {
    }

    public static class_6880<class_1959> biome(class_638 w, class_2338 pos) {
        if (!SmoothConfig.particleRainBiomeCache) {
            return w.method_23753(pos);
        }
        used = true;
        calls++;
        if (world.get() != w) {
            world = new WeakReference<>(w);
            java.util.Arrays.fill(values, null);
        }
        long key = pos.method_10063();
        long time = w.method_8510();
        int slot = (int) (key ^ (key >>> 29) ^ (key >>> 47)) & (SIZE - 1);
        class_6880<class_1959> v = values[slot];
        if (v != null && keys[slot] == key && times[slot] == time) {
            hits++;
            return v;
        }
        v = w.method_23753(pos);
        keys[slot] = key;
        times[slot] = time;
        values[slot] = v;
        return v;
    }
}
