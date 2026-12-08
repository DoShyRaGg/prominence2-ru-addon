package prominence.addon.core;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import java.util.stream.Stream;

/**
 * Skill trees (Pufferfish's Skills JSON) and FancyMenu layouts: an English string whose md5 key is in our Russian
 * lang file becomes a translatable reference; everything else stays as it is.
 * - skills: "text" -> {"translate": "prominence.skill.<md5>", "fallback": "text"} (English kept in the file)
 * - FancyMenu: value -> {"placeholder":"local","values":{"key":"prominence.menu.<md5>"}}, English into the local en_us
 * - FancyMenu tips.txt: whole lines replaced by Russian (data_i18n.json "tips") only when the game is in Russian;
 *   out-of-date lines (seasonal ones the base forgot; data_i18n.json "tips_drop": md5 of the English line and of our
 *   old Russian) are removed in both languages
 *   (options.txt lang); in any other language the English original comes back from the backup. FancyMenu reads it raw
 */
final class Texts {
    private Texts() {
    }

    // ------------------------------------------------------------------ skill trees
    static void skills(Ctx c, Set<String> ruKeys) throws IOException {
        Path dir = c.mc.resolve("config/puffish_skills/categories");
        if (!Files.isDirectory(dir)) {
            c.log("skill trees: no config/puffish_skills/categories, skipped");
            return;
        }
        int[] n = {0, 0}; // matched, English strings left
        int earlier = 0;
        int changed = 0;
        List<Path> files;
        try (Stream<Path> s = Files.walk(dir)) {
            files = s.filter(p -> p.toString().endsWith(".json")).sorted().toList();
        }
        for (Path f : files) {
            String text = Ctx.readText(f);
            Object j;
            try {
                j = Json.parse(text);
            } catch (Exception e) {
                c.log("skill trees: " + c.rel(f) + " is not valid JSON, left as is: " + e.getMessage());
                continue;
            }
            int before = n[0];
            earlier += count(text, "\"translate\": \"prominence.skill.");
            Object out = walk(j, ruKeys, n);
            if (n[0] != before) {
                c.writeChanged(f, Json.write(out), Ctx.eol(f));
                changed++;
            }
        }
        c.log("skill trees: " + files.size() + " files, " + changed + " changed; this run " + n[0] + " strings matched by hash; "
                + "already translated before: " + earlier + "; English strings without a translation: " + n[1]);
    }

    private static final Pattern LETTERS = Pattern.compile("[A-Za-z]{2}");

    @SuppressWarnings("unchecked")
    private static Object walk(Object o, Set<String> ruKeys, int[] n) {
        if (o instanceof Map<?, ?> m) {
            Map<String, Object> out = new LinkedHashMap<>();
            for (Map.Entry<String, Object> e : ((Map<String, Object>) m).entrySet()) {
                Object v = e.getValue();
                if (v instanceof String s && isText(e.getKey())) {
                    String k = "prominence.skill." + Ctx.md5_12(s);
                    if (ruKeys.contains(k)) {
                        Map<String, Object> tr = new LinkedHashMap<>();
                        tr.put("translate", k);
                        tr.put("fallback", s);
                        out.put(e.getKey(), tr);
                        n[0]++;
                        continue;
                    }
                    if (LETTERS.matcher(s).find()) n[1]++;
                }
                out.put(e.getKey(), walk(v, ruKeys, n));
            }
            return out;
        }
        if (o instanceof List<?> l) {
            List<Object> out = new ArrayList<>();
            for (Object x : l) out.add(walk(x, ruKeys, n));
            return out;
        }
        return o;
    }

    private static boolean isText(String key) {
        return key.equals("title") || key.equals("description") || key.equals("extra_description") || key.equals("text");
    }

    // ------------------------------------------------------------------ FancyMenu
    private static final Pattern KV = Pattern.compile("^(\\s*)([A-Za-z0-9_.\\-]+)\\s*=\\s?(.*)$");

