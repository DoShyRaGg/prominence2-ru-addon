package prominence.smooth;

import it.unimi.dsi.fastutil.objects.Object2IntLinkedOpenHashMap;
import it.unimi.dsi.fastutil.objects.Object2IntMap;

import java.lang.ref.WeakReference;

/**
 * Iris builds a new rendering pipeline on every dimension change and, on its first frame, maps every block state of every
 * mod to the shader pack's block ids (BlockMaterialMapping.createBlockStateIdMap): ~0.8 s on the render thread with this
 * many blocks. The inputs are the id tables of the loaded shader pack; while that pack (same objects) stays loaded the
 * answer cannot change, so it is computed once and copied. A shader reload or a pack change parses new tables: computed again.
 */
public final class IrisCompat {
    private static WeakReference<Object> blocks = new WeakReference<>(null), tags = new WeakReference<>(null);
    private static Object2IntMap<?> cached;
    static int hits, misses;
    static volatile boolean used;

    private IrisCompat() {
    }

    /** null = compute normally */
    @SuppressWarnings({"unchecked", "rawtypes"})
    public static synchronized Object2IntMap cachedIds(Object blockTable, Object tagTable) {
        if (!SmoothConfig.irisBlockIdCache) {
            return null;
        }
        used = true;
        if (cached != null && blocks.get() == blockTable && tags.get() == tagTable) {
            hits++;
            Object2IntLinkedOpenHashMap copy = new Object2IntLinkedOpenHashMap(cached);
            copy.defaultReturnValue(cached.defaultReturnValue());
            return copy;
        }
        misses++;
        return null;
    }

    @SuppressWarnings({"unchecked", "rawtypes"})
    public static synchronized void store(Object blockTable, Object tagTable, Object2IntMap result) {
        if (!SmoothConfig.irisBlockIdCache || result == null) {
            return;
        }
        blocks = new WeakReference<>(blockTable);
        tags = new WeakReference<>(tagTable);
        Object2IntLinkedOpenHashMap copy = new Object2IntLinkedOpenHashMap(result);
        copy.defaultReturnValue(result.defaultReturnValue());
        cached = copy;
    }
}
