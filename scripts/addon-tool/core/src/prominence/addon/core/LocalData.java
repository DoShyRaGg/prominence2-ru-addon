package prominence.addon.core;

import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;
import java.nio.file.DirectoryStream;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.zip.ZipEntry;
import java.util.zip.ZipFile;
import java.util.zip.ZipInputStream;
import java.util.zip.ZipOutputStream;

/**
 * Books in structures and loot tables, NPC dialogue, mini-boss names: the files are read from the player's own mod
 * jars, strings whose md5 is in data_i18n.json "direct" are replaced by Russian (string lists such as book pages as a
 * whole: key "L" + md5 of the pages joined by \0), our own additions ("puts": lore books in empty lecterns/chests) are
 * placed, and the results go into config/paxi/datapacks/Prominence_RU_local.zip (made on the player's machine).
 * Rebuilt only when the mod jars or data_i18n.json change.
 */
final class LocalData {
    private final Ctx c;
    private Map<String, Object> direct;
    int replaced, added, addSkipped;
    final List<String> skippedAt = new ArrayList<>();
    private String current = "";

    LocalData(Ctx c) {
        this.c = c;
    }

    @SuppressWarnings("unchecked")
    void run(Map<String, Object> data) throws IOException {
        direct = (Map<String, Object>) data.get("direct");
        List<Object> targets = (List<Object>) data.get("targets");
        Map<String, List<Path>> jarsById = jarsById();
        Path out = c.mc.resolve("config/paxi/datapacks/Prominence_RU_local.zip");
        // inputs: the jars we read + the data file
        StringBuilder sig = new StringBuilder(Ctx.sha1(Json.write(data).getBytes(StandardCharsets.UTF_8)));
        for (Object o : targets) {
            String id = ((Map<String, Object>) o).get("modid").toString();
            for (Path j : jarsById.getOrDefault(id, List.of())) sig.append('|').append(j.getFileName()).append(':').append(Files.size(j));
        }
        String inputs = Ctx.sha1(sig.toString().getBytes(StandardCharsets.UTF_8));
        if (inputs.equals(c.state.get("localDataInputs")) && Files.exists(out)) {
            c.log("books/data: up to date (" + c.rel(out) + ")");
            return;
        }
        int done = 0, missing = 0;
        Files.createDirectories(out.getParent());
        Path tmp = out.resolveSibling("Prominence_RU_local.zip.tmp");
        try (ZipOutputStream zo = new ZipOutputStream(Files.newOutputStream(tmp))) {
            zo.putNextEntry(new ZipEntry("pack.mcmeta"));
            zo.write(("{\"pack\":{\"pack_format\":15,\"description\":"
                    + Json.quote("Prominence II — русские книги и тексты (создано у вас установщиком аддона из файлов ваших модов)") + "}}\n")
                    .getBytes(StandardCharsets.UTF_8));
            zo.closeEntry();
            for (Object o : targets) {
                Map<String, Object> t = (Map<String, Object>) o;
                String id = t.get("modid").toString(), path = t.get("path").toString();
                byte[] raw = read(jarsById.getOrDefault(id, List.of()), path);
                if (raw == null) {
                    missing++;
                    continue;
                }
                current = path;
                List<Object> puts = (List<Object>) t.getOrDefault("puts", List.of());
                byte[] res;
                if ("nbt".equals(t.get("kind"))) {
                    Nbt.Root r = Nbt.read(raw);
                    Nbt.Tag tag = nbt(r.tag());
                    for (Object p : puts) putNbt(tag, (Map<String, Object>) p);
                    res = Nbt.write(new Nbt.Root(r.name(), tag, r.gzip()));
                } else {
                    Object j = json(Json.parse(new String(raw, StandardCharsets.UTF_8)));
                    for (Object p : puts) putJson(j, (Map<String, Object>) p);
                    res = Json.write(j).getBytes(StandardCharsets.UTF_8);
                }
                zo.putNextEntry(new ZipEntry(path));
                zo.write(res);
                zo.closeEntry();
                done++;
            }
        }
        Files.move(tmp, out, java.nio.file.StandardCopyOption.REPLACE_EXISTING);
        c.state.put("localDataInputs", inputs);
        c.log("books/data: " + done + " files into " + c.rel(out) + "; " + replaced + " texts replaced by hash, " + added
                + " of our books/fields added" + (addSkipped > 0 ? ", " + addSkipped + " additions skipped (place changed): " + skippedAt : "")
                + (missing > 0 ? ", " + missing + " files not found in your mods (other mod version?)" : ""));
    }

    private Map<String, List<Path>> jarsById() throws IOException {
        Map<String, List<Path>> m = new HashMap<>();
        try (DirectoryStream<Path> ds = Files.newDirectoryStream(c.mc.resolve("mods"), "*.jar")) {
            for (Path j : ds) {
                try (ZipFile z = new ZipFile(j.toFile())) {
                    String id = Ctx.modId(z);
                    if (id != null) m.computeIfAbsent(id, k -> new ArrayList<>()).add(j);
                    // nested jars (jar-in-jar) are searched by read()
                    java.util.Enumeration<? extends ZipEntry> en = z.entries();
                    while (en.hasMoreElements()) {
                        ZipEntry e = en.nextElement();
                        if (e.getName().startsWith("META-INF/jars/") && e.getName().endsWith(".jar")) {
                            String inner = innerId(z, e);
                            if (inner != null) m.computeIfAbsent(inner, k -> new ArrayList<>()).add(j);
                        }
                    }
                } catch (IOException ignored) {
                }
            }
        }
        return m;
    }

