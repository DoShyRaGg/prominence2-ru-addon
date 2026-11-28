package prominence.smooth;

import java.util.HashSet;
import java.util.Locale;
import java.util.Set;

/**
 * Dimensions where Distant Horizons must not generate chunks in the background (SmoothConfig.dhNoWorldGenDimensions).
 * The overworld is pregenerated with Chunky; the nether was not, so with generatorPlan CHUNKS_ONLY and radius 192
 * DH kept generating real nether chunks (structures included) on 4 threads for as long as the player stayed there.
 */
public final class DhWorldGenFilter {
    private static Set<String> dims;
    public static volatile boolean used;

    private DhWorldGenFilter() {
    }

    public static boolean blocked(String dimension) {
        used = true;
        if (dims == null) {
            Set<String> s = new HashSet<>();
            for (String d : SmoothConfig.dhNoWorldGenDimensions.split(",")) {
                d = d.trim().toLowerCase(Locale.ROOT);
                if (!d.isEmpty()) {
                    s.add(d);
                }
            }
            dims = s;
        }
        boolean b = dims.contains(dimension.toLowerCase(Locale.ROOT));
        if (b) {
            FreezeRecorder.note("Distant Horizons: background world generation off in " + dimension
                    + " (LODs of loaded chunks and the existing database still render)");
        }
        return b;
    }
}
