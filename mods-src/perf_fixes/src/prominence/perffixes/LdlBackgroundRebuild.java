package prominence.perffixes;

/**
 * Set while LambDynLights asks the world renderer to rebuild chunk sections (render thread only).
 * Sodium promotes every rebuild near the camera to IMPORTANT_REBUILD, and with always_defer_chunk_updates=false those
 * are built synchronously while the frame waits (10.7% of the render thread in the 2026-11-10 blood moon profile).
 * Light-only rebuilds don't need that: they go to the background builder, block edits stay synchronous.
 */
public final class LdlBackgroundRebuild {
    public static int depth;

    private LdlBackgroundRebuild() {
    }
}
