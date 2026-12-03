package prominence.addon;

import java.io.BufferedReader;
import java.io.File;
import java.io.IOException;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Set;
import java.util.stream.Stream;

/** Prism Launcher on this computer: where it keeps its data, its instances, instance.cfg, whether it is running. */
final class Prism {
    /** what the addon puts into Edit Instance → Settings → Custom commands → Pre-launch command */
    static final String COMMAND = "\"$INST_JAVA\" -jar \"$INST_MC_DIR/prominence-addon.jar\"";
    /** the Prominence II version the addon is made for */
    static final String BASE_VERSION = "4.1.10";

    record Instance(Path prism, Path dir, String name, String version, String source, Path mc, String override, String preLaunch) {
        boolean prominence() {
            return (name + " " + version).toLowerCase(Locale.ROOT).contains("prominence");
        }

        boolean ours() {
            return "true".equalsIgnoreCase(override) && preLaunch.contains("prominence-addon.jar");
        }

        boolean foreign() {
            return "true".equalsIgnoreCase(override) && !preLaunch.isBlank() && !ours();
        }

        boolean baseVersion() {
            return version.contains(BASE_VERSION);
        }
    }

    private Prism() {
    }

    static boolean windows() {
        return System.getProperty("os.name", "").toLowerCase(Locale.ROOT).contains("win");
    }

    /** Prism data folders found on this computer (a folder with prismlauncher.cfg), plus the ones given */
    static List<Path> find(List<Path> extra, Path self) {
        List<Path> c = new ArrayList<>(extra);
        String home = System.getProperty("user.home", "");
        if (windows()) {
            env(c, "APPDATA", "PrismLauncher");                       // the installed Prism (also winget)
            env(c, "LOCALAPPDATA", "Programs", "PrismLauncher");      // portable unpacked there
            c.add(Path.of(home, "scoop", "persist", "prismlauncher")); // Scoop keeps the data here
            c.add(Path.of(home, "scoop", "apps", "prismlauncher", "current"));
            for (File r : File.listRoots()) {                         // portable Prism at the top of a drive
                String d = r.getPath().toUpperCase(Locale.ROOT);
                if (d.startsWith("A:") || d.startsWith("B:")) continue;
                c.add(r.toPath().resolve("PrismLauncher"));
                c.add(r.toPath().resolve("Games").resolve("PrismLauncher"));
            }
        } else if (System.getProperty("os.name", "").toLowerCase(Locale.ROOT).contains("mac")) {
            c.add(Path.of(home, "Library", "Application Support", "PrismLauncher"));
        } else {
            String xdg = System.getenv("XDG_DATA_HOME");
            c.add(xdg != null && !xdg.isBlank() ? Path.of(xdg, "PrismLauncher") : Path.of(home, ".local", "share", "PrismLauncher"));
            c.add(Path.of(home, ".var", "app", "org.prismlauncher.PrismLauncher", "data", "PrismLauncher"));
        }
        // the jar was put next to Prism or into one of its instances
        for (Path p = self == null ? null : self.getParent(); p != null; p = p.getParent()) c.add(p);
        Set<Path> out = new LinkedHashSet<>();
        for (Path p : c) {
            Path d = dataDir(p);
            if (d != null) {
                try {
                    out.add(d.toRealPath());
                } catch (IOException e) {
                    out.add(d.toAbsolutePath().normalize());
                }
            }
        }
        return new ArrayList<>(out);
    }

    private static void env(List<Path> c, String var, String... more) {
        String v = System.getenv(var);
        if (v != null && !v.isBlank()) c.add(Path.of(v, more));
    }

    /** the Prism data folder for a folder the player picked: Prism itself, its instances folder or one instance */
    static Path dataDir(Path p) {
        try {
            if (p == null || !Files.isDirectory(p)) return null;
            if (Files.isRegularFile(p.resolve("prismlauncher.cfg"))) return p;
            if (Files.isRegularFile(p.resolve("instance.cfg")) && p.getParent() != null) return dataDir(p.getParent().getParent());
            if (p.getParent() != null && Files.isRegularFile(p.getParent().resolve("prismlauncher.cfg"))) return p.getParent();
        } catch (Exception ignored) { // a drive that is not ready, no access
        }
        return null;
    }

    static Path instancesDir(Path prism) {
        String d = read(prism.resolve("prismlauncher.cfg")).getOrDefault("InstanceDir", "instances");
        if (d.isBlank()) d = "instances";
        Path p = Path.of(d);
        return p.isAbsolute() ? p : prism.resolve(p);
    }

    static List<Instance> instances(Path prism) {
        List<Instance> out = new ArrayList<>();
        try (Stream<Path> s = Files.list(instancesDir(prism))) {
            for (Path dir : s.sorted().toList()) {
                Path cfg = dir.resolve("instance.cfg");
                if (Files.isRegularFile(cfg)) out.add(instance(prism, dir));
            }
        } catch (IOException ignored) {
        }
        return out;
    }

