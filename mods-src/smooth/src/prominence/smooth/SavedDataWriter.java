package prominence.smooth;

import net.minecraft.class_2487;
import net.minecraft.class_2507;

import java.io.File;
import java.io.IOException;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicInteger;

/**
 * World "saved data" (data/*.dat in every dimension: raids, map data, Lootr chests, mod data; ~390 files here) is
 * gzip-compressed and written on the Server thread at every autosave and pause save: 0.5-1.8 s server stalls in the
 * log, spent in zlib Deflater init/end. Minecraft 1.21 moved this write off the server thread; same here: the NBT is
 * built and deep-copied on the server thread (a consistent snapshot), then compressed and written in order by one
 * background thread. Pending writes are flushed when the server stops and when the JVM exits.
 * Intermediary: class_2487 NbtCompound (method_10553 copy), class_2507 NbtIo (method_30614 writeCompressed(nbt, File)).
 */
public final class SavedDataWriter {
    private static final ExecutorService WRITER = Executors.newSingleThreadExecutor(r -> {
        Thread t = new Thread(r, "Prominence saved-data writer");
        t.setDaemon(true);
        return t;
    });
    private static final AtomicInteger PENDING = new AtomicInteger();
    static volatile boolean used;
    private static volatile long written, maxBacklog;

    static {
        try {
            Runtime.getRuntime().addShutdownHook(new Thread(() -> flush(15_000), "Prominence saved-data flush"));
        } catch (IllegalStateException alreadyShuttingDown) {
            // first used from the freeze summary at exit: nothing was ever queued
        }
    }

    private SavedDataWriter() {
    }

    public static void write(class_2487 nbt, File file) throws IOException {
        if (!SmoothConfig.asyncSavedData) {
            class_2507.method_30614(nbt, file);
            return;
        }
        used = true;
        class_2487 snapshot = nbt.method_10553();
        int backlog = PENDING.incrementAndGet();
        if (backlog > maxBacklog) {
            maxBacklog = backlog;
        }
        WRITER.execute(() -> {
            try {
                class_2507.method_30614(snapshot, file);
                written++;
            } catch (Throwable t) {
                System.err.println("[prominence_smooth] could not save " + file + ": " + t);
            } finally {
                PENDING.decrementAndGet();
            }
        });
    }

    /** blocks until everything queued so far is on disk (server stop, JVM exit) */
    public static void flush(long maxMs) {
        if (PENDING.get() == 0) {
            return;
        }
        try {
            WRITER.submit(() -> {
            }).get(maxMs, TimeUnit.MILLISECONDS);
        } catch (Throwable t) {
            System.err.println("[prominence_smooth] saved-data flush: " + t + ", pending " + PENDING.get());
        }
    }

    static String stats() {
        return written + " files written in the background, max backlog " + maxBacklog;
    }
}
