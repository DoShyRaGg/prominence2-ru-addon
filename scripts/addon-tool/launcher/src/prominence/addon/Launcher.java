package prominence.addon;

import java.io.IOException;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardOpenOption;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.ArrayList;
import java.util.List;
import java.util.Properties;
import java.util.concurrent.TimeUnit;

/**
 * Prominence II addon launcher, the Prism "pre-launch command":
 *   "$INST_JAVA" -jar "$INST_MC_DIR/prominence-addon.jar"
 * 1. runs packwiz-installer-bootstrap.jar (next to this jar) with the addon's pack.toml;
 * 2. runs prominence-addon/addon-core.jar (installed and updated by packwiz).
 * Whatever happens (no network, missing files, crashes, timeouts) it logs to logs/prominence-addon.log and exits 0,
 * so Prism always starts the game. Options: --pack=<url to pack.toml>, --no-gui, and core modes
 * --rollback / --uninstall / --reapply / --enable / --status (packwiz is skipped for those).
 */
public final class Launcher {
    static final String VERSION = "1.0.0";
    private static Path log;

    public static void main(String[] args) {
        Path mc = Path.of(System.getenv().getOrDefault("INST_MC_DIR", ".")).toAbsolutePath().normalize();
        log = mc.resolve("logs").resolve("prominence-addon.log");
        try {
            trimLog();
            String pack = defaultPack(), mode = null;
            boolean gui = true;
            try {
                gui = !java.awt.GraphicsEnvironment.isHeadless();
            } catch (Throwable ignored) { // a Java runtime without java.desktop: let packwiz decide
            }
            for (String a : args) {
                if (a.startsWith("--pack=")) pack = a.substring(7);
                else if (a.equals("--no-gui")) gui = false;
                else if (a.startsWith("--")) mode = a;
            }
            String java = javaExe();
            log("launcher " + VERSION + " in " + mc + (mode != null ? ", mode " + mode : ""));
            if (mode == null) {
                Path boot = mc.resolve("packwiz-installer-bootstrap.jar");
                if (!Files.exists(boot)) {
                    log("packwiz-installer-bootstrap.jar not found next to the game folder: addon files are not updated (see README)");
                } else if (pack == null || pack.isBlank()) {
                    log("no pack url (prominence-addon.properties / --pack=): addon files are not updated");
                } else {
                    List<String> cmd = new ArrayList<>(List.of(java, "-jar", boot.toString()));
                    if (!gui) cmd.add("-g");
                    cmd.add(pack);
                    run("packwiz", cmd, mc, 15);
                }
            }
            Path core = mc.resolve("prominence-addon").resolve("addon-core.jar");
            if (Files.exists(core)) {
                List<String> cmd = new ArrayList<>(List.of(java, "-jar", core.toString(), mc.toString()));
                if (mode != null) cmd.add(mode);
                run("core", cmd, mc, 10);
            } else {
                log("prominence-addon/addon-core.jar not installed yet (packwiz did not finish?): nothing applied this time");
            }
        } catch (Throwable t) {
            log("launcher error: " + t + " — the game starts anyway");
        }
        System.exit(0);
    }

    private static void run(String name, List<String> cmd, Path dir, int minutes) {
        try {
            Process p = new ProcessBuilder(cmd).directory(dir.toFile()).redirectErrorStream(true)
                    .redirectOutput(ProcessBuilder.Redirect.appendTo(dir.resolve("logs").resolve("prominence-addon-" + name + ".log").toFile()))
                    .start();
            if (!p.waitFor(minutes, TimeUnit.MINUTES)) {
                p.destroyForcibly();
                log(name + ": still running after " + minutes + " min, stopped — the game starts anyway");
            } else {
                log(name + ": exit code " + p.exitValue() + (p.exitValue() != 0 ? " (failed — see logs/prominence-addon-" + name + ".log; the game starts anyway)" : ""));
            }
        } catch (Exception e) {
            log(name + ": could not run (" + e + ") — the game starts anyway");
        }
    }

    private static String javaExe() {
        String cmd = ProcessHandle.current().info().command().orElse(null);
        if (cmd != null) return cmd;
        Path bin = Path.of(System.getProperty("java.home"), "bin");
        Path w = bin.resolve("javaw.exe");
        return Files.exists(w) ? w.toString() : bin.resolve("java").toString();
    }

    private static String defaultPack() {
        Properties p = new Properties();
        try {
            Path near = Path.of(Launcher.class.getProtectionDomain().getCodeSource().getLocation().toURI()).resolveSibling("prominence-addon.properties");
            if (Files.exists(near)) {
                try (InputStream in = Files.newInputStream(near)) {
                    p.load(in);
                }
                if (p.getProperty("pack") != null) return p.getProperty("pack");
            }
        } catch (Exception ignored) {
        }
        try (InputStream in = Launcher.class.getResourceAsStream("/prominence-addon.properties")) {
            if (in != null) p.load(in);
        } catch (IOException ignored) {
        }
        return p.getProperty("pack");
    }

    private static void trimLog() throws IOException {
        Files.createDirectories(log.getParent());
        if (Files.exists(log) && Files.size(log) > 2_000_000) {
            byte[] b = Files.readAllBytes(log);
            Files.write(log, java.util.Arrays.copyOfRange(b, b.length - 1_000_000, b.length));
        }
    }

    private static void log(String msg) {
        String line = "[" + LocalDateTime.now().format(DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm:ss")) + "] [launcher] " + msg + "\n";
        System.out.print(line);
        try {
            Files.writeString(log, line, StandardCharsets.UTF_8, StandardOpenOption.CREATE, StandardOpenOption.APPEND);
        } catch (IOException ignored) {
        }
    }
}
