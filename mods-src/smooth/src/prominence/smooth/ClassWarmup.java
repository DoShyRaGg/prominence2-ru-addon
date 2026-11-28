package prominence.smooth;

import net.fabricmc.loader.api.FabricLoader;

import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardCopyOption;
import java.util.ArrayList;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Set;
import java.util.concurrent.locks.LockSupport;

/**
 * Class warm-up. With ~500 mods a class is loaded (read from its jar, run through every mixin that targets it, defined)
 * the first time the game needs it, on whatever thread needs it: opening the inventory, the first mob of a kind, the first
 * visit to Mine Cells. Each definition can also invalidate compiled code (a JVM-wide handshake). In the freeze log that is
 * "ClassLoader.defineClass1": 0.1-3.8 s frames, mostly in the first minutes after joining a world.
 * <p>
 * JFR reports every class defined after the main menu appears; the names are kept in config/prominence_smooth_classes.txt.
 * On the next start a background thread loads those classes (no static initialisers run) while the player is in the menu,
 * so the render thread finds them ready. Nothing about what the game draws changes.
 */
final class ClassWarmup {
    private static final int MAX_NAMES = 60_000;
    private static final Set<String> recorded = new LinkedHashSet<>();
    private static Set<String> known = new LinkedHashSet<>();
    private static final Set<String> dropped = new LinkedHashSet<>();
    private static volatile boolean armed, started;
    private static volatile ClassLoader gameLoader;
    static volatile int preloaded, failed, total;
    static volatile long preloadMs = -1;
    private static int savedRecorded = -1;

    private ClassWarmup() {
    }

    private static Path file() {
        return FabricLoader.getInstance().getConfigDir().resolve("prominence_smooth_classes.txt");
    }

    /** JFR jdk.ClassDefine, any thread */
    static void defined(String name, String loaderType) {
        if (!armed || name == null || loaderType == null || !loaderType.contains("Knot")) {
            return;
        }
        // hidden classes, lambdas, proxies and Mixin's generated helpers are made on demand and cannot be loaded by name
        if (name.indexOf('/') >= 0 || name.contains("$$") || name.startsWith("org.spongepowered.asm.synthetic") || name.startsWith("jdk.")
                || name.startsWith("com.sun.proxy") || name.startsWith("prominence.smooth")) {
            return;
        }
        synchronized (recorded) {
            if (recorded.size() < MAX_NAMES) {
                recorded.add(name);
            }
        }
    }

    /** watchdog thread: the main menu is up (or the world is open), resources are loaded */
    static void menuReached() {
        if (!SmoothConfig.classWarmup || started) {
            return;
        }
        started = true;
        armed = true;
        gameLoader = ClassWarmup.class.getClassLoader();
        try {
            if (Files.exists(file())) {
                for (String line : Files.readAllLines(file(), StandardCharsets.UTF_8)) {
                    String s = line.strip();
                    if (!s.isEmpty() && !s.startsWith("#")) {
                        known.add(s);
                    }
                }
            }
        } catch (Exception e) {
            FreezeRecorder.note("class warm-up: cannot read " + file().getFileName() + " (" + e + ")");
        }
        total = known.size();
        if (known.isEmpty()) {
            FreezeRecorder.note("class warm-up: no list yet; recording the classes this session loads after the menu");
            return;
        }
        Thread t = new Thread(ClassWarmup::preload, "Prominence class warm-up");
        t.setDaemon(true);
        t.setPriority(Thread.NORM_PRIORITY); // not lower: it takes class-loading locks the render thread may need
        t.start();
    }

    private static void preload() {
        long t0 = System.nanoTime();
        List<String> names = new ArrayList<>(known);
        int i = 0;
        for (String name : names) {
            try {
                Class.forName(name, false, gameLoader);
                preloaded++;
            } catch (Throwable e) {
                // gone after a mod update, or depends on a mod that is no longer installed
                failed++;
                synchronized (recorded) {
                    dropped.add(name);
                }
            }
            if (++i % 64 == 0) {
                LockSupport.parkNanos(1_000_000L); // leave the CPU and the class-loading locks to the game between batches
            }
        }
        preloadMs = (System.nanoTime() - t0) / 1_000_000L;
        FreezeRecorder.note("class warm-up: " + preloaded + " classes loaded ahead in " + preloadMs + " ms" + (failed > 0 ? ", " + failed + " no longer exist" : ""));
    }

    /** the list for the next start: previous list + classes first seen this session - classes that no longer load */
    static void save() {
        if (!started) {
            return;
        }
        try {
            Set<String> out = new LinkedHashSet<>(known);
            int rec;
            synchronized (recorded) {
                rec = recorded.size();
                if (rec == savedRecorded && dropped.isEmpty()) {
                    return;
                }
                out.addAll(recorded);
                out.removeAll(dropped);
            }
            List<String> lines = new ArrayList<>(Math.min(out.size(), MAX_NAMES) + 1);
            lines.add("# Prominence Smooth class warm-up list (classes loaded after the main menu). Delete the file to rebuild it.");
            for (String s : out) {
                if (lines.size() > MAX_NAMES) {
                    break;
                }
                lines.add(s);
            }
            Path tmp = file().resolveSibling(file().getFileName() + ".tmp");
            Files.write(tmp, lines, StandardCharsets.UTF_8);
            Files.move(tmp, file(), StandardCopyOption.REPLACE_EXISTING, StandardCopyOption.ATOMIC_MOVE);
            savedRecorded = rec;
        } catch (Exception ignored) {
        }
    }

    static String stats() {
        int rec;
        synchronized (recorded) {
            rec = recorded.size();
        }
        return "class warm-up " + preloaded + "/" + total + " loaded ahead" + (preloadMs >= 0 ? " in " + preloadMs + " ms" : "")
                + ", " + rec + " classes recorded this session";
    }
}