    private static String innerId(ZipFile z, ZipEntry e) throws IOException {
        try (ZipInputStream zi = new ZipInputStream(z.getInputStream(e))) {
            for (ZipEntry x; (x = zi.getNextEntry()) != null; ) {
                if (x.getName().equals("fabric.mod.json")) {
                    java.util.regex.Matcher m = java.util.regex.Pattern.compile("\"id\"\\s*:\\s*\"([^\"]+)\"")
                            .matcher(new String(zi.readAllBytes(), StandardCharsets.UTF_8));
                    return m.find() ? m.group(1) : null;
                }
            }
        }
        return null;
    }

    private static byte[] read(List<Path> jars, String path) throws IOException {
        for (Path j : jars) {
            try (ZipFile z = new ZipFile(j.toFile())) {
                ZipEntry e = z.getEntry(path);
                if (e != null) return z.getInputStream(e).readAllBytes();
                java.util.Enumeration<? extends ZipEntry> en = z.entries();
                while (en.hasMoreElements()) {
                    ZipEntry n = en.nextElement();
                    if (!n.getName().startsWith("META-INF/jars/") || !n.getName().endsWith(".jar")) continue;
                    try (ZipInputStream zi = new ZipInputStream(z.getInputStream(n))) {
                        for (ZipEntry x; (x = zi.getNextEntry()) != null; ) {
                            if (x.getName().equals(path)) return readAll(zi);
                        }
                    }
                }
            }
        }
        return null;
    }

    private static byte[] readAll(InputStream in) throws IOException {
        ByteArrayOutputStream b = new ByteArrayOutputStream();
        in.transferTo(b);
        return b.toByteArray();
    }

    // ------------------------------------------------------------------ replacement
    private String str(String s) {
        Object ru = direct.get(Ctx.md5_12(s));
        if (ru != null) {
            replaced++;
            return ru.toString();
        }
        return s;
    }

    @SuppressWarnings("unchecked")
    private List<Object> strList(List<Object> l) {
        List<String> ss = new ArrayList<>();
        for (Object o : l) ss.add(o.toString());
        Object ru = direct.get("L" + Ctx.md5_12(String.join("\0", ss)));
        if (ru != null) {
            replaced++;
            return new ArrayList<>((List<Object>) ru);
        }
        return null;
    }

    @SuppressWarnings("unchecked")
    private Nbt.Tag nbt(Nbt.Tag t) {
        switch (t.type()) {
            case Nbt.STRING:
                return new Nbt.Tag(Nbt.STRING, str((String) t.value()));
            case Nbt.LIST: {
                Nbt.TagList l = (Nbt.TagList) t.value();
                if (l.elementType() == Nbt.STRING) {
                    List<Object> whole = strList(l.items());
                    if (whole != null) return new Nbt.Tag(Nbt.LIST, new Nbt.TagList(Nbt.STRING, whole));
                }
                List<Object> items = new ArrayList<>();
                for (Object o : l.items()) items.add(nbt(new Nbt.Tag(l.elementType(), o)).value());
                return new Nbt.Tag(Nbt.LIST, new Nbt.TagList(l.elementType(), items));
            }
            case Nbt.COMPOUND: {
                List<Nbt.Entry> out = new ArrayList<>();
                for (Nbt.Entry e : (List<Nbt.Entry>) t.value()) out.add(new Nbt.Entry(e.name(), nbt(e.tag())));
                return new Nbt.Tag(Nbt.COMPOUND, out);
            }
            default:
                return t;
        }
    }

    @SuppressWarnings("unchecked")
    private Object json(Object o) {
        if (o instanceof String s) return str(s);
        if (o instanceof List<?> l) {
            if (!l.isEmpty() && l.stream().allMatch(x -> x instanceof String)) {
                List<Object> whole = strList((List<Object>) l);
                if (whole != null) return whole;
            }
            List<Object> out = new ArrayList<>();
            for (Object x : l) out.add(json(x));
            return out;
        }
        if (o instanceof Map<?, ?> m) {
            Map<String, Object> out = new LinkedHashMap<>();
            for (Map.Entry<String, Object> e : ((Map<String, Object>) m).entrySet()) out.put(e.getKey(), json(e.getValue()));
            return out;
        }
        return o;
    }

