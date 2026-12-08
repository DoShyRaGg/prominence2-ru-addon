package prominence.addon;

import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardCopyOption;
import java.nio.file.StandardOpenOption;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Properties;
import java.util.concurrent.TimeUnit;

/**
 * The installer: what prominence-addon.jar does when it is opened by a double click (not from Prism). It finds Prism and
 * its Prominence II instances, copies itself into the chosen one and sets the pre-launch command in instance.cfg; it
 * also removes the addon again. Without a window (tests, terminals):
 *   --list [--prism=<folder>]          Prism folders and instances found
 *   --install=<instance folder> [--yes] [--profile=full|lite]   install (--yes: accept the warnings: other pack
 *                                      version, other command; --profile: kept as it is when not given, full for a new one)
 *   --remove=<instance folder>         uninstall
 * Prism must be closed for --install / --remove (it writes instance.cfg back from memory); --ignore-running skips that.
 */
final class Installer {
    static final String GR_URL = "https://www.curseforge.com/minecraft/customization/tacz-gunpowder-revolution-great-war-gunpack/files/9078257";
    static final String STATE = "prominence-addon-installer.properties";
    /** the window's language: the system one at start, switched by the RU / EN buttons */
    static volatile boolean ru = Locale.getDefault().getLanguage().equals("ru");

    private Installer() {
    }

    static String t(String ruText, String en) {
        return Installer.ru ? ruText : en;
    }

    /** true when this run is the installer: a flag of its own, or a double click (not Prism, no arguments, a screen) */
    static boolean handles(String[] args) {
        for (String a : args) {
            if (a.equals("--list") || a.equals("--install-gui") || a.startsWith("--snapshot=") || a.startsWith("--install=") || a.startsWith("--remove=")) return true;
        }
        if (args.length > 0 || System.getenv("INST_MC_DIR") != null || System.getenv("INST_ID") != null) return false;
        try {
            return !java.awt.GraphicsEnvironment.isHeadless();
        } catch (Throwable t) {
            return false;
        }
    }

    static int main(String[] args) {
        List<Path> extra = new ArrayList<>();
        String install = null, remove = null, snapshot = null, profile = null;
        boolean list = false, yes = false, ignoreRunning = false, cli = false;
        for (String a : args) {
            if (a.startsWith("--prism=")) extra.add(Path.of(a.substring(8)));
            else if (a.startsWith("--install=")) install = a.substring(10);
            else if (a.startsWith("--remove=")) remove = a.substring(9);
            else if (a.equals("--list")) list = true;
            else if (a.equals("--yes")) yes = true;
            else if (a.startsWith("--profile=")) profile = a.substring(10);
            else if (a.equals("--ignore-running")) ignoreRunning = true;
            else if (a.startsWith("--snapshot=")) snapshot = a.substring(11);  // the window as a PNG, then exit (tests, README)
            else if (a.startsWith("--lang=")) ru = a.substring(7).equals("ru");
        }
        cli = list || install != null || remove != null;
        if (!cli) {
            String shot = snapshot;
            javax.swing.SwingUtilities.invokeLater(() -> {
                InstallerWindow.setupLaf(); // before any component exists
                new InstallerWindow(extra).show(shot);
            });
            return -1; // the window keeps the program running
        }
        System.setOut(new java.io.PrintStream(new java.io.FileOutputStream(java.io.FileDescriptor.out), true, StandardCharsets.UTF_8));
        try {
            if (list) {
                for (Path p : Prism.find(extra, self())) {
                    System.out.println("prism " + p + "  (instances: " + Prism.instancesDir(p) + ")");
                    for (Prism.Instance i : Prism.instances(p)) {
                        System.out.println("  " + (i.prominence() ? "* " : "  ") + i.name() + " | " + i.version() + " | " + i.source()
                                + " | " + status(i) + " | " + i.dir());
                    }
                }
                return 0;
            }
            Path dir = Path.of(install != null ? install : remove).toAbsolutePath().normalize();
            if (!Files.isRegularFile(dir.resolve("instance.cfg"))) throw new IOException("no instance.cfg in " + dir);
            Prism.Instance in = Prism.instance(Prism.dataDir(dir), dir);
            if (!ignoreRunning && Prism.running()) throw new IOException("Prism is running: close it first");
            if (install != null) {
                if (!yes && !in.baseVersion()) throw new IOException("pack version '" + in.version() + "' is not " + Prism.BASE_VERSION + " (--yes to install anyway)");
                if (!yes && in.foreign()) throw new IOException("the instance has its own pre-launch command: " + in.preLaunch() + " (--yes to replace it)");
                if (profile != null && !profile.equals("full") && !profile.equals("lite")) throw new IOException("--profile is full or lite");
                install(in, profile != null ? profile : profile(in.mc()));
                System.out.println("installed into " + in.mc() + " (profile " + profile(in.mc()) + ")");
            } else {
                System.out.println(uninstall(in, System.out::println));
            }
            return 0;
        } catch (Exception e) {
            System.out.println("ERROR " + e.getMessage());
            return 1;
        }
    }

