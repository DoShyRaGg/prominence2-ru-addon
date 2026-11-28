package prominence.smooth;

import com.sun.management.GarbageCollectionNotificationInfo;
import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.class_310;
import net.minecraft.class_442;
import net.minecraft.class_638;
import net.minecraft.class_746;

import javax.management.NotificationEmitter;
import javax.management.openmbean.CompositeData;
import java.io.BufferedWriter;
import java.lang.management.GarbageCollectorMXBean;
import java.lang.management.ManagementFactory;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardCopyOption;
import java.nio.file.StandardOpenOption;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.concurrent.locks.LockSupport;

/**
 * "Black box" for stutter. A watchdog thread notices a frame (or server tick) that is running long, samples the stack of
 * the thread that is stuck, and writes one entry per freeze to logs/prominence_freezes.log: how long, where in the world,
 * what code, which GC activity overlapped. A summary by cause is appended on exit. Costs nothing while frames are short
 * (one volatile write per frame, a 10 ms poll on its own thread).
 * Intermediary: class_310 MinecraftClient (field_1687 world, field_1724 player, method_1493 isPaused, method_1569 isWindowFocused).
 */
public final class FreezeRecorder {
    private static final DateTimeFormatter TIME = DateTimeFormatter.ofPattern("HH:mm:ss");
    private static final int MAX_SAMPLES = 60, MAX_ENTRIES = 4000;

    private static volatile long frameStart;
    private static volatile Thread renderThread;
    private static volatile long tickStart, tickEnd;
    private static volatile Thread serverThread;
    private static volatile boolean frameHook, tickHook;

    private static BufferedWriter out;
    private static int entries;
    private static long worldSince;
    private static final Map<String, long[]> byCause = new HashMap<>();   // signature -> {count, total ms, max ms}
    private static final Map<String, long[]> byReload = new LinkedHashMap<>();
    private static final ArrayDeque<Object[]> gcEvents = new ArrayDeque<>(); // {nanoTime, name, cause, durationMs}
    private static long framesOver, framesOverMs, ticksOver, ticksOverMs;

    private FreezeRecorder() {
    }

    // ------------------------------------------------------------------ hooks (called from mixins)

    public static void frameStart() {
        if (renderThread == null) {
            renderThread = Thread.currentThread();
        }
        frameHook = true;
        long now = System.nanoTime();
        CatchUp.frame(now, frameStart);
        GpuMemory.poll(now);
        frameStart = now;
    }

    public static void serverTickStart() {
        serverThread = Thread.currentThread();
        tickHook = true;
        tickStart = System.nanoTime();
    }

    public static void serverTickEnd() {
        tickEnd = System.nanoTime();
    }

    /** WorldRenderer.reload(): every chunk is re-meshed. Logged with its caller; the long frame it causes is recorded as a FRAME entry. */
    public static void reload() {
        ViewportGuard.invalidate();
        StackTraceElement[] st = new Throwable().getStackTrace();
        StringBuilder sb = new StringBuilder();
        String first = "?";
        int shown = 0;
        for (int i = 2; i < st.length && shown < 5; i++) { // skip this method and the mixin handler
            String c = st[i].getClassName();
            if (c.startsWith("prominence.smooth") || c.startsWith("java.") || c.startsWith("jdk.") || c.equals("net.minecraft.class_761")) {
                continue;
            }
            if (shown == 0) {
                first = shortFrame(st[i]);
            }
            sb.append(shown++ == 0 ? "" : " <- ").append(frame(st[i]));
        }
        synchronized (FreezeRecorder.class) {
            byReload.computeIfAbsent(first, k -> new long[1])[0]++;
        }
        write("[" + now() + "] RELOAD of the world renderer (all chunks re-meshed) by " + sb + "\n");
    }

    /** a one-line note from the fixes (season change handled, priorities set, ...) */
    public static void note(String text) {
        write("[" + now() + "] " + text + "\n");
    }

    // ------------------------------------------------------------------ watchdog

