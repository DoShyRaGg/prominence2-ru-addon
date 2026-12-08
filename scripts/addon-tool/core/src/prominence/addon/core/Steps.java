package prominence.addon.core;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.DirectoryStream;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardCopyOption;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.stream.Stream;
import java.util.zip.ZipFile;

/** remove-list, config patches, resource pack activation, rollback. */
final class Steps {
    private Steps() {
    }

    // ------------------------------------------------------------------ remove-list
    @SuppressWarnings("unchecked")
    static void removeList(Ctx c) throws IOException {
        Path f = c.addon.resolve("remove-list.json");
        if (!Files.exists(f)) {
            c.log("remove-list: no prominence-addon/remove-list.json, skipped");
            return;
        }
        List<Object> items = (List<Object>) ((Map<String, Object>) Json.parse(Files.readString(f))).get("remove");
        Set<String> ids = new java.util.HashSet<>();
        for (Object o : items) {
            Map<String, Object> m = (Map<String, Object>) o;
            // lite removes only what registers nothing: the rest would make a stock server refuse the player
            if (!c.lite || Boolean.TRUE.equals(m.get("lite"))) ids.add(m.get("modid").toString());
        }
        Set<String> managed = c.packwizFiles();
        Path mods = c.mc.resolve("mods"), off = c.mc.resolve("mods-disabled");
        // mod ids the addon installs itself: another jar with the same id is an older copy of the base pack
        // (fzzy_config 0.7.0, the FTB mods of the CurseForge edition of Prominence)
        Set<String> ours = new java.util.HashSet<>();
        for (String rel : managed) {
            if (!rel.startsWith("mods/") || !rel.endsWith(".jar") || !Files.exists(c.mc.resolve(rel))) continue;
            try (ZipFile z = new ZipFile(c.mc.resolve(rel).toFile())) {
                String id = Ctx.modId(z);
                if (id != null) ours.add(id);
            } catch (IOException ignored) {
            }
        }
        int moved = 0;
        try (DirectoryStream<Path> ds = Files.newDirectoryStream(mods, "*.jar")) {
            for (Path jar : ds) {
                String rel = "mods/" + jar.getFileName();
                if (managed.contains(rel)) continue; // installed by packwiz (e.g. the newer fzzy_config)
                String id;
                try (ZipFile z = new ZipFile(jar.toFile())) {
                    id = Ctx.modId(z);
                } catch (IOException e) {
                    continue;
                }
                if (id == null || (!ids.contains(id) && !ours.contains(id))) continue;
                Files.createDirectories(off);
                Path to = off.resolve(jar.getFileName());
                for (int n = 1; Files.exists(to); n++) to = off.resolve(jar.getFileName() + "." + n);
                Files.move(jar, to);
                c.list("moved").add(c.rel(to) + "<-" + rel);
                c.log("remove-list: moved " + rel + " (" + id + ") to " + c.rel(to));
                moved++;
            }
        }
        // jars moved earlier that this profile (or a newer remove-list) keeps: back to mods/
        int back = 0;
        List<Object> movedList = c.list("moved");
        for (Object o : new ArrayList<>(movedList)) {
            String[] p = o.toString().split("<-");
            Path from = c.mc.resolve(p[0]), to = c.mc.resolve(p[1]);
            if (!Files.exists(from)) {
                movedList.remove(o); // deleted by the player
                continue;
            }
            String id;
            try (ZipFile z = new ZipFile(from.toFile())) {
                id = Ctx.modId(z);
            } catch (IOException e) {
                continue;
            }
            if (id == null || ids.contains(id) || ours.contains(id) || Files.exists(to)) continue;
            Files.move(from, to);
            movedList.remove(o);
            c.log("remove-list: " + p[1] + " (" + id + ") back from " + p[0] + (c.lite ? " (kept in the lite profile)" : ""));
            back++;
        }
        c.log("remove-list: " + moved + " jar moved" + (back > 0 ? ", " + back + " put back" : "") + (moved + back == 0 ? " (nothing to do)" : ""));
    }