    static String status(Prism.Instance i) {
        if (i.ours()) return t("установлен", "installed");
        if (i.foreign()) return t("своя команда запуска", "own pre-launch command");
        return t("нет", "not installed");
    }

    /** the running jar, or null when run from classes */
    static Path self() {
        try {
            Path p = Path.of(Installer.class.getProtectionDomain().getCodeSource().getLocation().toURI());
            return Files.isRegularFile(p) ? p : null;
        } catch (Exception e) {
            return null;
        }
    }

    // ------------------------------------------------------------------ profile (config/prominence-addon.json, see the core's Settings)
    static final String SETTINGS = "config/prominence-addon.json";
    private static final java.util.regex.Pattern PROFILE = java.util.regex.Pattern.compile("\"profile\"\\s*:\\s*\"([^\"]*)\"");

    /** the instance's profile: lite or full (the default, also for an unreadable file) */
    static String profile(Path mc) {
        try {
            Path f = mc.resolve(SETTINGS);
            if (Files.exists(f)) {
                java.util.regex.Matcher m = PROFILE.matcher(Files.readString(f, StandardCharsets.UTF_8));
                if (m.find() && m.group(1).trim().equalsIgnoreCase("lite")) return "lite";
            }
        } catch (Exception ignored) {
        }
        return "full";
    }

    /** writes the profile into config/prominence-addon.json, keeping the player's other settings */
    static void setProfile(Path mc, String profile) throws IOException {
        Path f = mc.resolve(SETTINGS);
        Files.createDirectories(f.getParent());
        String text = Files.exists(f) ? Files.readString(f, StandardCharsets.UTF_8) : null;
        String q = "\"profile\": \"" + profile + "\"";
        if (text != null && PROFILE.matcher(text).find()) text = PROFILE.matcher(text).replaceFirst(java.util.regex.Matcher.quoteReplacement(q));
        else if (text != null && text.contains("{")) text = text.replaceFirst("\\{", java.util.regex.Matcher.quoteReplacement("{\n  " + q + ","));
        else text = "{\n  \"russian\": \"auto\",\n  " + q + "\n}\n";
        Files.writeString(f, text, StandardCharsets.UTF_8);
    }

    static void install(Prism.Instance in, String profile) throws IOException {
        Path me = self();
        if (me == null) throw new IOException(t("не найден сам jar установщика", "the installer jar itself is not found"));
        Path cfg = in.dir().resolve("instance.cfg");
        Files.copy(cfg, in.dir().resolve("instance.cfg.prominence-backup"), StandardCopyOption.REPLACE_EXISTING);
        if (!in.ours()) { // what to put back on uninstall
            Properties p = new Properties();
            for (String k : new String[] {"OverrideCommands", "PreLaunchCommand"}) {
                String raw = Prism.raw(cfg, k);
                if (raw != null) p.setProperty(k, raw);
            }
            try (OutputStream o = Files.newOutputStream(in.dir().resolve(STATE))) {
                p.store(o, "Prominence II addon installer: the instance settings before the addon (restored on uninstall)");
            }
        }
        Files.createDirectories(in.mc());
        Path target = in.mc().resolve("prominence-addon.jar");
        if (!Files.exists(target) || !Files.isSameFile(me, target)) Files.copy(me, target, StandardCopyOption.REPLACE_EXISTING);
        if (!in.ours()) {
            Map<String, String> v = new LinkedHashMap<>();
            v.put("OverrideCommands", "true");
            v.put("PreLaunchCommand", Prism.quote(Prism.COMMAND));
            Prism.setRaw(cfg, v);
        }
        String was = profile(in.mc());
        if (!profile.equals(was) || !Files.exists(in.mc().resolve(SETTINGS))) setProfile(in.mc(), profile);
        log(in.mc(), "installed launcher " + Launcher.VERSION + " into " + in.dir() + (in.ours() ? " (update)" : "") + ", profile " + profile
                + (profile.equals(was) ? "" : " (was " + was + ")"));
    }

