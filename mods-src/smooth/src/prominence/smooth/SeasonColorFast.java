package prominence.smooth;

import net.minecraft.class_1937;
import net.minecraft.class_1959;
import net.minecraft.class_310;
import net.minecraft.class_5321;
import net.minecraft.class_638;

/**
 * Serene Seasons replaces the grass and foliage colour resolvers. Every call (Sodium meshing, Xaero's map: 9 blend
 * samples per map pixel, falling-leaf particles) looks the biome up in the registry, fetches the season state, checks
 * biome tags and then asks SeasonsConfig.isDimensionWhitelisted, which builds dimension.location().toString() for every
 * whitelisted entry. In a dimension without seasons (Mine Cells, Nether, End, Ad Astra, ...) all of that ends in
 * "return the original colour": a 2-minute spark profile in Mine Cells had 25% of the Render thread in resolveColors,
 * freezes up to 3 s while Xaero's map re-tinted Mine Cells leaves. Here the per-dimension answer is cached and such a
 * dimension gets the original colour at once (same result: no mod registers Serene Seasons colour overrides, and
 * the mixin checks that the override list is still empty).
 */
public final class SeasonColorFast {
    private record Cached(class_5321<class_1937> dimension, boolean noSeasons) {
    }

    private static volatile Cached cached;
    static long fastCalls; // approximate (unsynchronised), statistics only

    private SeasonColorFast() {
    }

    public static boolean noSeasonsHere() {
        if (!SmoothConfig.seasonColorFastPath) {
            return false;
        }
        class_638 world = class_310.method_1551().field_1687;
        if (world == null) {
            return false; // the original handles it
        }
        class_5321<class_1937> dim = world.method_27983();
        Cached c = cached;
        if (c == null || c.dimension != dim) {
            boolean no;
            try {
                // once per dimension change; reflection keeps Serene Seasons' config library off the compile classpath
                Object seasons = Class.forName("sereneseasons.init.ModConfig").getField("seasons").get(null);
                no = !(Boolean) seasons.getClass().getMethod("isDimensionWhitelisted", class_5321.class).invoke(seasons, dim);
            } catch (Throwable t) {
                no = false;
            }
            c = new Cached(dim, no);
            cached = c;
        }
        if (c.noSeasons) {
            fastCalls++;
        }
        return c.noSeasons;
    }

    // ---- memo for dimensions WITH seasons (v1.4.7) ----
    // resolveColors' answer depends only on (biome, grass/foliage, original colour, sub-season or tropical season,
    // dimension, config): no position. Xaero's map asks it 9 blend samples x 2 per map pixel; after a long teleport
    // into new land (2026-11-21, Stony Peaks) that was 398 frames up to 2.3 s, 111 s in 4 minutes. The memo is a
    // lock-free table of immutable entries: a race only costs a miss. Entries from an older season/world stamp miss.
    private static final class Memo {
        final class_1959 biome;
        final int type, colour, stamp, result;

        Memo(class_1959 biome, int type, int colour, int stamp, int result) {
            this.biome = biome;
            this.type = type;
            this.colour = colour;
            this.stamp = stamp;
            this.result = result;
        }
    }

    private static final int MEMO_MASK = 4095;
    private static final Memo[] MEMO = new Memo[MEMO_MASK + 1];
    private static volatile int stamp;
    private static volatile long nextCheck;
    private static Object lastWorld, lastSub, lastTrop;
    static final java.util.concurrent.atomic.LongAdder memoHits = new java.util.concurrent.atomic.LongAdder(); // many threads: no shared hot counter
    static long memoMisses; // rare, approximate

    private static int slot(class_1959 biome, int type, int colour) {
        int h = System.identityHashCode(biome) * 0x9E3779B1 + colour * 31 + type;
        return (h ^ (h >>> 15)) & MEMO_MASK;
    }

    /** current stamp, or -1 when there is no client world (then the caller must not memo) */
    private static int currentStamp() {
        long now = System.nanoTime();
        if (now - nextCheck < 0) {
            return stamp;
        }
        synchronized (MEMO) {
            if (now - nextCheck >= 0) {
                class_638 world = class_310.method_1551().field_1687;
                if (world == null) {
                    return -1;
                }
                Object sub = null, trop = null;
                try {
                    sereneseasons.api.season.ISeasonState s = sereneseasons.api.season.SeasonHelper.getSeasonState(world);
                    sub = s.getSubSeason();
                    trop = s.getTropicalSeason();
                } catch (Throwable t) {
                    return -1;
                }
                if (world != lastWorld || sub != lastSub || trop != lastTrop) {
                    lastWorld = world;
                    lastSub = sub;
                    lastTrop = trop;
                    stamp = stamp + 1 & 0x3fffffff;
                }
                nextCheck = now + 250_000_000L; // season changes are rare; 4 checks a second is plenty
            }
            return stamp;
        }
    }

    /** NO_MEMO: don't memo; any value in int range: the memoised colour; below int range: a miss token for memoPut */
    public static final long NO_MEMO = Long.MIN_VALUE;

    public static long memoGet(class_1959 biome, int type, int colour) {
        if (!SmoothConfig.seasonColorMemo) {
            return NO_MEMO;
        }
        int s = currentStamp();
        if (s < 0) {
            return NO_MEMO;
        }
        Memo m = MEMO[slot(biome, type, colour)];
        if (m != null && m.biome == biome && m.colour == colour && m.type == type && m.stamp == s) {
            memoHits.increment();
            return m.result;
        }
        memoMisses++;
        return NO_MEMO + 1 + s; // below int range: a miss, carrying the stamp
    }

    public static void memoPut(class_1959 biome, int type, int colour, long missToken, int result) {
        int s = (int) (missToken - NO_MEMO - 1);
        MEMO[slot(biome, type, colour)] = new Memo(biome, type, colour, s, result);
    }
}