    /**
     * Lite profile: quest and skill files go back to the base pack's text (the full profile writes translation keys
     * into them; in lite the perf-fixes mixins translate by a hash of the English, so the files stay original). The
     * patch records of those files are cleared, so a switch back to full applies them again.
     */
    static void restoreFullOnly(Ctx c) throws IOException {
        Map<String, Object> done = c.section("patches");
        int restored = 0;
        for (Object o : new ArrayList<>(c.list("backups"))) {
            String rel = o.toString();
            if (!rel.startsWith("config/ftbquests/") && !rel.startsWith("config/puffish_skills/")) continue;
            Path f = c.mc.resolve(rel), bak = c.backupDir.resolve(rel);
            if (!Files.exists(f) || !Files.exists(bak)) continue;
            if (!java.util.Arrays.equals(Files.readAllBytes(f), Files.readAllBytes(bak)) && c.restoreOriginal(f)) restored++;
            done.keySet().removeIf(k -> k.startsWith(rel + "#"));
        }
        // packwiz deletes the full profile's files but leaves their folders (the gun skill trees): drop the empty ones
        int dirs = 0;
        for (String d : new String[] {"config/puffish_skills/categories", "config/ftbquests/quests/chapters"}) {
            Path root = c.mc.resolve(d);
            if (!Files.isDirectory(root)) continue;
            try (DirectoryStream<Path> ds = Files.newDirectoryStream(root)) {
                for (Path sub : ds) {
                    if (!Files.isDirectory(sub)) continue;
                    try (Stream<Path> in = Files.list(sub)) {
                        if (in.findAny().isPresent()) continue;
                    }
                    Files.delete(sub);
                    dirs++;
                }
            }
        }
        c.log("lite: " + (restored == 0 ? "quest and skill files already original" : restored + " quest/skill files put back to the base pack's text")
                + (dirs > 0 ? ", " + dirs + " empty folders of the full profile removed" : ""));
    }

    // ------------------------------------------------------------------ config patches
    /** hunk = exact old lines -> new lines; applied once; skipped when the old text is gone (the player changed it) */
    @SuppressWarnings("unchecked")
    static void patches(Ctx c, String phase) throws IOException {
        Path f = c.addon.resolve("patches.json");
        if (!Files.exists(f)) {
            c.log("patches: no prominence-addon/patches.json, skipped");
            return;
        }
        Map<String, Object> done = c.section("patches");
        int applied = 0, already = 0, skipped = 0, missing = 0, undone = 0;
        for (Object o : (List<Object>) ((Map<String, Object>) Json.parse(Files.readString(f))).get("patches")) {
            Map<String, Object> p = (Map<String, Object>) o;
            if (!phase.equals(String.valueOf(p.getOrDefault("after", "configs")))) continue;
            String rel = p.get("file").toString();
            Path file = c.mc.resolve(rel);
            if (c.lite && !Boolean.TRUE.equals(p.get("lite"))) { // a gameplay/server config: not in lite, undo it
                if (Files.exists(file)) undone += unapply(c, p, rel, file, done);
                continue;
            }
            if (!Files.exists(file)) {
                missing++;
                c.log("patches: " + rel + " does not exist yet (mod not run once?), will retry next launch");
                continue;
            }
            String text = Ctx.readText(file), eol = Ctx.eol(file), orig = text;
            if (p.containsKey("kv")) { // key:value lines (options.txt): set only where the old value is still there
                List<String> lines = new ArrayList<>(List.of(text.split("\n", -1)));
                for (Object ko : (List<Object>) p.get("kv")) {
                    Map<String, Object> op = (Map<String, Object>) ko;
                    String key = op.get("key").toString(), id = rel + "#" + key;
                    Object ov = op.get("old"), nv = op.get("new");
                    if (Boolean.TRUE.equals(op.get("retire"))) { // a change we no longer make: undo it where we made it
                        Object was = done.get(id);
                        if ("retired".equals(was)) {
                            already++;
                            continue;
                        }
                        int at = -1;
                        for (int k = 0; k < lines.size(); k++) if (lines.get(k).startsWith(key + ":")) at = k;
                        String cur = at < 0 ? null : lines.get(at).substring(key.length() + 1);
                        if ("applied".equals(was) && at >= 0 && java.util.Objects.equals(cur, String.valueOf(nv)) && ov != null) {
                            lines.set(at, key + ":" + ov);
                            applied++;
                            c.log("patches: " + rel + ": " + key + " back to " + ov + " (the addon no longer changes it)");
                        }
                        done.put(id, "retired");
                        continue;
                    }
                    if (done.containsKey(id)) {
                        already++;
                        continue;
                    }
                    int at = -1;
                    for (int k = 0; k < lines.size(); k++) if (lines.get(k).startsWith(key + ":")) at = k;
                    String cur = at < 0 ? null : lines.get(at).substring(key.length() + 1);
                    if (java.util.Objects.equals(cur, nv == null ? null : nv.toString())) {
                        done.put(id, "already");
                        already++;
                    } else if (java.util.Objects.equals(cur, ov == null ? null : ov.toString())) {
                        if (nv == null) lines.remove(at);
                        else if (at < 0) lines.add(lines.isEmpty() || !lines.get(lines.size() - 1).isEmpty() ? lines.size() : lines.size() - 1, key + ":" + nv);
                        else lines.set(at, key + ":" + nv);
                        done.put(id, "applied");
                        applied++;
                    } else {
                        done.put(id, "skipped");
                        skipped++;
                        c.log("patches: " + rel + ": " + key + " left as is, the player changed it");
                    }
                }
                text = String.join("\n", lines);
            } else if (p.containsKey("json_list_insert")) {
                String id = rel + "#insert";
                if (done.containsKey(id)) {
                    already++;
                    continue;
                }
                Map<String, Object> op = (Map<String, Object>) p.get("json_list_insert");
                Map<String, Object> j = (Map<String, Object>) Json.parse(text);
                Object cur = j;
                for (Object k : (List<Object>) op.get("path")) cur = ((Map<String, Object>) cur).get(k.toString());
                List<Object> list = (List<Object>) cur;
                List<Object> vals = (List<Object>) op.get("values");
                if (list.containsAll(vals)) {
                    done.put(id, "already");
                    already++;
                    continue;
                }
                int at = list.indexOf(op.get("after"));
                List<Object> add = new ArrayList<>();
                for (Object v : vals) if (!list.contains(v)) add.add(v);
                list.addAll(at < 0 ? list.size() : at + 1, add);
                text = Json.write(j);
                done.put(id, "applied");
                applied++;
                c.log("patches: " + rel + ": inserted " + add);
            } else {
                List<Object> hunks = (List<Object>) p.get("hunks");
                for (int i = 0; i < hunks.size(); i++) {
                    String id = rel + "#" + i;
                    if (done.containsKey(id)) {
                        already++;
                        continue;
                    }
                    Map<String, Object> h = (Map<String, Object>) hunks.get(i);
                    String old = h.get("old").toString(), neu = h.get("new").toString();
                    int n = count(text, old);
                    // insertion (new contains old): done when new is there; otherwise apply when old is there exactly once
                    boolean isDone = neu.contains(old) ? text.contains(neu) : n == 0 && text.contains(neu);
                    if (isDone) {
                        done.put(id, "already");
                        already++;
                    } else if (n == 1) {
                        text = text.replace(old, neu);
                        done.put(id, "applied");
                        applied++;
                    } else {
                        done.put(id, "skipped");
                        skipped++;
                        String first = old.strip().split("\n")[0];
                        c.log("patches: " + rel + ": left as is, the value was changed by the player or the file differs ("
                                + (first.length() > 70 ? first.substring(0, 70) + "…" : first) + ")");
                    }
                }
            }
            if (!text.equals(orig)) c.writeChanged(file, text, eol);
        }
        c.log("patches (" + phase + "): applied " + applied + ", already done " + already + ", left to the player " + skipped
                + (missing > 0 ? ", files not created yet " + missing : "") + (undone > 0 ? ", undone (not in the lite profile) " + undone : ""));
    }

