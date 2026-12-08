package prominence.addon.core;

import java.io.IOException;
import java.io.PrintWriter;
import java.io.StringWriter;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardCopyOption;
import java.security.MessageDigest;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import java.util.zip.ZipEntry;
import java.util.zip.ZipFile;

/** Shared state of one core run: paths, log, state.json, backups, hashing, mod jar lookup. */
public final class Ctx {
    public final Path mc, addon, backupDir;
    private final Path logFile, stateFile;
    public Map<String, Object> state;
    private final StringBuilder logBuf = new StringBuilder();

    Ctx(Path mc) {
        this.mc = mc;
        this.addon = mc.resolve("prominence-addon");
        this.backupDir = addon.resolve("backup");
        this.logFile = mc.resolve("logs").resolve("prominence-addon.log");
        this.stateFile = addon.resolve("state.json");
    }

    // ------------------------------------------------------------------ log
    public void log(String msg) {
        String line = "[" + LocalDateTime.now().format(DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm:ss")) + "] [core] " + msg;
        System.out.println(line);
        logBuf.append(line).append('\n');
    }

    public void error(String what, Throwable t) {
        StringWriter sw = new StringWriter();
        t.printStackTrace(new PrintWriter(sw));
        String[] lines = sw.toString().split("\n");
        log("ERROR in " + what + ": " + t + (lines.length > 1 ? " " + lines[1].trim() : "") + " — the game starts anyway");
    }

    void flushLog() {
        try {
            Files.createDirectories(logFile.getParent());
            Files.writeString(logFile, logBuf.toString(), StandardCharsets.UTF_8,
                    java.nio.file.StandardOpenOption.CREATE, java.nio.file.StandardOpenOption.APPEND);
        } catch (IOException ignored) {
        }
    }

    // ------------------------------------------------------------------ state
    @SuppressWarnings("unchecked")
    void loadState() {
        try {
            state = Files.exists(stateFile) ? (Map<String, Object>) Json.parse(Files.readString(stateFile)) : new LinkedHashMap<>();
        } catch (Exception e) {
            log("state.json unreadable, starting fresh: " + e);
            state = new LinkedHashMap<>();
        }
    }

    void saveState() {
        try {
            Files.createDirectories(addon);
            Path tmp = stateFile.resolveSibling("state.json.tmp");
            Files.writeString(tmp, Json.write(state), StandardCharsets.UTF_8);
            Files.move(tmp, stateFile, StandardCopyOption.REPLACE_EXISTING, StandardCopyOption.ATOMIC_MOVE);
        } catch (IOException e) {
            error("saving state.json", e);
        }
    }

    @SuppressWarnings("unchecked")
    public Map<String, Object> section(String name) {
        return (Map<String, Object>) state.computeIfAbsent(name, k -> new LinkedHashMap<>());
    }

    @SuppressWarnings("unchecked")
    public List<Object> list(String name) {
        return (List<Object>) state.computeIfAbsent(name, k -> new ArrayList<>());
    }

    // ------------------------------------------------------------------ files
    public static String md5_12(String s) {
        return hex("MD5", s.getBytes(StandardCharsets.UTF_8)).substring(0, 12);
    }

    public static String sha1(byte[] b) {
        return hex("SHA-1", b);
    }

    private static String hex(String alg, byte[] b) {
        try {
            byte[] d = MessageDigest.getInstance(alg).digest(b);
            StringBuilder sb = new StringBuilder();
            for (byte x : d) sb.append(String.format("%02x", x));
            return sb.toString();
        } catch (Exception e) {
            throw new IllegalStateException(e);
        }
    }

    public String rel(Path p) {
        return mc.relativize(p).toString().replace('\\', '/');
    }

    /** text with \n line ends; eol() tells how to write it back */
    public static String readText(Path p) throws IOException {
        return Files.readString(p, StandardCharsets.UTF_8).replace("\r\n", "\n");
    }

