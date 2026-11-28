package prominence.smooth;

import jdk.jfr.consumer.RecordedClass;
import jdk.jfr.consumer.RecordedClassLoader;
import jdk.jfr.consumer.RecordedEvent;
import jdk.jfr.consumer.RecordedFrame;
import jdk.jfr.consumer.RecordedStackTrace;
import jdk.jfr.consumer.RecordedThread;
import jdk.jfr.consumer.RecordingStream;

import java.time.Duration;
import java.time.LocalDateTime;
import java.time.ZoneId;
import java.time.format.DateTimeFormatter;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentLinkedQueue;

/**
 * JVM-level causes of a freeze that a stack sample cannot show: ZGC allocation stalls (a thread waits for memory),
 * GC pauses, long VM operations (safepoints) and the Render/Server thread waiting for a lock. Events arrive about a
 * second late, so they are written as their own "JFR" lines; match them to FRAME/SERVER TICK entries by time.
 */
final class JfrWatch {
    private static final DateTimeFormatter TIME = DateTimeFormatter.ofPattern("HH:mm:ss.SSS");

    private JfrWatch() {
    }

    static void start() {
        try {
            RecordingStream rs = new RecordingStream();
            rs.enable("jdk.ZAllocationStall").withThreshold(Duration.ofMillis(2));
            rs.enable("jdk.GCPhasePause").withThreshold(Duration.ofMillis(5));
            rs.enable("jdk.ExecuteVMOperation").withThreshold(Duration.ofMillis(25));
            rs.enable("jdk.JavaMonitorEnter").withThreshold(Duration.ofMillis(25)).withStackTrace();
            // time for all threads to stop at a GC/VM safepoint: every thread that already stopped (the render thread too) waits for it
            rs.enable("jdk.SafepointStateSynchronization").withThreshold(Duration.ofMillis(20));
            rs.enable("jdk.CodeCacheFull"); // JIT code cache out of room: methods get flushed and recompiled (or the JIT stops)
            // ZGC getting heap memory from Windows (commit, page faults) inside the allocating thread, and giving it back
            rs.enable("jdk.ZPageAllocation").withThreshold(Duration.ofMillis(20)).withoutStackTrace();
            rs.enable("jdk.ZUncommit");
            if (SmoothConfig.classWarmup) {
                rs.enable("jdk.ClassDefine").withoutStackTrace(); // names for the class warm-up list
            }
            if (SmoothConfig.jfrSamples) {
                // JFR's own sampler suspends the thread wherever it is, so unlike Thread.getStackTrace (which waits for a safepoint
                // poll and so pins every sample on the nearest poll, e.g. a mixin handler's return) it shows where the time really goes
                rs.enable("jdk.ExecutionSample").withPeriod(Duration.ofMillis(10));
                rs.onFlush(JfrWatch::reportPending);
            }
            // Minecraft's own JFR events are enabled by default in any recording (ServerTickTime once a second, packet and region IO events)
            for (String mc : new String[]{"ServerTickTime", "ChunkGeneration", "ChunkRegionRead", "ChunkRegionWrite", "PacketReceived", "PacketSent",
                    "NetworkSummary", "LoadWorld", "WorldLoadFinishedEvent"}) {
                rs.disable("minecraft." + mc);
            }
            rs.setMaxAge(Duration.ofMinutes(1));
            rs.setMaxSize(16L * 1024 * 1024);
            rs.onEvent(JfrWatch::onEvent);
            rs.startAsync();
        } catch (Throwable t) {
            FreezeRecorder.note("JFR unavailable (" + t + "); stack samples and GC notifications still work");
        }
    }