    /** undo the changes of one patch entry recorded as applied; its records are cleared (a later full run applies it again) */
    @SuppressWarnings("unchecked")
    private static int unapply(Ctx c, Map<String, Object> p, String rel, Path file, Map<String, Object> done) throws IOException {
        if (done.keySet().stream().noneMatch(k -> k.startsWith(rel + "#"))) return 0;
        String text = Ctx.readText(file), eol = Ctx.eol(file), orig = text;
        int n = 0;
        if (p.containsKey("kv")) {
            List<String> lines = new ArrayList<>(List.of(text.split("\n", -1)));
            for (Object ko : (List<Object>) p.get("kv")) {
                Map<String, Object> op = (Map<String, Object>) ko;
                String key = op.get("key").toString();
                Object ov = op.get("old"), nv = op.get("new");
                if (!"applied".equals(done.remove(rel + "#" + key))) continue;
                for (int k = 0; k < lines.size(); k++) {
                    if (!lines.get(k).startsWith(key + ":") || !lines.get(k).substring(key.length() + 1).equals(String.valueOf(nv))) continue;
                    if (ov == null) lines.remove(k);
                    else lines.set(k, key + ":" + ov);
                    n++;
                    break;
                }
            }
            text = String.join("\n", lines);
        } else if (p.containsKey("json_list_insert")) {
            if ("applied".equals(done.remove(rel + "#insert"))) {
                Map<String, Object> op = (Map<String, Object>) p.get("json_list_insert");
                Map<String, Object> j = (Map<String, Object>) Json.parse(text);
                Object cur = j;
                for (Object k : (List<Object>) op.get("path")) cur = ((Map<String, Object>) cur).get(k.toString());
                if (((List<Object>) cur).removeAll((List<Object>) op.get("values"))) {
                    text = Json.write(j);
                    n++;
                }
            }
        } else {
            List<Object> hunks = (List<Object>) p.get("hunks");
            for (int i = 0; i < hunks.size(); i++) {
                if (!"applied".equals(done.remove(rel + "#" + i))) continue;
                Map<String, Object> h = (Map<String, Object>) hunks.get(i);
                String old = h.get("old").toString(), neu = h.get("new").toString();
                if (count(text, neu) == 1) {
                    text = text.replace(neu, old);
                    n++;
                } else {
                    c.log("patches: " + rel + ": could not undo a change (the player edited it), left as is");
                }
            }
        }
        done.keySet().removeIf(k -> k.startsWith(rel + "#"));
        if (!text.equals(orig)) c.writeChanged(file, text, eol);
        if (n > 0) c.log("patches: " + rel + ": " + n + " change(s) undone (not in the lite profile)");
        return n;
    }