    static void start() {
        if (!SmoothConfig.freezeRecorder && !SmoothConfig.threadPriorities) {
            return;
        }
        if (SmoothConfig.freezeRecorder) {
            open();
            listenToGc();
            if (SmoothConfig.jfr) {
                JfrWatch.start();
            }
            Runtime.getRuntime().addShutdownHook(new Thread(FreezeRecorder::summary, "Prominence smooth summary"));
        }
        Thread t = new Thread(FreezeRecorder::run, "Prominence smooth watchdog");
        t.setDaemon(true);
        t.setPriority(Thread.MAX_PRIORITY);
        t.start();
    }

    private static final class Freeze {
        final long start;
        final boolean frame;
        long lastSample;
        Thread thread;
        long cpu0 = -1, wall0, maxWait; // the stuck thread's CPU time when the freeze was noticed; longest Thread.getStackTrace wait
        final List<StackTraceElement[]> samples = new ArrayList<>();
        // 1.4.9: the thread the render thread waits for (sound engine, Xaero map runner), sampled alongside it
        Thread helper;
        String helperLabel;
        long helperCpu0 = -1, helperWall0;
        final List<StackTraceElement[]> helperSamples = new ArrayList<>();

        Freeze(long start, boolean frame) {
            this.start = start;
            this.frame = frame;
        }
    }

    private static void run() {
        final long frameNs = SmoothConfig.frameThresholdMs * 1_000_000L, tickNs = SmoothConfig.serverTickThresholdMs * 1_000_000L;
        Freeze frame = null, tick = null;
        final long started = System.nanoTime();
        long lastTune = 0, lastHookReport = 0, lastMemReport = started, idleSince = 0;
        boolean idleNoted = false;
        boolean hooksReported = false, mixinsChecked = false, menuSeen = false;
        while (true) {
            long parked = System.nanoTime();
            LockSupport.parkNanos(10_000_000L);
            try {
                long now = System.nanoTime();
                if (now - parked > 60_000_000L) {
                    // a max-priority thread that only sleeps woke up late: the whole process (JVM pause, OS) or every CPU was held up
                    watchdogLate.addLast(new long[]{parked + 10_000_000L, now});
                    while (watchdogLate.size() > 200) {
                        watchdogLate.removeFirst();
                    }
                    watchdogStalls++;
                    watchdogStallMs += (now - parked) / 1_000_000L - 10;
                }
                if (now - lastTune > 5_000_000_000L) {
                    lastTune = now;
                    if (SmoothConfig.threadPriorities) {
                        ThreadTuner.tune();
                    }
                    if (SmoothConfig.freezeRecorder) {
                        String p = Power.changed();
                        if (p != null) {
                            note(p);
                        }
                    }
                }
                if (!menuSeen && menuUp()) {
                    menuSeen = true;
                    ClassWarmup.menuReached();
                    String ws = WorkingSet.apply();
                    if (ws != null && SmoothConfig.freezeRecorder) {
                        note(ws);
                    }
                }
                if (!SmoothConfig.freezeRecorder) {
                    continue;
                }
                if (!mixinsChecked && now - started > 20_000_000_000L) {
                    mixinsChecked = true;
                    note(MixinCheck.report());
                }
                boolean inWorld = inWorld();
                if (!inWorld) {
                    worldSince = 0;
                } else if (worldSince == 0) {
                    worldSince = now;
                }
                if (inWorld && !hooksReported && now - worldSince > 30_000_000_000L && now - lastHookReport > 30_000_000_000L) {
                    lastHookReport = now;
                    hooksReported = true;
                    note("hooks: frame=" + frameHook + " serverTick=" + tickHook + " seasonReload=" + SmoothHooks.seasonHookSeen
                            + " pauseSave=" + SmoothHooks.pauseHookSeen + " ambientRebuild=" + SmoothHooks.ambientHookSeen
                            + " idListCache=" + IdListCache.used + " ftbMinimap=" + FtbCompat.used + " asyncSavedData=" + SavedDataWriter.used
                            + " particleRain=" + ParticleRainCompat.used + " irisIds=" + IrisCompat.used + " catchUp=" + CatchUp.used + " precipCache=" + PrecipitationCache.used + " rainAt=" + RainAtCache.used
                            + " jfrSamples=" + JfrWatch.samplesSeen() + GpuMemory.summary());
                }
                // 1.5.1: paused / in the background for minutes, and back: what Windows did to the game's RAM meanwhile
                if (inWorld && WorkingSet.idle()) {
                    if (idleSince == 0) {
                        idleSince = now;
                        idleNoted = false;
                    } else if (!idleNoted && now - idleSince > 180_000_000_000L) {
                        idleNoted = true;
                        note("idle 3 min (paused or in the background): " + memory());
                    }
                } else if (idleSince != 0) {
                    if (inWorld && now - idleSince > 180_000_000_000L) {
                        note("back after " + (now - idleSince) / 60_000_000_000L + " min idle: " + memory());
                        lastMemReport = now;
                    }
                    idleSince = 0;
                }
                if (inWorld && now - lastMemReport > 300_000_000_000L) {
                    lastMemReport = now;
                    note(memory());
                    ClassWarmup.save(); // also kept if the game is killed
                }
                // --- frames
                long fs = frameStart;
                if (frame != null && fs != frame.start) {
                    finish(frame, fs);
                    frame = null;
                }
                if (frame == null && inWorld && fs != 0 && now - fs > frameNs && eligible()) {
                    frame = new Freeze(fs, true);
                    watch(frame, renderThread, now);
                }
                if (frame != null && now - frame.lastSample >= 20_000_000L) {
                    sample(frame, renderThread, now);
                }
                // --- server ticks
                long ts = tickStart, te = tickEnd;
                if (tick != null && (ts != tick.start || te > tick.start)) {
                    finish(tick, te > tick.start ? te : now);
                    tick = null;
                }
                if (tick == null && ts != 0 && te < ts && now - ts > tickNs) {
                    tick = new Freeze(ts, false);
                    watch(tick, serverThread, now);
                }
                if (tick != null && now - tick.lastSample >= 50_000_000L) {
                    sample(tick, serverThread, now);
                }
            } catch (Throwable t) {
                // diagnostics must never hurt the game
            }
        }
    }

