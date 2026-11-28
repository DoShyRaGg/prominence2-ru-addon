package prominence.smooth;

import java.util.HashSet;
import java.util.Set;

/**
 * Thread priorities for a CPU with fast and slow cores (hybrid CPUs: performance + efficiency cores). When world generation, LOD building,
 * backups and indexing saturate the CPU, Windows gives time (and the P-cores) to higher-priority threads first, so the
 * frame and the server tick stay on schedule and the background work gets what is left.
 * HotSpot on Windows: Java 9-10 = HIGHEST, 7-8 = ABOVE_NORMAL, 5-6 = NORMAL, 3-4 = BELOW_NORMAL, 1-2 = LOWEST.
 * Sodium's chunk builders, audio and IO stay at normal: the frame or the server waits on them.
 * Since v1.3 only Render/Server are raised (and the hourly backup lowered one step) unless lowerBackgroundThreads is set.
 */
final class ThreadTuner {
    private static final Set<String> reported = new HashSet<>();

    private ThreadTuner() {
    }

    private static int rule(String n) {
        if (n.equals("Render thread")) {
            return 9;
        }
        if (n.equals("Server thread")) {
            return 7;
        }
        if (!SmoothConfig.lowerBackgroundThreads) {
            // v1.3: background threads keep the priority their mod gave them. A starved low-priority thread that is running
            // Java code holds up every JVM-wide pause (GC safepoints, the handshake after a class load) until Windows lets it
            // run again, and the render thread waits with it; raising Render/Server alone keeps them ahead without that.
            return n.startsWith("AB Active Backup") ? 4 : 0;
        }
        if (n.startsWith("AB Active Backup") || n.contains("Just Enough Structures")) {
            return 1; // hourly backup compression, loot index
        }
        if (n.startsWith("DH-") || n.startsWith("EMI")) {
            return 3; // Distant Horizons LOD work, recipe index
        }
        if (n.startsWith("C2ME") || n.startsWith("Worker-Main") || n.startsWith("ForkJoinPool")) {
            return 4; // world generation and general background pools
        }
        return 0;
    }

    static void tune() {
        ThreadGroup g = Thread.currentThread().getThreadGroup();
        while (g.getParent() != null) {
            g = g.getParent();
        }
        Thread[] all = new Thread[g.activeCount() + 64];
        int n = g.enumerate(all, true);
        StringBuilder changed = new StringBuilder();
        for (int i = 0; i < n; i++) {
            Thread t = all[i];
            String name = t.getName();
            int want = rule(name);
            if (want == 0 || t.getPriority() == want) {
                continue;
            }
            try {
                int was = t.getPriority();
                t.setPriority(want);
                String family = name.replaceAll("[0-9]+", "N");
                if (reported.add(family)) {
                    changed.append(changed.length() == 0 ? "" : ", ").append(family).append(' ').append(was).append("->").append(want);
                }
            } catch (Throwable ignored) {
            }
        }
        if (changed.length() > 0) {
            FreezeRecorder.note("thread priorities: " + changed);
        }
    }
}