    private static int count(String s, String sub) {
        int n = 0;
        for (int k = s.indexOf(sub); k >= 0; k = s.indexOf(sub, k + 1)) n++;
        return n;
    }

    // ------------------------------------------------------------------ resource packs on
    /** once: our packs at the top of options.txt (or of the yosbr default when the game never ran) */
    static void packs(Ctx c, List<String> want) throws IOException {
        if (Boolean.TRUE.equals(c.state.get("packsEnabled"))) return;
        Path opt = c.mc.resolve("options.txt");
        if (!Files.exists(opt)) opt = c.mc.resolve("config/yosbr/options.txt");
        if (!Files.exists(opt)) {
            c.log("packs: no options.txt yet, will retry next launch");
            return;
        }
        String text = Ctx.readText(opt), eol = Ctx.eol(opt);
        StringBuilder out = new StringBuilder();
        boolean found = false;
        List<String> added = new ArrayList<>();
        for (String line : text.split("\n", -1)) {
            if (line.startsWith("resourcePacks:")) {
                found = true;
                @SuppressWarnings("unchecked")
                List<Object> l = (List<Object>) Json.parse(line.substring("resourcePacks:".length()));
                for (String w : want) {
                    if (!l.contains(w)) {
                        l.add(w);
                        added.add(w);
                    }
                }
                StringBuilder sb = new StringBuilder("resourcePacks:[");
                for (int i = 0; i < l.size(); i++) sb.append(i > 0 ? "," : "").append(Json.quote(l.get(i).toString()));
                line = sb.append(']').toString();
            }
            out.append(line).append('\n');
        }
        String res = out.substring(0, out.length() - 1);
        if (!found) {
            c.log("packs: " + c.rel(opt) + " has no resourcePacks line, will retry next launch");
            return;
        }
        if (!added.isEmpty()) c.writeChanged(opt, res, eol);
        c.state.put("packsEnabled", true);
        c.log("packs: " + (added.isEmpty() ? "already on" : "turned on " + added) + " in " + c.rel(opt));
    }

    /**
     * A resource pack that only the Russian mode uses (AE2/ExtendedAE guides: AE2 15 has no language folders for its
     * guide pages, so Russian pages replace the English ones for every language). Turned on or off in options.txt only
     * when the mode differs from the one applied last time, so a player who toggles the pack by hand keeps that choice
     * until the mode changes again. Placed right after {@code after} when that pack is on the list.
     */
    static void languagePack(Ctx c, String pack, String after) throws IOException {
        Map<String, Object> done = c.section("languagePacks");
        boolean want = c.russian();
        if (Boolean.valueOf(want).equals(done.get(pack))) return;
        if (want && !Files.isDirectory(c.mc.resolve("resourcepacks").resolve(pack.substring("file/".length())))) {
            c.log("packs: " + pack + " is not installed yet, will retry next launch");
            return;
        }
        Path opt = c.mc.resolve("options.txt");
        if (!Files.exists(opt)) opt = c.mc.resolve("config/yosbr/options.txt");
        if (!Files.exists(opt)) {
            c.log("packs: no options.txt yet, will retry next launch");
            return;
        }
        String text = Ctx.readText(opt), eol = Ctx.eol(opt);
        String[] lines = text.split("\n", -1);
        boolean found = false, changed = false;
        for (int i = 0; i < lines.length; i++) {
            if (!lines[i].startsWith("resourcePacks:")) continue;
            found = true;
            @SuppressWarnings("unchecked")
            List<Object> l = (List<Object>) Json.parse(lines[i].substring("resourcePacks:".length()));
            if (want && !l.contains(pack)) {
                int at = l.indexOf(after);
                l.add(at < 0 ? l.size() : at + 1, pack);
                changed = true;
            } else if (!want && l.contains(pack)) {
                l.remove(pack);
                changed = true;
            }
            StringBuilder sb = new StringBuilder("resourcePacks:[");
            for (int k = 0; k < l.size(); k++) sb.append(k > 0 ? "," : "").append(Json.quote(l.get(k).toString()));
            lines[i] = sb.append(']').toString();
        }
        if (!found) {
            c.log("packs: " + c.rel(opt) + " has no resourcePacks line, will retry next launch");
            return;
        }
        if (changed) c.writeChanged(opt, String.join("\n", lines), eol);
        done.put(pack, want);
        c.log("packs: " + pack + (want ? " on" : " off") + (changed ? "" : " (already)") + " in " + c.rel(opt));
    }