    /** resources loaded (no reload overlay) and the title screen or a world is up. Intermediary: method_18506 getOverlay, class_442 TitleScreen */
    private static boolean menuUp() {
        class_310 mc = class_310.method_1551();
        return mc != null && mc.method_18506() == null && (mc.field_1755 instanceof class_442 || inWorld());
    }

    private static boolean inWorld() {
        class_310 mc = class_310.method_1551();
        return mc != null && mc.field_1687 != null && mc.field_1724 != null;
    }

    /** only frames the player actually sees: not paused, window focused (Dynamic FPS throttles an unfocused window on purpose) */
    private static boolean eligible() {
        class_310 mc = class_310.method_1551();
        return !mc.method_1493() && mc.method_1569();
    }

    private static final java.lang.management.ThreadMXBean THREADS = ManagementFactory.getThreadMXBean();
    private static final ArrayDeque<long[]> watchdogLate = new ArrayDeque<>(); // {expected wake-up ns, actual ns}; watchdog thread only
    private static long watchdogStalls, watchdogStallMs;

    private static void watch(Freeze f, Thread thread, long now) {
        f.thread = thread;
        f.wall0 = now;
        f.cpu0 = cpuNs(thread);
    }

    /** CPU time (user + kernel) the thread has used; -1 if unknown */
    private static long cpuNs(Thread t) {
        try {
            return t == null ? -1 : THREADS.getThreadCpuTime(t.getId());
        } catch (Throwable e) {
            return -1;
        }
    }

