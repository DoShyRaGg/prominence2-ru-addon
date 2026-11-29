package prominence.addon.core;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;

/**
 * Key preset (prominence-addon/keys.json, scripts/gen_keys.py): once per key, "to" is set only where the player still
 * has the pack default "from"; a key the player rebound is left alone, and so is a preset key whose target binding the
 * player already gave to another action. Every change and every skip goes to the log.
 * yosbr copies config/yosbr/options.txt only when options.txt does not exist (players start the original pack first,
 * so it never does for them): options.txt is the file; the yosbr default is filled only before the very first start.
 */
final class Keys {
    private static final String UNBOUND = "key.keyboard.unknown";

    private Keys() {
    }

    @SuppressWarnings("unchecked")
    static void run(Ctx c) throws IOException {
        Path f = c.addon.resolve("keys.json");
        if (!Files.exists(f)) {
            c.log("keys: no prominence-addon/keys.json, skipped");
            return;
        }
        Map<String, Object> j = (Map<String, Object>) Json.parse(Files.readString(f));
        List<Object> preset = (List<Object>) j.get("keys");
        Map<String, Object> defaults = (Map<String, Object>) j.getOrDefault("defaults", Map.of());
        Map<String, Object> done = c.section("keys");
        Map<String, String> ours = new java.util.HashMap<>();
        int pending = 0;
        for (Object o : preset) {
            Map<String, Object> p = (Map<String, Object>) o;
            ours.put(p.get("key").toString(), p.get("to").toString());
            if (!done.containsKey(p.get("key").toString())) pending++;
        }
        if (pending == 0) return;   // the whole preset was handled on an earlier launch

        Path opt = c.mc.resolve("options.txt");
        boolean firstStart = !Files.exists(opt);
        if (firstStart) opt = c.mc.resolve("config/yosbr/options.txt");
        if (!Files.exists(opt)) {
            c.log("keys: no options.txt yet, will retry next launch");
            return;
        }
        String text = Ctx.readText(opt), eol = Ctx.eol(opt);
        List<String> lines = new ArrayList<>(List.of(text.split("\n", -1)));
        int applied = 0, already = 0, skipped = 0;
        for (Object o : preset) {
            Map<String, Object> p = (Map<String, Object>) o;
            String key = p.get("key").toString(), from = p.get("from").toString(), to = p.get("to").toString();
            if (done.containsKey(key)) continue;
            int at = find(lines, key);
            String cur = at < 0 ? from : lines.get(at).substring(("key_" + key + ":").length()); // no line = mod default
            String verdict;
            if (cur.equals(to)) {
                verdict = "already";
                already++;
            } else if (!cur.equals(from)) {
                verdict = "skipped";
                skipped++;
                c.log("keys: " + key + " left as " + cur + " (the player rebound it; the addon would set " + to + ")");
            } else {
                String taken = takenByPlayer(lines, defaults, ours, key, to);
                if (taken != null) {
                    verdict = "skipped";
                    skipped++;
                    c.log("keys: " + key + " left as " + cur + ": " + to + " is the player's binding for " + taken);
                } else {
                    String line = "key_" + key + ":" + to;
                    if (at >= 0) lines.set(at, line);
                    else lines.add(lines.isEmpty() || !lines.get(lines.size() - 1).isEmpty() ? lines.size() : lines.size() - 1, line);
                    verdict = "applied";
                    applied++;
                    c.log("keys: " + key + ": " + cur + " -> " + to + " (" + p.getOrDefault("why", "") + ")");
                }
            }
            // before the first start the yosbr file is only a default: check again against options.txt next launch
            if (!firstStart) done.put(key, verdict);
        }
        if (applied > 0) c.writeChanged(opt, String.join("\n", lines), eol);
        c.log("keys (" + c.rel(opt) + "): changed " + applied + ", already set " + already + ", left to the player " + skipped
                + (firstStart ? "; the game has not run yet, checked again next launch" : ""));
    }

    private static int find(List<String> lines, String key) {
        String pre = "key_" + key + ":";
        int at = -1;
        for (int k = 0; k < lines.size(); k++) if (lines.get(k).startsWith(pre)) at = k;
        return at;
    }

    /** another action the player put on {@code to} by hand (its value is not its pack default), or null */
    private static String takenByPlayer(List<String> lines, Map<String, Object> defaults, Map<String, String> ours,
                                        String self, String to) {
        if (UNBOUND.equals(to)) return null;
        for (String l : lines) {
            if (!l.startsWith("key_") || !l.endsWith(":" + to)) continue;
            String k = l.substring(4, l.length() - to.length() - 1);
            if (k.equals(self) || to.equals(ours.get(k))) continue;   // ours: the preset itself shares some targets
            Object d = defaults.get(k);
            if (d != null && !d.toString().equals(to)) return k;
        }
        return null;
    }
}