    private static void onEvent(RecordedEvent e) {
        try {
            if (!e.getEventType().getName().startsWith("jdk.")) {
                return;
            }
            String type = e.getEventType().getName().replace("jdk.", "");
            if (type.equals("ExecutionSample")) {
                sample(e);
                return;
            }
            if (type.equals("ClassDefine")) {
                RecordedClass c = e.getClass("definedClass");
                RecordedClassLoader l = e.getValue("definingClassLoader");
                if (c != null && l != null && l.getType() != null) {
                    ClassWarmup.defined(c.getName(), l.getType().getName());
                }
                return;
            }
            String thread = "-";
            if (e.hasField("eventThread")) {
                RecordedThread t = e.getThread("eventThread");
                if (t != null && t.getJavaName() != null) {
                    thread = t.getJavaName();
                }
            }
            StringBuilder sb = new StringBuilder();
            if (type.equals("JavaMonitorEnter")) {
                if (!thread.equals("Render thread") && !thread.equals("Server thread")) {
                    return; // background threads waiting for each other is not a freeze
                }
                if (e.hasField("monitorClass") && e.getClass("monitorClass") != null) {
                    sb.append(" lock=").append(e.getClass("monitorClass").getName());
                }
                if (e.hasField("previousOwner") && e.getThread("previousOwner") != null) {
                    sb.append(" heldBy=").append(e.getThread("previousOwner").getJavaName());
                }
                RecordedStackTrace st = e.getStackTrace();
                if (st != null) {
                    List<RecordedFrame> frames = st.getFrames();
                    for (int i = 0; i < Math.min(5, frames.size()); i++) {
                        RecordedFrame f = frames.get(i);
                        sb.append(i == 0 ? " at " : " <- ").append(f.getMethod().getType().getName()).append('.').append(f.getMethod().getName());
                    }
                }
            } else if (type.equals("ExecuteVMOperation")) {
                if (e.hasField("operation")) {
                    sb.append(" op=").append(e.getString("operation"));
                }
            } else if (type.equals("SafepointStateSynchronization")) {
                if (e.hasField("runningThreadCount")) {
                    sb.append(" threadsStillRunning=").append(e.getInt("runningThreadCount")).append(" of ").append(e.getInt("initialThreadCount"));
                }
            } else if (type.equals("CodeCacheFull")) {
                if (e.hasField("codeBlobType")) {
                    sb.append(" heap=").append(String.valueOf(e.getValue("codeBlobType")));
                }
            } else if (type.equals("ZPageAllocation")) {
                sb.append(" size=").append(e.getLong("size") >> 20).append(" MB committed=").append(e.getLong("committed") >> 20)
                        .append(" MB flushed=").append(e.getLong("flushed") >> 20).append(" MB");
            } else if (type.equals("ZUncommit")) {
                sb.append(" uncommitted=").append(e.getLong("uncommitted") >> 20).append(" MB");
            } else if (type.equals("GCPhasePause")) {
                if (e.hasField("name")) {
                    sb.append(" phase=").append(e.getString("name"));
                }
            } else if (type.equals("ZAllocationStall")) {
                if (e.hasField("type")) {
                    Object page = e.getValue("type");
                    sb.append(" page=").append(String.valueOf(page));
                }
            }
            String at = LocalDateTime.ofInstant(e.getStartTime(), ZoneId.systemDefault()).format(TIME);
            FreezeRecorder.write("JFR " + at + " " + type + " " + e.getDuration().toMillis() + " ms thread=" + thread + sb + "\n");
        } catch (Throwable ignored) {
        }
    }

    // ------------------------------------------------------------------ execution samples of the Render/Server thread

    private static final long KEEP_MS = 30_000;
    /** {epoch ms, group key, stack} of the last 30 s; touched only by the JFR stream thread */
    private static final ArrayDeque<Object[]> renderSamples = new ArrayDeque<>(), serverSamples = new ArrayDeque<>();
    private static final ConcurrentLinkedQueue<Object[]> pending = new ConcurrentLinkedQueue<>(); // {frame?, startMs, endMs, at, ms}
    private static volatile long renderSampleCount;

    static long samplesSeen() {
        return renderSampleCount;
    }

    /** a FRAME/SERVER TICK entry was written; its JFR samples are reported once they have arrived (JFR flushes once a second) */
    static void longEntry(boolean frame, long startMs, long endMs, String at, long ms) {
        if (SmoothConfig.jfrSamples && (!frame || ms >= 150) && pending.size() < 200) {
            pending.add(new Object[]{frame, startMs, endMs, at, ms});
        }
    }