    /**
     * How the stuck thread spent the freeze. CPU near 100% = it was computing (trust the stack); near 0% = it waited (lock,
     * GPU, I/O, page faults, descheduled). A long stack-sample wait means it could not reach a safepoint poll (busy inside
     * the JVM, or not running at all), so the sampled location is only where it was when it got going again.
     */
    private static String stuckThread(Freeze f, long end) {
        StringBuilder sb = new StringBuilder("    thread:");
        long wall = System.nanoTime() - f.wall0, cpu = cpuNs(f.thread);
        if (f.cpu0 >= 0 && cpu >= 0 && wall > 20_000_000L) {
            sb.append(" cpu ").append(Math.min(100, (cpu - f.cpu0) * 100 / wall)).append("% while stuck,");
        }
        sb.append(" longest stack sample wait ").append(f.maxWait / 1_000_000L).append(" ms");
        long late = 0;
        for (long[] w : watchdogLate) {
            long a = Math.max(w[0], f.start), b = Math.min(w[1], end);
            if (b > a) {
                late += b - a;
            }
        }
        if (late > 0) {
            sb.append(", watchdog itself stalled ").append(late / 1_000_000L).append(" ms (whole process or all CPUs held up)");
        }
        return sb.append('\n').toString();
    }

    private static void sample(Freeze f, Thread thread, long now) {
        f.lastSample = now;
        if (thread != null && f.samples.size() < MAX_SAMPLES) {
            long t0 = System.nanoTime();
            StackTraceElement[] st = thread.getStackTrace();
            f.maxWait = Math.max(f.maxWait, System.nanoTime() - t0);
            if (st.length > 0) {
                f.samples.add(st);
                if (f.frame) {
                    helperSample(f, st);
                }
            }
        }
    }

    /**
     * Render-thread waits on another thread: {label, class and method of the waiting frame, how to find that thread
     * ("name:" exact thread name, "stack:" a class on its stack)}. 2026-11-23 session: SoundSystem.play joins
     * createSource on the sound executor (26 s, up to 3.9 s) and Xaero changeWorld spins until the map runner's loading
     * pass ends (27 s, 2-3 s per dimension change); the render-thread stack alone cannot say what the other thread did.
     */
    private static final String[][] WAITS = {
            {"sound thread", "net.minecraft.class_1140", "method_4854", "name:Sound engine"},
            {"xaero map thread", "xaero.map.MapProcessor", "waitForLoadingToFinish", "stack:xaero.map.MapRunner"},
    };
    private static final Map<String, java.lang.ref.WeakReference<Thread>> helpers = new HashMap<>(); // watchdog thread only

    private static void helperSample(Freeze f, StackTraceElement[] st) {
        String[] w = null;
        for (int i = 0; i < Math.min(st.length, 14) && w == null; i++) {
            for (String[] c : WAITS) {
                if (st[i].getMethodName().equals(c[2]) && st[i].getClassName().equals(c[1])) {
                    w = c;
                    break;
                }
            }
        }
        if (w == null) {
            return;
        }
        if (f.helper == null) {
            Thread t = helperThread(w);
            if (t == null) {
                return;
            }
            f.helper = t;
            f.helperLabel = w[0];
            f.helperCpu0 = cpuNs(t);
            f.helperWall0 = System.nanoTime();
        } else if (!w[0].equals(f.helperLabel)) {
            return;
        }
        if (f.helperSamples.size() < MAX_SAMPLES) {
            StackTraceElement[] h = f.helper.getStackTrace();
            if (h.length > 0) {
                f.helperSamples.add(h);
            }
        }
    }

    /** the waited-for thread, found once and cached (the stack search runs only on the first freeze of that kind) */
    private static Thread helperThread(String[] w) {
        java.lang.ref.WeakReference<Thread> ref = helpers.get(w[0]);
        Thread t = ref == null ? null : ref.get();
        if (t != null && t.isAlive()) {
            return t;
        }
        t = null;
        ThreadGroup g = Thread.currentThread().getThreadGroup();
        while (g.getParent() != null) {
            g = g.getParent();
        }
        Thread[] all = new Thread[g.activeCount() + 64];
        int n = g.enumerate(all, true);
        for (int i = 0; i < n && t == null; i++) {
            Thread c = all[i];
            if (c == null || c == renderThread || c == Thread.currentThread()) {
                continue;
            }
            if (w[3].startsWith("name:")) {
                if (c.getName().equals(w[3].substring(5))) {
                    t = c;
                }
            } else {
                String cls = w[3].substring(6);
                for (StackTraceElement e : c.getStackTrace()) {
                    if (e.getClassName().equals(cls)) {
                        t = c;
                        break;
                    }
                }
            }
        }
        if (t != null) {
            helpers.put(w[0], new java.lang.ref.WeakReference<>(t));
        }
        return t;
    }