    public static String eol(Path p) throws IOException {
        return Files.readString(p, StandardCharsets.UTF_8).contains("\r\n") ? "\r\n" : "\n";
    }

    /**
     * Write a file we change: the original is copied to prominence-addon/backup/ before our first change (and again
     * when the file was replaced from outside since our last write, e.g. a pack update), for --rollback.
     */
    public void writeChanged(Path p, String textLf, String eol) throws IOException {
        String rel = rel(p);
        Map<String, Object> written = section("written");
        byte[] now = Files.readAllBytes(p);
        Object ours = written.get(rel);
        Path bak = backupDir.resolve(rel);
        if (!Files.exists(bak) || (ours != null && !ours.equals(sha1(now)))) {
            Files.createDirectories(bak.getParent());
            Files.write(bak, now);
            List<Object> backups = list("backups");
            if (!backups.contains(rel)) backups.add(rel);
            log("backup: " + rel);
        }
        byte[] out = textLf.replace("\n", eol).getBytes(StandardCharsets.UTF_8);
        Files.write(p, out);
        written.put(rel, sha1(out));
    }

    /**
     * Put back the original a file had before our first change (from prominence-addon/backup/). Used when a change is
     * language-dependent and the game is not in Russian. Returns false when there is no backup.
     */
    public boolean restoreOriginal(Path p) throws IOException {
        String rel = rel(p);
        Path bak = backupDir.resolve(rel);
        if (!Files.exists(bak)) return false;
        byte[] orig = Files.readAllBytes(bak);
        Files.write(p, orig);
        section("written").put(rel, sha1(orig));
        return true;
    }

    /**
     * The game language: "lang:" from options.txt; without options.txt (first start), the one the pack's default
     * options (yosbr) will apply; otherwise the game default en_us.
     */
    public String gameLanguage() {
        for (String f : new String[]{"options.txt", "config/yosbr/options.txt"}) {
            Path p = mc.resolve(f);
            if (!Files.exists(p)) continue;
            try {
                for (String ln : Files.readAllLines(p, StandardCharsets.UTF_8)) {
                    if (ln.startsWith("lang:")) return ln.substring(5).trim().toLowerCase();
                }
            } catch (IOException e) {
                error("reading " + f, e);
            }
            return "en_us";   // options.txt without a lang line: the game default
        }
        return "en_us";
    }

    /** Russian-only parts on? Decided once per run from config/prominence-addon.json (see {@link Settings}). */
    public boolean russian() {
        return russian;
    }

    boolean russian;

    /** the lite profile (see {@link Settings}): server-compatible, the core changes only client-side things */
    boolean lite;

    // ------------------------------------------------------------------ mods
    private static final Pattern ID = Pattern.compile("\"id\"\\s*:\\s*\"([^\"]+)\"");

    public static String modId(ZipFile z) {
        try {
            ZipEntry e = z.getEntry("fabric.mod.json");
            if (e == null) return null;
            Matcher m = ID.matcher(new String(z.getInputStream(e).readAllBytes(), StandardCharsets.UTF_8));
            return m.find() ? m.group(1) : null;
        } catch (IOException ex) {
            return null;
        }
    }

    /** files in mods/ that packwiz-installer manages (packwiz.json cachedFiles -> cachedLocation) */
    @SuppressWarnings("unchecked")
    public Set<String> packwizFiles() {
        Set<String> out = new HashSet<>();
        try {
            Path pj = mc.resolve("packwiz.json");
            if (Files.exists(pj)) {
                Map<String, Object> j = (Map<String, Object>) Json.parse(Files.readString(pj));
                Map<String, Object> cf = (Map<String, Object>) j.getOrDefault("cachedFiles", Map.of());
                for (Object v : cf.values()) {
                    Object loc = ((Map<String, Object>) v).get("cachedLocation");
                    if (loc != null) out.add(loc.toString().replace('\\', '/'));
                }
            }
        } catch (Exception e) {
            log("packwiz.json unreadable: " + e);
        }
        return out;
    }
}
