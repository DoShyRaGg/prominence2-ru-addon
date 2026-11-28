package prominence.addon.core;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import java.util.stream.Stream;

/**
 * FTB Quests text -> {translation.key}: a 1:1 port of ru_translation_tools/quests.py (the tool the translated pack was
 * made with; on the original 4.1.9 quests it reproduces the translated files byte for byte). Key =
 * "prominence.quest." + md5(English)[:12]; Russian is in our resource pack, the English goes into the local en_us
 * (resourcepacks/Prominence_RU_local), written here from the player's own files.
 */
final class Quests {
    private static final String STR = "\"((?:[^\"\\\\]|\\\\.)*)\"";
    private static final Pattern P_STR = Pattern.compile(STR);
    private static final Pattern TITLE = Pattern.compile("(\\b(?:title|subtitle): )" + STR);
    private static final Pattern DESC = Pattern.compile("(\\n(\\t*))?description: \\[");
    private static final Pattern DESC_INDENT = Pattern.compile("(\\t*)description: \\[$");
    private static final Pattern LANG_MARK = Pattern.compile("^&8(English|Español|Spanish)$");
    private static final Pattern LETTER = Pattern.compile("[A-Za-z]");
    private static final Pattern AMP = Pattern.compile("&([0-9a-fk-orA-FK-OR])");

    private final Map<String, Object> en;
    private final Set<String> ruKeys;
    int keyed, translated, earlier;
    private static final Pattern OURS = Pattern.compile("\\{(prominence\\.quest\\.[0-9a-f]{12})\\}");

    Quests(Map<String, Object> en, Set<String> ruKeys) {
        this.en = en;
        this.ruKeys = ruKeys;
    }

    static String unesc(String s) {
        return s.replaceAll("\\\\(.)", "$1");
    }

    /** raw = snbt-escaped string body; returns the replacement body (still escaped) */
    String keyedBody(String raw) {
        String txt = unesc(raw);
        String lst = txt.stripLeading();
        if (txt.strip().isEmpty() || !LETTER.matcher(txt).find() || lst.startsWith("{") || lst.startsWith("[")) return raw;
        String k = "prominence.quest." + Ctx.md5_12(txt);
        en.put(k, AMP.matcher(txt).replaceAll("§$1"));
        keyed++;
        if (ruKeys.contains(k)) translated++;
        return "{" + k + "}";
    }

    private List<String> doDesc(String body) {
        List<String> lines = new ArrayList<>();
        Matcher m = P_STR.matcher(body);
        while (m.find()) lines.add(m.group(1));
        List<String> vals = new ArrayList<>();
        for (String l : lines) vals.add(unesc(l));
        int i = vals.indexOf("&8English");
        if (i >= 0) {
            int j = vals.size() - 1;
            for (int n = i + 1; n < vals.size(); n++) {
                if (LANG_MARK.matcher(vals.get(n)).matches() && !vals.get(n).equals("&8English")) {
                    j = n;
                    break;
                }
            }
            List<String> kept = new ArrayList<>(lines.subList(0, i));
            kept.addAll(lines.subList(Math.min(j + 1, lines.size()), lines.size()));
            lines = kept;
            while (!lines.isEmpty() && lines.get(lines.size() - 1).isEmpty()) lines.remove(lines.size() - 1);
            while (!lines.isEmpty() && lines.get(lines.size() - 1).equals("{@pagebreak}")) lines.remove(lines.size() - 1);
        }
        List<String> out = new ArrayList<>();
        for (String l : lines) out.add(keyedBody(l));
        return out;
    }

    String process(String t0) {
        Matcher tm = TITLE.matcher(t0);
        StringBuilder sb = new StringBuilder();
        while (tm.find()) tm.appendReplacement(sb, Matcher.quoteReplacement(tm.group(1) + "\"" + keyedBody(tm.group(2)) + "\""));
        tm.appendTail(sb);
        String t = sb.toString();
        StringBuilder res = new StringBuilder();
        int pos = 0;
        Matcher dm = DESC.matcher(t);
        while (dm.find()) {
            if (dm.start() < pos) continue;
            int i = dm.end();
            while (true) {
                char c = t.charAt(i);
                if (c == '"') {
                    Matcher sm = P_STR.matcher(t);
                    if (!sm.find(i) || sm.start() != i) throw new IllegalStateException("unterminated string at " + i);
                    i = sm.end();
                } else if (c == ']') {
                    break;
                } else {
                    i++;
                }
            }
            String body = t.substring(dm.end(), i);
            Matcher im = DESC_INDENT.matcher(t.substring(0, dm.end()));
            String indent = im.find() ? im.group(1) : "";
            List<String> lines = doDesc(body);
            res.append(t, pos, dm.start()).append(dm.group(1) == null ? "" : dm.group(1));
            if (lines.isEmpty()) {
                res.append("description: [");
            } else if (lines.size() == 1) {
                res.append("description: [\"").append(lines.get(0)).append('"');
            } else {
                res.append("description: [\n");
                for (String l : lines) res.append(indent).append("\t\"").append(l).append("\"\n");
                res.append(indent);
            }
            pos = i;
        }
        res.append(t.substring(pos));
        return res.toString();
    }

    /** every .snbt under config/ftbquests/quests; returns files changed */
    int run(Ctx c) throws IOException {
        Path dir = c.mc.resolve("config/ftbquests/quests");
        if (!Files.isDirectory(dir)) {
            c.log("quests: no config/ftbquests/quests, skipped");
            return 0;
        }
        int changed = 0, files = 0;
        List<Path> all;
        try (Stream<Path> s = Files.walk(dir)) {
            all = s.filter(p -> p.toString().endsWith(".snbt")).sorted().toList();
        }
        for (Path f : all) {
            files++;
            String t = Ctx.readText(f);
            Matcher om = OURS.matcher(t);
            while (om.find()) earlier++;
            String n = process(t);
            if (!n.equals(t)) {
                c.writeChanged(f, n, Ctx.eol(f));
                changed++;
            }
        }
        c.log("quests: " + files + " files, " + changed + " changed; this run " + keyed + " strings matched to keys (" + translated
                + " with Russian, " + (keyed - translated) + " stay English); keys already in the files before this run: " + earlier);
        return changed;
    }
}