    /** samples grouped by their top six frames, biggest group first */
    private static List<List<StackTraceElement[]>> groups(List<StackTraceElement[]> samples) {
        Map<String, List<StackTraceElement[]>> groups = new LinkedHashMap<>();
        for (StackTraceElement[] st : samples) {
            StringBuilder key = new StringBuilder();
            for (int i = 0; i < Math.min(6, st.length); i++) {
                key.append(st[i].getClassName()).append('.').append(st[i].getMethodName()).append(';');
            }
            groups.computeIfAbsent(key.toString(), k -> new ArrayList<>()).add(st);
        }
        List<List<StackTraceElement[]>> sorted = new ArrayList<>(groups.values());
        sorted.sort(Comparator.comparingInt((List<StackTraceElement[]> l) -> l.size()).reversed());
        return sorted;
    }

    /** what the waited-for thread was doing while the render thread waited; also counted in the exit summary */
    private static String helperReport(Freeze f, long ms) {
        List<List<StackTraceElement[]>> sorted = groups(f.helperSamples);
        StackTraceElement[] main = sorted.get(0).get(0);
        String cause = signature(main);
        StringBuilder sb = new StringBuilder("    ").append(f.helperLabel).append(" '").append(f.helper.getName()).append("'");
        long wall = System.nanoTime() - f.helperWall0, cpu = cpuNs(f.helper);
        if (f.helperCpu0 >= 0 && cpu >= 0 && wall > 20_000_000L) {
            sb.append(" cpu ").append(Math.min(100, (cpu - f.helperCpu0) * 100 / wall)).append("%");
        }
        sb.append(" while the render thread waited, busy with: ").append(cause).append("   (").append(sorted.get(0).size())
                .append(" of ").append(f.helperSamples.size()).append(" samples)\n");
        for (int i = 0; i < Math.min(16, main.length); i++) {
            sb.append("      ").append(frame(main[i])).append('\n');
        }
        if (sorted.size() > 1) {
            StackTraceElement[] second = sorted.get(1).get(0);
            sb.append("    ").append(f.helperLabel).append(" also (").append(sorted.get(1).size()).append(" samples): ")
                    .append(signature(second)).append('\n');
            for (int i = 0; i < Math.min(8, second.length); i++) {
                sb.append("      ").append(frame(second[i])).append('\n');
            }
        }
        synchronized (FreezeRecorder.class) {
            long[] a = byCause.computeIfAbsent("waited " + f.helperLabel + ": " + cause, k -> new long[3]);
            a[0]++;
            a[1] += ms;
            a[2] = Math.max(a[2], ms);
        }
        return sb.toString();
    }