    // ------------------------------------------------------------------ rollback / uninstall
    static void rollback(Ctx c, boolean uninstall) throws IOException {
        int restored = 0, back = 0;
        for (Object o : new ArrayList<>(c.list("backups"))) {
            String rel = o.toString();
            Path bak = c.backupDir.resolve(rel);
            if (Files.exists(bak)) {
                Files.createDirectories(c.mc.resolve(rel).getParent());
                Files.copy(bak, c.mc.resolve(rel), StandardCopyOption.REPLACE_EXISTING);
                restored++;
            }
        }
        for (Object o : new ArrayList<>(c.list("moved"))) {
            String[] p = o.toString().split("<-");
            Path from = c.mc.resolve(p[0]), to = c.mc.resolve(p[1]);
            if (Files.exists(from) && !Files.exists(to)) {
                Files.move(from, to);
                back++;
            }
        }
        deleteTree(c.mc.resolve("resourcepacks/Prominence_RU_local"));
        Files.deleteIfExists(c.mc.resolve("config/paxi/datapacks/Prominence_RU_local.zip"));
        Files.deleteIfExists(c.mc.resolve("config/paxi/datapacks/Prominence_tacz_balance_local.zip"));
        int parked = 0;
        if (uninstall) {
            Path park = c.addon.resolve("uninstalled");
            for (String rel : c.packwizFiles()) {
                Path f = c.mc.resolve(rel);
                if (Files.exists(f) && !rel.startsWith("prominence-addon/")) {
                    Path t = park.resolve(rel);
                    Files.createDirectories(t.getParent());
                    Files.move(f, t, StandardCopyOption.REPLACE_EXISTING);
                    parked++;
                }
            }
            Files.deleteIfExists(c.mc.resolve("packwiz.json"));
        }
        c.state.clear();
        c.state.put("disabled", true);
        c.log((uninstall ? "uninstall" : "rollback") + ": restored " + restored + " files from prominence-addon/backup, returned "
                + back + " jars from mods-disabled" + (uninstall ? ", moved " + parked + " addon files to prominence-addon/uninstalled" : "")
                + ". The addon stays off until '--enable' (or remove the pre-launch command).");
    }

    static void deleteTree(Path p) throws IOException {
        if (!Files.exists(p)) return;
        try (Stream<Path> s = Files.walk(p)) {
            for (Path x : s.sorted(java.util.Comparator.reverseOrder()).toList()) Files.delete(x);
        }
    }

    static void writeLocalLang(Ctx c, Map<String, Object> en) throws IOException {
        Path root = c.mc.resolve("resourcepacks/Prominence_RU_local");
        Files.createDirectories(root.resolve("assets/prominence_local/lang"));
        Files.writeString(root.resolve("pack.mcmeta"), "{\"pack\":{\"pack_format\":15,\"description\":"
                + Json.quote("§6Prominence II §f— English strings of quests, menus and books (made by the addon installer)") + "}}\n", StandardCharsets.UTF_8);
        // FancyMenu's "local" placeholder goes through I18n.get = String.format: '%' (also in its %n% line breaks) must be '%%';
        // Patchouli book names/landing texts go through Component.translatable, where '%' starts an argument too.
        // en_harvest.json keeps the player's text as it was; only the language file gets the escaping.
        Map<String, Object> out = new java.util.LinkedHashMap<>();
        for (Map.Entry<String, Object> e : en.entrySet()) {
            Object v = e.getValue();
            boolean escape = e.getKey().startsWith("prominence.menu.") || e.getKey().startsWith("prominence.book.");
            out.put(e.getKey(), escape && v instanceof String s ? s.replace("%", "%%") : v);
        }
        Files.writeString(root.resolve("assets/prominence_local/lang/en_us.json"), Json.write(out), StandardCharsets.UTF_8);
    }
}
