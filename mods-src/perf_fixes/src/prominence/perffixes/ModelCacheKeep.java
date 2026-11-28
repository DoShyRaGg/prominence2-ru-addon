package prominence.perffixes;

import java.lang.reflect.Field;
import java.lang.reflect.Modifier;
import java.util.Collections;
import java.util.IdentityHashMap;
import java.util.Map;
import java.util.Set;

/**
 * ModernFix (dynamic_resources, on in the pack) loads item and block models when they are first drawn and keeps them in
 * Guava caches that drop a model 300 s after it was last drawn (max 10000). Every inventory, chest or EMI page opened
 * after 5 minutes read the models of its items again from the mod jars (inflate + JSON + bake on the render thread):
 * 100-900 ms frames on each opening (2026-11-26 session, InventoryScreen/ChestScreen/RecipeScreen). A model that was
 * loaded once now stays for the session: the access expiry is pushed out of reach and the size cap raised to
 * MAX_MODELS. The caches keep soft values, so the GC can still take models back if the heap runs short.
 * Guava 31.1 LocalCache fields: expireAfterAccessNanos, maxWeight, segments; Segment.maxSegmentWeight (final: set via Unsafe).
 */
public final class ModelCacheKeep {
    private static final long NO_EXPIRY = Long.MAX_VALUE / 4;
    private static final long MAX_MODELS = 40_000;
    private static boolean logged;

    private ModelCacheKeep() {
    }

    public static void keep(Object bakery, Map<?, ?> bakedCache) {
        try {
            Set<Object> done = Collections.newSetFromMap(new IdentityHashMap<>());
            patch(bakedCache, done);
            for (Class<?> c = bakery.getClass(); c != null && c != Object.class; c = c.getSuperclass()) {
                for (Field f : c.getDeclaredFields()) {
                    if (Modifier.isStatic(f.getModifiers()) || f.getType().isPrimitive()) {
                        continue;
                    }
                    if (!f.getType().getName().startsWith("com.google.common.cache.") && !Map.class.isAssignableFrom(f.getType())) {
                        continue;
                    }
                    f.setAccessible(true);
                    patch(f.get(bakery), done);
                }
            }
            if (!logged) {
                logged = true;
                System.out.println("[prominence_perf_fixes] ModernFix model caches kept for the session: " + done.size()
                        + " caches without the 300 s expiry, up to " + MAX_MODELS + " models");
            }
        } catch (Throwable t) {
            if (!logged) {
                logged = true;
                System.out.println("[prominence_perf_fixes] ModernFix model caches left as they are: " + t);
            }
        }
    }

    private static void patch(Object o, Set<Object> done) throws ReflectiveOperationException {
        if (o == null) {
            return;
        }
        Object lc = o;
        Field inner = field(lc.getClass(), "localCache"); // LocalManualCache / LocalLoadingCache -> the LocalCache
        if (inner != null && lc.getClass().getName().startsWith("com.google.common.cache.LocalCache$")) {
            lc = inner.get(lc);
        }
        if (lc == null || !lc.getClass().getName().equals("com.google.common.cache.LocalCache") || !done.add(lc)) {
            return;
        }
        Class<?> k = lc.getClass();
        sun.misc.Unsafe u = unsafe();
        long access = u.objectFieldOffset(k.getDeclaredField("expireAfterAccessNanos"));
        if (u.getLong(lc, access) > 0) {
            u.putLong(lc, access, NO_EXPIRY);
        }
        long weight = u.objectFieldOffset(k.getDeclaredField("maxWeight"));
        long max = u.getLong(lc, weight);
        if (max >= 0 && max < MAX_MODELS) {
            Field sf = k.getDeclaredField("segments");
            sf.setAccessible(true);
            Object[] segments = (Object[]) sf.get(lc);
            u.putLong(lc, weight, MAX_MODELS);
            for (Object s : segments) {
                long seg = u.objectFieldOffset(s.getClass().getDeclaredField("maxSegmentWeight"));
                u.putLong(s, seg, MAX_MODELS / segments.length + 1);
            }
        }
    }

    private static Field field(Class<?> c, String name) {
        for (; c != null && c != Object.class; c = c.getSuperclass()) {
            try {
                Field f = c.getDeclaredField(name);
                f.setAccessible(true);
                return f;
            } catch (ReflectiveOperationException | RuntimeException ignored) {
            }
        }
        return null;
    }

    private static sun.misc.Unsafe unsafe() throws ReflectiveOperationException {
        Field f = sun.misc.Unsafe.class.getDeclaredField("theUnsafe");
        f.setAccessible(true);
        return (sun.misc.Unsafe) f.get(null);
    }
}
