package prominence.smooth;

import net.minecraft.class_1937;
import net.minecraft.class_1959;
import net.minecraft.class_2338;
import net.minecraft.class_310;
import net.minecraft.class_6880;

import java.lang.ref.WeakReference;

/**
 * Particle Rain asks "rain, snow or nothing here?" (VersionUtil.getPrecipitationAt -> Biome.getPrecipitation) for
 * thousands of block positions every tick: surface splashes, sky particles, block effects. With Serene Seasons each
 * answer runs its seasonal chain (dimension whitelist with string building, two biome tag checks, season state and
 * sub-season, altitude temperature): 283 frames / 57 s of stutter in the winter session of 2026-11-14.
 * The answer for a position depends only on its biome, its temperature and the sub-season, so it is remembered per
 * position (with the biome it was computed for) and forgotten every 600 ticks (30 s) and on a world change; a
 * sub-season lasts days. Render thread only (Particle Core may tick particles on other threads; those go uncached).
 */
public final class PrecipitationCache {
    private static final int SIZE = 1 << 14, MASK = SIZE - 1;
    private static final long EPOCH_TICKS = 600;
    private static final long[] keys = new long[SIZE];
    private static final Object[] biomes = new Object[SIZE];
    private static final class_1959.class_1963[] values = new class_1959.class_1963[SIZE];
    private static final int[] epochs = new int[SIZE];
    private static int epoch = 1;
    private static long epochStart = Long.MIN_VALUE;
    private static WeakReference<class_1937> world = new WeakReference<>(null);
    static long calls, hits;
    static volatile boolean used;

    private PrecipitationCache() {
    }

    /** null = not cached here (caller computes it the normal way) */
    public static class_1959.class_1963 get(class_1937 w, class_6880<class_1959> biome, class_2338 pos) {
        if (!SmoothConfig.particleRainPrecipCache || w == null || biome == null || pos == null) {
            return null;
        }
        class_310 mc = class_310.method_1551();
        if (mc == null || !mc.method_18854()) {
            return null;
        }
        used = true;
        calls++;
        long now = w.method_8510();
        if (world.get() != w || now < epochStart || now - epochStart >= EPOCH_TICKS) {
            world = new WeakReference<>(w);
            epochStart = now;
            epoch++;
        }
        long key = pos.method_10063();
        int i = (int) (key ^ (key >>> 29) ^ (key >>> 41)) * 0x9E3779B9 >>> 18 & MASK;
        if (epochs[i] == epoch && keys[i] == key && biomes[i] == biome) {
            hits++;
            return values[i];
        }
        class_1959.class_1963 v = biome.comp_349().method_48162(pos);
        keys[i] = key;
        biomes[i] = biome;
        values[i] = v;
        epochs[i] = epoch;
        return v;
    }
}
