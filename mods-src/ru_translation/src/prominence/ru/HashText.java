package prominence.ru;

import net.minecraft.class_2477;
import net.minecraft.class_2561;
import net.minecraft.class_2585;
import net.minecraft.class_5250;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.ArrayList;
import java.util.List;
import java.util.regex.Pattern;

/**
 * Translation by the hash of the English text, on the client: the same keys the addon core writes into the quest and
 * skill files on the player's machine (Quests.java / Texts.skills), so FTB Quests and Pufferfish's Skills texts are
 * translated also when they come from a server that has the original English files (lite profile, other servers).
 * Quest key = "prominence.quest." + md5(text)[:12], skill key = "prominence.skill." + md5(text)[:12]; the Russian is in
 * the built-in resource pack. Texts the files already carry as keys are left alone. A copy of the addon's
 * Performance & Stability Fixes HashText (same keys, same md5): keep the two in step.
 * Intermediary: class_2477 Language (method_10517 getInstance, method_4678 hasTranslation), class_2561 Text
 * (method_48321 translatableWithFallback, method_10851 getContent, method_10855 getSiblings, method_10866 getStyle),
 * class_2585 LiteralTextContent (comp_737 text), class_5250 MutableText (method_43477 of, method_10862 setStyle,
 * method_10852 append).
 */
public final class HashText {
    private static final Pattern LETTER = Pattern.compile("[A-Za-z]");
    private static final Pattern AMP = Pattern.compile("&([0-9a-fk-orA-FK-OR])");
    private static final Pattern LANG_MARK = Pattern.compile("^&8(English|Español|Spanish)$");

    private static final org.apache.logging.log4j.Logger LOG = org.apache.logging.log4j.LogManager.getLogger("prominence_ru");
    private static volatile boolean questLogged, skillLogged;

    private HashText() {
    }

    static String md5_12(String s) {
        try {
            byte[] d = MessageDigest.getInstance("MD5").digest(s.getBytes(StandardCharsets.UTF_8));
            StringBuilder sb = new StringBuilder();
            for (int i = 0; i < 6; i++) sb.append(String.format("%02x", d[i]));
            return sb.toString();
        } catch (Exception e) {
            throw new IllegalStateException(e);
        }
    }

    private static boolean has(String key) {
        return class_2477.method_10517().method_4678(key);
    }

    /** the quest key of one raw FTB Quests string, as Quests.keyedBody makes it; null for strings it leaves alone */
    static String questKey(String txt) {
        if (txt == null || txt.strip().isEmpty() || !LETTER.matcher(txt).find()) return null;
        String lst = txt.stripLeading();
        if (lst.startsWith("{") || lst.startsWith("[")) return null;
        return "prominence.quest." + md5_12(txt);
    }

    /** FTB Quests raw text -> our translation (English fallback with &amp; codes as §), or null to parse it as usual */
    public static class_2561 quest(String raw) {
        String k = questKey(raw);
        if (k == null || !has(k)) return null;
        if (!questLogged) {
            questLogged = true;
            LOG.info("FTB Quests texts translated by hash of the English (first: {})", k);
        }
        return class_2561.method_48321(k, AMP.matcher(raw).replaceAll("§$1"));
    }

    /**
     * A description with an "&amp;8English" block (English, the marker, then Spanish up to its marker): the same lines
     * the core keeps (Quests.doDesc), when its English is translated; otherwise null (FTB shows it as it is).
     */
    public static List<String> questDescription(List<String> raw) {
        int i = raw.indexOf("&8English");
        if (i < 0) return null;
        boolean translated = false;
        for (String s : raw.subList(0, i)) {
            String k = questKey(s);
            if (k != null) {
                translated = has(k);
                break;
            }
        }
        if (!translated) return null;
        int j = raw.size() - 1;
        for (int n = i + 1; n < raw.size(); n++) {
            if (LANG_MARK.matcher(raw.get(n)).matches() && !raw.get(n).equals("&8English")) {
                j = n;
                break;
            }
        }
        List<String> kept = new ArrayList<>(raw.subList(0, i));
        kept.addAll(raw.subList(Math.min(j + 1, raw.size()), raw.size()));
        while (!kept.isEmpty() && kept.get(kept.size() - 1).isEmpty()) kept.remove(kept.size() - 1);
        while (!kept.isEmpty() && kept.get(kept.size() - 1).equals("{@pagebreak}")) kept.remove(kept.size() - 1);
        return kept;
    }