    static Instance instance(Path prism, Path dir) {
        Map<String, String> g = read(dir.resolve("instance.cfg"));
        Path mc = Files.isDirectory(dir.resolve("minecraft")) || !Files.isDirectory(dir.resolve(".minecraft"))
                ? dir.resolve("minecraft") : dir.resolve(".minecraft");
        String type = g.getOrDefault("ManagedPackType", "");
        String source = type.equals("modrinth") ? "Modrinth" : type.equals("flame") ? "CurseForge" : type;
        return new Instance(prism, dir, g.getOrDefault("name", dir.getFileName().toString()),
                g.getOrDefault("ManagedPackVersionName", ""), source, mc,
                g.getOrDefault("OverrideCommands", "false"), g.getOrDefault("PreLaunchCommand", ""));
    }

    /** key=value of a Qt settings file (values unquoted), the first one wins */
    static Map<String, String> read(Path ini) {
        Map<String, String> m = new LinkedHashMap<>();
        try {
            for (String line : Files.readAllLines(ini, StandardCharsets.UTF_8)) {
                int i = line.indexOf('=');
                if (i > 0 && !line.startsWith("[") && !line.startsWith(";")) m.putIfAbsent(line.substring(0, i).trim(), unquote(line.substring(i + 1)));
            }
        } catch (IOException ignored) {
        }
        return m;
    }

    /** the raw text after "key=" in the [General] section, or null */
    static String raw(Path ini, String key) throws IOException {
        boolean general = false;
        for (String line : Files.readAllLines(ini, StandardCharsets.UTF_8)) {
            if (line.startsWith("[")) general = line.trim().equals("[General]");
            else if (general && line.startsWith(key + "=")) return line.substring(key.length() + 1);
        }
        return null;
    }

    /**
     * sets keys of the [General] section to raw (already quoted) values; other lines and the line ends stay as they are.
     * A null value removes the key.
     */
    static void setRaw(Path ini, Map<String, String> values) throws IOException {
        String text = Files.readString(ini, StandardCharsets.UTF_8);
        String nl = text.contains("\r\n") ? "\r\n" : "\n";
        boolean endNl = text.endsWith("\n");
        List<String> lines = new ArrayList<>(List.of(text.split("\r?\n", -1)));
        if (endNl) lines.remove(lines.size() - 1);
        int start = lines.indexOf("[General]");
        if (start < 0) {
            lines.add(0, "[General]");
            start = 0;
        }
        for (Map.Entry<String, String> e : values.entrySet()) {
            int end = start + 1;
            while (end < lines.size() && !lines.get(end).startsWith("[")) end++;
            int found = -1, last = start;
            for (int i = start + 1; i < end; i++) {
                if (lines.get(i).startsWith(e.getKey() + "=")) found = i;
                if (!lines.get(i).isBlank()) last = i;
            }
            if (e.getValue() == null) {
                if (found >= 0) lines.remove(found);
            } else if (found >= 0) {
                lines.set(found, e.getKey() + "=" + e.getValue());
            } else {
                lines.add(last + 1, e.getKey() + "=" + e.getValue());
            }
        }
        Files.writeString(ini, String.join(nl, lines) + (endNl ? nl : ""), StandardCharsets.UTF_8);
    }

    /** a string value the way Qt settings write it */
    static String quote(String v) {
        if (v.isEmpty()) return "";
        if (v.matches("[A-Za-z0-9_./:$+-]+")) return v;
        StringBuilder b = new StringBuilder("\"");
        for (char ch : v.toCharArray()) {
            if (ch == '"' || ch == '\\') b.append('\\');
            b.append(ch);
        }
        return b.append('"').toString();
    }

    static String unquote(String raw) {
        String v = raw.trim();
        if (v.length() < 2 || !v.startsWith("\"") || !v.endsWith("\"")) return v;
        StringBuilder b = new StringBuilder();
        for (int i = 1; i < v.length() - 1; i++) {
            char ch = v.charAt(i);
            if (ch == '\\' && i + 1 < v.length() - 1) {
                char n = v.charAt(++i);
                b.append(n == 'n' ? '\n' : n == 't' ? '\t' : n);
            } else {
                b.append(ch);
            }
        }
        return b.toString();
    }

    /** Prism keeps the instance settings in memory and writes them back: it must be closed while they change */
    static boolean running() {
        boolean[] hit = {false};
        ProcessHandle.allProcesses().forEach(p -> p.info().command().ifPresent(c -> {
            String n = c.replace('\\', '/');
            n = n.substring(n.lastIndexOf('/') + 1).toLowerCase(Locale.ROOT);
            if (n.startsWith("prismlauncher")) hit[0] = true;
        }));
        if (hit[0] || !windows()) return hit[0];
        try { // Windows may hide other processes' paths: ask tasklist
            Process p = new ProcessBuilder("tasklist", "/FI", "IMAGENAME eq prismlauncher.exe", "/NH", "/FO", "CSV")
                    .redirectErrorStream(true).start();
            try (BufferedReader r = new BufferedReader(new InputStreamReader(p.getInputStream(), StandardCharsets.UTF_8))) {
                return r.lines().anyMatch(l -> l.toLowerCase(Locale.ROOT).contains("prismlauncher.exe"));
            }
        } catch (IOException e) {
            return false;
        }
    }
}