    static void fancyMenu(Ctx c, Set<String> ruKeys, Map<String, Object> en, Map<String, Object> tips, List<Object> tipsDrop)
            throws IOException {
        Path dir = c.mc.resolve("config/fancymenu");
        if (!Files.isDirectory(dir)) {
            c.log("FancyMenu: no config/fancymenu, skipped");
            return;
        }
        int matched = 0, left = 0, tipHit = 0, tipLeft = 0, changed = 0, already = 0, tipRu = 0, tipDropped = 0;
        Set<String> drop = new java.util.HashSet<>();
        for (Object o : tipsDrop) drop.add(o.toString());
        // tips.txt is read raw by FancyMenu (randomtext placeholder), so it can't follow the language by itself: Russian
        // lines only in the Russian mode (config/prominence-addon.json), otherwise the English original from our backup
        boolean russian = c.russian();
        String tipsMode = russian ? "Russian" : "English";
        List<Path> files;
        try (Stream<Path> s = Files.walk(dir)) {
            files = s.filter(p -> p.toString().endsWith(".txt")).sorted().toList();
        }
        for (Path f : files) {
            String rel = c.rel(f);
            boolean isTips = rel.endsWith("assets/tips.txt");
            if (!isTips && !rel.contains("/customization/") && !rel.endsWith("custom_gui_screens.txt")) continue;
            String text = Ctx.readText(f);
            if (isTips && !russian && CYR.matcher(text).find()) {
                tipsMode = c.restoreOriginal(f) ? "English (original restored from the backup)" : "English, but no backup to restore it from";
                text = Ctx.readText(f);
            }
            List<String> lines = new ArrayList<>(List.of(text.split("\n", -1)));
            boolean dirty = false;
            for (int i = 0; i < lines.size(); i++) {
                String line = lines.get(i);
                if (isTips) {
                    if (drop.contains(Ctx.md5_12(line))) {
                        lines.remove(i--);
                        tipDropped++;
                        dirty = true;
                        continue;
                    }
                    if (!russian) continue;
                    Object ru = tips.get(Ctx.md5_12(line));
                    if (ru != null) {
                        lines.set(i, ru.toString());
                        tipHit++;
                        dirty = true;
                    } else if (CYR.matcher(line).find()) {
                        tipRu++;
                    } else if (LETTERS.matcher(line).find()) {
                        tipLeft++;
                    }
                    continue;
                }
                Matcher m = KV.matcher(line);
                if (!m.matches()) continue;
                String val = m.group(3);
                if (val.startsWith("{\"placeholder\":\"local\",\"values\":{\"key\":\"prominence.menu.")) {
                    already++;
                    continue;
                }
                String k = "prominence.menu." + Ctx.md5_12(val);
                if (ruKeys.contains(k)) {
                    en.put(k, val);
                    lines.set(i, line.substring(0, m.start(3)) + "{\"placeholder\":\"local\",\"values\":{\"key\":\"" + k + "\"}}");
                    matched++;
                    dirty = true;
                } else if (isMenuText(m.group(2)) && LETTERS.matcher(val).find() && val.contains(" ")
                        && !val.startsWith("[source:") && !val.startsWith("http")) { // sentences, not paths or links
                    left++;
                }
            }
            if (dirty) {
                c.writeChanged(f, String.join("\n", lines), Ctx.eol(f));
                changed++;
            }
        }
        c.log("FancyMenu: " + changed + " files changed; this run " + matched + " texts matched by hash, already translated before: "
                + already + ", without a translation (stay English): " + left + "; tips (" + tipsMode + "): " + tipHit + " replaced this run, " + tipRu
                + " already Russian, " + tipLeft + " stay English, " + tipDropped + " out-of-date removed");
    }

    private static final Pattern CYR = Pattern.compile("[Ѐ-ӿ]");

    private static int count(String s, String sub) {
        int n = 0;
        for (int k = s.indexOf(sub); k >= 0; k = s.indexOf(sub, k + 1)) n++;
        return n;
    }

    private static boolean isMenuText(String key) {
        return key.equals("label") || key.equals("description") || key.equals("title") || key.equals("source") || key.equals("tooltip");
    }
}