    /** rolls the addon back (core --uninstall), restores instance.cfg, deletes the launcher; returns what to tell */
    static String uninstall(Prism.Instance in, java.util.function.Consumer<String> progress) throws IOException {
        Path core = in.mc().resolve("prominence-addon").resolve("addon-core.jar");
        if (Files.exists(core)) {
            progress.accept(t("Откатываю изменения аддона…", "Rolling the addon's changes back…"));
            Files.createDirectories(in.mc().resolve("logs"));
            try {
                Process p = new ProcessBuilder(Launcher.javaExe(), "-jar", core.toString(), in.mc().toString(), "--uninstall")
                        .directory(in.mc().toFile()).redirectErrorStream(true)
                        .redirectOutput(ProcessBuilder.Redirect.appendTo(in.mc().resolve("logs").resolve("prominence-addon-core.log").toFile()))
                        .start();
                if (!p.waitFor(10, TimeUnit.MINUTES)) {
                    p.destroyForcibly();
                    throw new IOException(t("откат не закончился за 10 минут", "the rollback did not finish in 10 minutes"));
                }
                if (p.exitValue() != 0) throw new IOException(t("откат завершился с ошибкой, см. ", "the rollback failed, see ")
                        + in.mc().resolve("logs").resolve("prominence-addon-core.log"));
            } catch (InterruptedException e) {
                throw new IOException(e);
            }
        }
        Path cfg = in.dir().resolve("instance.cfg");
        Path state = in.dir().resolve(STATE);
        if (in.ours()) {
            Map<String, String> v = new LinkedHashMap<>();
            if (Files.exists(state)) {
                Properties p = new Properties();
                try (InputStream i = Files.newInputStream(state)) {
                    p.load(i);
                }
                v.put("OverrideCommands", p.getProperty("OverrideCommands"));
                v.put("PreLaunchCommand", p.getProperty("PreLaunchCommand"));
            } else {
                v.put("OverrideCommands", "false");
                v.put("PreLaunchCommand", "");
            }
            Prism.setRaw(cfg, v);
        }
        Files.deleteIfExists(state);
        Path jar = in.mc().resolve("prominence-addon.jar");
        String note = "";
        Path me = self();
        if (Files.exists(jar)) {
            if (me != null && Files.isSameFile(me, jar)) note = "\n" + t("Файл " + jar + " сейчас открыт — удалите его вручную.", "The file " + jar + " is in use: delete it by hand.");
            else Files.delete(jar);
        }
        log(in.mc(), "uninstalled from " + in.dir());
        return t("Аддон удалён из «" + in.name() + "». Бэкапы и снятые файлы остались в " + in.mc().resolve("prominence-addon") + ".",
                "The addon is removed from \"" + in.name() + "\". Backups and the removed files stay in " + in.mc().resolve("prominence-addon") + ".") + note;
    }

    static void log(Path mc, String msg) {
        try {
            Path log = mc.resolve("logs").resolve("prominence-addon.log");
            Files.createDirectories(log.getParent());
            Files.writeString(log, "[" + LocalDateTime.now().format(DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm:ss")) + "] [installer] " + msg + "\n",
                    StandardCharsets.UTF_8, StandardOpenOption.CREATE, StandardOpenOption.APPEND);
        } catch (IOException ignored) {
        }
    }
}