    /**
     * Pufferfish's Skills text from the server: every literal part becomes translatable with the skill key and the
     * literal as its fallback, so a language without the key (or a text we never translated) shows the same English,
     * and a language change needs no rebuild. Returns the same object when nothing is literal.
     */
    public static class_2561 skill(class_2561 t) {
        if (t == null) return null;
        boolean changed = false;
        class_5250 out;
        if (t.method_10851() instanceof class_2585 lit && LETTER.matcher(lit.comp_737()).find()) {
            String k = "prominence.skill." + md5_12(lit.comp_737());
            out = class_2561.method_48321(k, lit.comp_737());
            changed = true;
            if (!skillLogged && has(k)) {
                skillLogged = true;
                LOG.info("Pufferfish's Skills texts translated by hash of the English (first: {})", k);
            }
        } else {
            out = class_5250.method_43477(t.method_10851());
        }
        out.method_10862(t.method_10866());
        for (class_2561 sib : t.method_10855()) {
            class_2561 x = skill(sib);
            if (x != sib) changed = true;
            out.method_10852(x);
        }
        return changed ? out : t;
    }

    // ------------------------------------------------------------------ FancyMenu (main menu labels and tips)
    private static volatile class_2477 menuLang;
    private static final java.util.Map<String, String> MENU = new java.util.concurrent.ConcurrentHashMap<>();
    private static volatile boolean menuLogged, tipLogged;

    /**
     * A FancyMenu label, title or tooltip value -> the Russian of key prominence.menu.md5(value) (the addon core writes
     * the same key into the layout files). FancyMenu parses these values every frame, so results are cached per language.
     * The lang values are written for FancyMenu's "local" placeholder (String.format: '%' doubled), so '%%' -> '%'.
     */
    public static String menu(String value) {
        if (value == null || value.isEmpty() || !LETTER.matcher(value).find()) return value;
        class_2477 lang = class_2477.method_10517();
        if (lang != menuLang) {
            MENU.clear();
            menuLang = lang;
        }
        return MENU.computeIfAbsent(value, v -> {
            String k = "prominence.menu." + md5_12(v);
            if (!lang.method_4678(k)) return v;
            if (!menuLogged) {
                menuLogged = true;
                LOG.info("FancyMenu texts translated by hash of the English (first: {})", k);
            }
            return lang.method_48307(k).replace("%%", "%");
        });
    }

    /**
     * Lines of a FancyMenu random-text file (the loading-screen and menu tips): a line with key prominence_ru.tip_drop.md5
     * (any language: en_us) is out of date and removed; a line with prominence_ru.tip.md5 (Russian only) is replaced.
     */
    public static List<String> tips(List<String> lines) {
        if (lines == null || lines.isEmpty()) return lines;
        class_2477 lang = class_2477.method_10517();
        List<String> out = new ArrayList<>(lines.size());
        int replaced = 0, dropped = 0;
        for (String line : lines) {
            String h = md5_12(line);
            if (lang.method_4678("prominence_ru.tip_drop." + h)) {
                dropped++;
                continue;
            }
            String k = "prominence_ru.tip." + h;
            if (lang.method_4678(k)) {
                out.add(lang.method_48307(k));
                replaced++;
            } else {
                out.add(line);
            }
        }
        if (!tipLogged && replaced + dropped > 0) {
            tipLogged = true;
            LOG.info("FancyMenu tips: {} translated, {} out-of-date removed", replaced, dropped);
        }
        return out;
    }
}