    private static void sample(RecordedEvent e) {
        RecordedThread t = e.getThread("sampledThread");
        String name = t == null ? null : t.getJavaName();
        ArrayDeque<Object[]> q = "Render thread".equals(name) ? renderSamples : "Server thread".equals(name) ? serverSamples : null;
        RecordedStackTrace st = e.getStackTrace();
        if (q == null || st == null || st.getFrames().isEmpty()) {
            return;
        }
        long ms = e.getStartTime().toEpochMilli();
        q.addLast(new Object[]{ms, key(st), st});
        while (!q.isEmpty() && ((Long) q.peekFirst()[0] < ms - KEEP_MS || q.size() > 8000)) {
            q.removeFirst();
        }
        if (q == renderSamples) {
            renderSampleCount++;
        }
    }

    private static void reportPending() {
        long ready = System.currentTimeMillis() - 2500;
        Object[] p;
        while ((p = pending.peek()) != null && (Long) p[2] < ready) {
            pending.poll();
            try {
                report(p);
            } catch (Throwable ignored) {
            }
        }
    }

    private static void report(Object[] p) {
        boolean frame = (Boolean) p[0];
        long start = (Long) p[1], end = (Long) p[2], ms = (Long) p[4];
        Map<String, int[]> count = new HashMap<>();
        Map<String, RecordedStackTrace> example = new HashMap<>();
        int n = 0;
        for (Object[] s : frame ? renderSamples : serverSamples) {
            long t = (Long) s[0];
            if (t >= start && t <= end) {
                n++;
                count.computeIfAbsent((String) s[1], k -> new int[1])[0]++;
                example.putIfAbsent((String) s[1], (RecordedStackTrace) s[2]);
            }
        }
        StringBuilder sb = new StringBuilder("JFR samples for ").append(frame ? "FRAME " : "SERVER TICK ").append(ms).append(" ms at ").append(p[3]).append(": ");
        if (n == 0) {
            FreezeRecorder.write(sb.append("none (the thread was not running Java code: native call, lock, GPU or OS wait)\n").toString());
            return;
        }
        List<Map.Entry<String, int[]>> groups = new ArrayList<>(count.entrySet());
        groups.sort((a, b) -> b.getValue()[0] - a.getValue()[0]);
        sb.append(n).append(" in Java (one per ").append(ms / n).append(" ms)");
        for (int i = 0; i < Math.min(3, groups.size()); i++) {
            sb.append(i == 0 ? ": " : " | ").append(groups.get(i).getValue()[0] * 100 / n).append("% ").append(groups.get(i).getKey());
        }
        sb.append('\n');
        List<RecordedFrame> top = example.get(groups.get(0).getKey()).getFrames();
        for (int i = 0; i < Math.min(12, top.size()); i++) {
            RecordedFrame f = top.get(i);
            sb.append("      ").append(f.getMethod().getType().getName()).append('.').append(f.getMethod().getName())
                    .append(f.getLineNumber() > 0 ? ":" + f.getLineNumber() : "").append('\n');
        }
        FreezeRecorder.write(sb.toString());
    }

    /** top frame plus the first three game/mod callers, without line numbers (so one hot method is one group) */
    private static String key(RecordedStackTrace st) {
        StringBuilder sb = new StringBuilder();
        int shown = 0;
        for (RecordedFrame f : st.getFrames()) {
            String c = f.getMethod().getType().getName();
            if (shown > 0 && isLibrary(c)) {
                continue;
            }
            sb.append(shown == 0 ? "" : " <- ").append(shortName(c)).append('.').append(f.getMethod().getName());
            if (++shown == 4) {
                break;
            }
        }
        return sb.toString();
    }

    private static boolean isLibrary(String c) {
        return c.startsWith("java.") || c.startsWith("jdk.") || c.startsWith("sun.") || c.startsWith("com.sun.") || c.startsWith("it.unimi.")
                || c.startsWith("com.google.") || c.startsWith("org.joml.") || c.startsWith("org.lwjgl.") || c.startsWith("com.mojang.blaze3d.");
    }

    private static String shortName(String c) {
        int lambda = c.indexOf("$$Lambda");
        if (lambda > 0) {
            c = c.substring(0, lambda);
        }
        return c.startsWith("net.minecraft.class_") ? c.substring("net.minecraft.".length()) : c.substring(c.lastIndexOf('.') + 1);
    }
}