    // ------------------------------------------------------------------ our additions
    /** path segments: compound key (String) / list index (Num) / {name: value} = the list element whose tag `name` equals value */
    @SuppressWarnings("unchecked")
    private void putNbt(Nbt.Tag root, Map<String, Object> put) {
        List<Object> path = (List<Object>) put.get("path");
        Nbt.Tag cur = root;
        int last = put.containsKey("match") ? path.size() : path.size() - 1;
        for (int k = 0; k < last && cur != null; k++) cur = step(cur, path.get(k));
        Nbt.Tag val = Nbt.fromJson(put.get("nbt"));
        if (cur == null) {
            skip(put, "path not found");
            return;
        }
        if (put.containsKey("match")) { // add a list element (e.g. a book in a chest slot) unless that slot is taken
            if (cur.type() != Nbt.LIST) {
                addSkipped++;
                return;
            }
            Nbt.TagList l = (Nbt.TagList) cur.value();
            Map.Entry<String, Object> mt = ((Map<String, Object>) put.get("match")).entrySet().iterator().next();
            for (Object it : l.items()) {
                if (matches(new Nbt.Tag(Nbt.COMPOUND, it), mt)) {
                    skip(put, "slot taken");
                    return;
                }
            }
            List<Object> items = l.items();
            if (l.elementType() != Nbt.COMPOUND && !items.isEmpty()) {
                addSkipped++;
                return;
            }
            List<Object> copy = new ArrayList<>(items);
            copy.add(val.value());
            replaceValue(root, path, new Nbt.Tag(Nbt.LIST, new Nbt.TagList(Nbt.COMPOUND, copy)));
            added++;
            return;
        }
        if (cur.type() != Nbt.COMPOUND) {
            addSkipped++;
            return;
        }
        String key = path.get(path.size() - 1).toString();
        List<Nbt.Entry> entries = (List<Nbt.Entry>) cur.value();
        for (Nbt.Entry e : entries) {
            if (e.name().equals(key)) {
                skip(put, "already has " + key); // the mod has something there now: leave it
                return;
            }
        }
        entries.add(new Nbt.Entry(key, val));
        added++;
    }

    private void skip(Map<String, Object> put, String why) {
        addSkipped++;
        if (skippedAt.size() < 6) skippedAt.add(current + " " + put.get("path") + " " + why);
    }

    @SuppressWarnings("unchecked")
    private static Nbt.Tag step(Nbt.Tag cur, Object seg) {
        if (seg instanceof String s) return Nbt.get(cur, s);
        if (cur.type() != Nbt.LIST) return null;
        Nbt.TagList l = (Nbt.TagList) cur.value();
        if (seg instanceof Json.Num n) {
            int i = Integer.parseInt(n.text());
            return i < l.items().size() ? new Nbt.Tag(l.elementType(), l.items().get(i)) : null;
        }
        Map.Entry<String, Object> mt = ((Map<String, Object>) seg).entrySet().iterator().next();
        for (Object it : l.items()) {
            Nbt.Tag t = new Nbt.Tag(l.elementType(), it);
            if (matches(t, mt)) return t;
        }
        return null;
    }

    /** list elements are matched by a tag: pos/blockPos [x,y,z] or Slot n */
    @SuppressWarnings("unchecked")
    private static boolean matches(Nbt.Tag compound, Map.Entry<String, Object> mt) {
        Nbt.Tag v = Nbt.get(compound, mt.getKey());
        if (v == null) return false;
        Object want = mt.getValue();
        if (want instanceof List<?> wl && v.type() == Nbt.LIST) {
            List<Object> have = ((Nbt.TagList) v.value()).items();
            if (have.size() != wl.size()) return false;
            for (int k = 0; k < wl.size(); k++) {
                if (!String.valueOf(have.get(k)).equals(wl.get(k).toString())) return false;
            }
            return true;
        }
        return String.valueOf(v.value()).equals(want.toString());
    }

    /** lists of compounds are records: swap the list at `path` in its parent compound */
    @SuppressWarnings("unchecked")
    private static void replaceValue(Nbt.Tag root, List<Object> path, Nbt.Tag val) {
        Nbt.Tag parent = root;
        for (int k = 0; k < path.size() - 1 && parent != null; k++) parent = step(parent, path.get(k));
        if (parent == null || parent.type() != Nbt.COMPOUND) return;
        List<Nbt.Entry> entries = (List<Nbt.Entry>) parent.value();
        String key = path.get(path.size() - 1).toString();
        for (int k = 0; k < entries.size(); k++) {
            if (entries.get(k).name().equals(key)) entries.set(k, new Nbt.Entry(key, val));
        }
    }

    @SuppressWarnings("unchecked")
    private void putJson(Object root, Map<String, Object> put) {
        List<Object> path = (List<Object>) put.get("path");
        Object cur = root;
        for (int k = 0; k < path.size() - 1 && cur != null; k++) {
            Object seg = path.get(k);
            if (cur instanceof Map<?, ?> m && seg instanceof String s) cur = m.get(s);
            else if (cur instanceof List<?> l && seg instanceof Json.Num n) cur = l.get(Integer.parseInt(n.text()));
            else cur = null;
        }
        String key = path.get(path.size() - 1).toString();
        if (cur instanceof Map<?, ?> m && !m.containsKey(key)) {
            ((Map<String, Object>) cur).put(key, put.get("json"));
            added++;
        } else {
            addSkipped++;
        }
    }
}