    private static void finish(Freeze f, long end) {
        long ms = (end - f.start) / 1_000_000;
        if (ms <= 0 || f.samples.isEmpty()) {
            return;
        }
        // group samples by their top frames; the biggest group is what the thread was stuck in
        List<List<StackTraceElement[]>> sorted = groups(f.samples);
        StackTraceElement[] main = sorted.get(0).get(0);
        String cause = signature(main);

        StringBuilder sb = new StringBuilder();
        String at = now();
        sb.append('[').append(at).append("] ").append(f.frame ? "FRAME " : "SERVER TICK ").append(ms).append(" ms").append(where());
        if (f.frame) {
            sb.append(CatchUp.ticksOf(f.start)).append(GpuMemory.forFrame());
        }
        sb.append('\n');
        long nowNs = System.nanoTime(), nowMs = System.currentTimeMillis();
        JfrWatch.longEntry(f.frame, nowMs - (nowNs - f.start) / 1_000_000L, nowMs - (nowNs - end) / 1_000_000L, at, ms);
        sb.append("    cause: ").append(cause).append("   (").append(sorted.get(0).size()).append(" of ").append(f.samples.size()).append(" samples)\n");
        for (int i = 0; i < Math.min(16, main.length); i++) {
            sb.append("      ").append(frame(main[i])).append('\n');
        }
        if (sorted.size() > 1) {
            StackTraceElement[] second = sorted.get(1).get(0);
            sb.append("    also (").append(sorted.get(1).size()).append(" samples): ").append(signature(second)).append('\n');
            for (int i = 0; i < Math.min(6, second.length); i++) {
                sb.append("      ").append(frame(second[i])).append('\n');
            }
        }
        sb.append(stuckThread(f, end));
        if (!f.helperSamples.isEmpty()) {
            sb.append(helperReport(f, ms));
        }
        String gc = gcDuring(f.start, end);
        if (!gc.isEmpty()) {
            sb.append("    gc: ").append(gc).append('\n');
        }
        synchronized (FreezeRecorder.class) {
            long[] a = byCause.computeIfAbsent((f.frame ? "frame  " : "server ") + cause, k -> new long[3]);
            a[0]++;
            a[1] += ms;
            a[2] = Math.max(a[2], ms);
            if (f.frame) {
                framesOver++;
                framesOverMs += ms;
            } else {
                ticksOver++;
                ticksOverMs += ms;
            }
        }
        write(sb.toString());
    }

    /** first frame that is game or mod code (not JDK, LWJGL or collection internals), plus its caller */
    private static String signature(StackTraceElement[] st) {
        for (int i = 0; i < st.length; i++) {
            String c = st[i].getClassName();
            if (c.startsWith("java.") || c.startsWith("jdk.") || c.startsWith("sun.") || c.startsWith("org.lwjgl.") || c.startsWith("it.unimi.")
                    || c.startsWith("com.google.") || c.startsWith("org.joml.") || c.startsWith("com.mojang.blaze3d.") || c.startsWith("com.sun.")) {
                continue;
            }
            String s = (i > 0 ? shortFrame(st[0]) + " in " : "") + shortFrame(st[i]);
            return i + 1 < st.length ? s + " <- " + shortFrame(st[i + 1]) : s;
        }
        return st.length > 0 ? shortFrame(st[0]) : "?";
    }

    private static String shortFrame(StackTraceElement e) {
        String c = e.getClassName();
        int dot = c.lastIndexOf('.');
        return (dot > 0 && !c.startsWith("net.minecraft.class_") ? c.substring(dot + 1) : c.replace("net.minecraft.", "")) + "." + e.getMethodName();
    }

    private static String frame(StackTraceElement e) {
        return e.getClassName() + "." + e.getMethodName() + (e.getLineNumber() > 0 ? ":" + e.getLineNumber() : "");
    }

    private static String where() {
        try {
            class_310 mc = class_310.method_1551();
            class_638 w = mc.field_1687;
            class_746 p = mc.field_1724;
            if (w == null || p == null) {
                return "";
            }
            long sec = worldSince == 0 ? 0 : (System.nanoTime() - worldSince) / 1_000_000_000L;
            return " | " + w.method_27983().method_29177() + " " + (int) p.method_23317() + " " + (int) p.method_23318() + " " + (int) p.method_23321()
                    + " | " + sec + " s in world" + (mc.field_1755 != null ? " | screen " + mc.field_1755.getClass().getSimpleName() : "");
        } catch (Throwable t) {
            return "";
        }
    }

    // ------------------------------------------------------------------ GC

