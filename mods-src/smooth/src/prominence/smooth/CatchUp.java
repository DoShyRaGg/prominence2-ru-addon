package prominence.smooth;

/**
 * Client tick catch-up. After a long frame (a loading screen, a dimension change, any freeze) MinecraftClient.render runs
 * up to 10 client ticks in one frame. Every tick spawns ambient block particles for ~1300 random blocks around the player
 * (ClientWorld.doRandomBlockDisplayTicks, hooked by Windy, Subtle Effects, Particle Rain and others), so a catch-up frame
 * does that work ten times, takes long again and makes the next frame catch up too: after arriving in the Overworld
 * frames stayed at 0.3-1.5 s for 10-15 s (measured 2026-11-12).
 * Particles spawned by ticks inside one frame are all drawn together anyway, so on a frame that follows a slow one
 * (over 100 ms) only the first tick spawns them. At normal frame rates (frames under 100 ms) nothing changes.
 * All methods run on the render thread except the volatile reads by the watchdog.
 */
public final class CatchUp {
    private static final long SLOW_NS = 100_000_000L, REPORT_NS = 50_000_000L;
    private static long frameSeq, animatedFrame = -1;
    private static boolean afterSlowFrame;
    private static int ticks;
    /** {start of the frame that just ended, its client tick count}; only set for frames over 50 ms (the ones the watchdog logs) */
    static volatile long[] lastSlowFrame;
    static volatile long skipped;
    static volatile boolean used;

    private CatchUp() {
    }

    /** start of a frame; prevStart = start of the previous frame (0 for the first one) */
    static void frame(long now, long prevStart) {
        if (prevStart != 0 && now - prevStart > REPORT_NS) {
            lastSlowFrame = new long[]{prevStart, ticks};
        }
        ticks = 0;
        frameSeq++;
        afterSlowFrame = prevStart != 0 && now - prevStart > SLOW_NS;
    }

    /** MinecraftClient.tick() */
    public static void tick() {
        ticks++;
    }

    /** ClientWorld.doRandomBlockDisplayTicks: false = this tick's ambient particles are skipped */
    public static boolean animate() {
        used = true;
        if (afterSlowFrame && animatedFrame == frameSeq && SmoothConfig.catchUpParticles) {
            skipped++;
            return false;
        }
        animatedFrame = frameSeq;
        return true;
    }

    /** " | 10 client ticks" for a logged frame that ran more than one tick */
    static String ticksOf(long frameStart) {
        long[] f = lastSlowFrame;
        return f != null && f[0] == frameStart && f[1] > 1 ? " | " + f[1] + " client ticks" : "";
    }
}