    private static void listenToGc() {
        try {
            for (GarbageCollectorMXBean bean : ManagementFactory.getGarbageCollectorMXBeans()) {
                if (bean instanceof NotificationEmitter emitter) {
                    emitter.addNotificationListener((n, handback) -> {
                        if (!GarbageCollectionNotificationInfo.GARBAGE_COLLECTION_NOTIFICATION.equals(n.getType())) {
                            return;
                        }
                        GarbageCollectionNotificationInfo info = GarbageCollectionNotificationInfo.from((CompositeData) n.getUserData());
                        synchronized (gcEvents) {
                            long used = 0;
                            for (java.lang.management.MemoryUsage u : info.getGcInfo().getMemoryUsageAfterGc().values()) {
                                used += u.getUsed();
                            }
                            gcEvents.addLast(new Object[]{System.nanoTime(), info.getGcName(), info.getGcCause(), info.getGcInfo().getDuration(), used >> 20});
                            while (gcEvents.size() > 400) {
                                gcEvents.removeFirst();
                            }
                        }
                    }, null, null);
                }
            }
        } catch (Throwable t) {
            note("GC notifications unavailable: " + t);
        }
    }

    /** heap, and the machine's free RAM and the game's commit (a system short of RAM pages and stutters everywhere) */
    private static String memory() {
        Runtime rt = Runtime.getRuntime();
        String s = "mem: heap used " + ((rt.totalMemory() - rt.freeMemory()) >> 20) + " MB of " + (rt.maxMemory() >> 20) + " MB";
        try {
            if (ManagementFactory.getOperatingSystemMXBean() instanceof com.sun.management.OperatingSystemMXBean os) {
                s += " | system RAM free " + (os.getFreeMemorySize() >> 20) + " MB of " + (os.getTotalMemorySize() >> 20)
                        + " MB | game commit " + (os.getCommittedVirtualMemorySize() >> 20) + " MB";
                double game = os.getProcessCpuLoad(), sys = os.getCpuLoad(); // -1 where Windows performance counters are unavailable
                if (game >= 0 && sys >= 0) {
                    s += " | game cpu " + Math.round(game * 100) + "% system cpu " + Math.round(sys * 100) + "%";
                }
            }
        } catch (Throwable ignored) {
        }
        try { // JIT code: a drop over an idle stretch = cold compiled code unloaded (JDK 20+ code cache aging), re-compiled after
            long used = 0, max = 0;
            for (java.lang.management.MemoryPoolMXBean pool : ManagementFactory.getMemoryPoolMXBeans()) {
                if (pool.getName().startsWith("CodeHeap") || pool.getName().equals("CodeCache")) {
                    used += pool.getUsage().getUsed();
                    max += Math.max(0, pool.getUsage().getMax());
                }
            }
            if (max > 0) {
                s += " | JIT code " + (used >> 20) + " of " + (max >> 20) + " MB";
            }
        } catch (Throwable ignored) {
        }
        String p = Power.describe();
        return s + WorkingSet.describe() + GpuMemory.summary() + (p.isEmpty() ? "" : " | " + p);
    }

    /** GC work that ended during the freeze (or within 1 s after it: a cycle that was running at the time) */
    private static String gcDuring(long start, long end) {
        StringBuilder sb = new StringBuilder();
        synchronized (gcEvents) {
            for (Object[] e : gcEvents) {
                long at = (Long) e[0];
                if (at >= start && at <= end + 1_000_000_000L) {
                    sb.append(sb.length() == 0 ? "" : "; ").append(e[1]).append(' ').append(e[3]).append(" ms (").append(e[2]).append(')');
                    if (String.valueOf(e[1]).contains("Cycles")) {
                        sb.append(" heap after ").append(e[4]).append(" MB");
                    }
                }
            }
        }
        return sb.toString();
    }

    // ------------------------------------------------------------------ file

    private static void open() {
        try {
            Path dir = FabricLoader.getInstance().getGameDir().resolve("logs");
            Files.createDirectories(dir);
            Path file = dir.resolve("prominence_freezes.log");
            if (Files.exists(file) && Files.size(file) > 4_000_000L) {
                Files.move(file, dir.resolve("prominence_freezes.old.log"), StandardCopyOption.REPLACE_EXISTING);
            }
            out = Files.newBufferedWriter(file, StandardCharsets.UTF_8, StandardOpenOption.CREATE, StandardOpenOption.APPEND);
            Runtime rt = Runtime.getRuntime();
            StringBuilder gc = new StringBuilder();
            for (GarbageCollectorMXBean b : ManagementFactory.getGarbageCollectorMXBeans()) {
                gc.append(gc.length() == 0 ? "" : ", ").append(b.getName());
            }
            write("\n===== session " + LocalDateTime.now().format(DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm:ss")) + " | frames over "
                    + SmoothConfig.frameThresholdMs + " ms, server ticks over " + SmoothConfig.serverTickThresholdMs + " ms | cpus " + rt.availableProcessors()
                    + ", heap " + rt.maxMemory() / (1024 * 1024) + " MB, java " + System.getProperty("java.version") + ", gc: " + gc + " =====\n");
            String p = Power.describe();
            if (!p.isEmpty()) {
                write("[" + now() + "] " + p + "\n");
            }
        } catch (Exception e) {
            System.err.println("[prominence_smooth] cannot open the freeze log: " + e);
        }
    }

    static synchronized void write(String text) {
        if (out == null || entries > MAX_ENTRIES) {
            return;
        }
        try {
            entries++;
            out.write(text);
            out.flush();
        } catch (Exception ignored) {
        }
    }

    private static String now() {
        return LocalDateTime.now().format(TIME);
    }

    private static synchronized void summary() {
        ClassWarmup.save();
        if (out == null) {
            return;
        }
        try {
            StringBuilder sb = new StringBuilder();
            sb.append("----- summary: ").append(framesOver).append(" long frames (").append(framesOverMs).append(" ms), ")
                    .append(ticksOver).append(" long server ticks (").append(ticksOverMs).append(" ms) -----\n");
            List<Map.Entry<String, long[]>> list = new ArrayList<>(byCause.entrySet());
            list.sort((a, b) -> Long.compare(b.getValue()[1], a.getValue()[1]));
            for (int i = 0; i < Math.min(25, list.size()); i++) {
                long[] a = list.get(i).getValue();
                sb.append(String.format("  %6d ms total, %4d times, max %5d ms  %s%n", a[1], a[0], a[2], list.get(i).getKey()));
            }
            for (Map.Entry<String, long[]> e : byReload.entrySet()) {
                sb.append(String.format("  renderer reload x%d by %s%n", e.getValue()[0], e.getKey()));
            }
            sb.append("  fixes: loading-screen saves skipped ").append(SmoothHooks.loadingScreenSavesSkipped)
                    .append(", Block Swap chunks skipped/scanned ").append(BlockswapCompat.skipped).append('/').append(BlockswapCompat.scanned)
                    .append(", saved data: ").append(SavedDataWriter.stats()).append(", season colours answered without seasons ~").append(SeasonColorFast.fastCalls)
                    .append(", seasonal colours memoised ~").append(SeasonColorFast.memoHits.sum()).append(" of ").append(SeasonColorFast.memoHits.sum() + SeasonColorFast.memoMisses)
                    .append(", Particle Rain biome lookups saved ~").append(ParticleRainCompat.hits).append(" of ").append(ParticleRainCompat.calls)
                    .append(", Iris block id table reused ").append(IrisCompat.hits).append("x (built ").append(IrisCompat.misses).append("x), ")
                    .append("catch-up ambient particle ticks skipped ").append(CatchUp.skipped).append(", ")
                    .append("Particle Rain precipitation answers reused ").append(PrecipitationCache.hits).append(" of ").append(PrecipitationCache.calls).append(", ")
                    .append(RainAtCache.stats()).append(", ")
                    .append("full-window viewports clamped to the scaled world target ").append(ViewportGuard.clamped).append(", viewports restored after a framebuffer clear ").append(ViewportGuard.clearRestores).append(", Xaero block colours from the atlas ").append(XaeroColours.fromAtlas).append(" (read from file ").append(XaeroColours.fallback).append("), ")
                    .append("watchdog stalls ").append(watchdogStalls).append(" (").append(watchdogStallMs).append(" ms), ")
                    .append(ClassWarmup.stats()).append('\n');
            entries = 0;
            out.write(sb.toString());
            out.flush();
        } catch (Throwable ignored) {
        }
    }
}
