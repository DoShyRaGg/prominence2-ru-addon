package prominence.perffixes;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

import net.minecraft.class_2477;

/**
 * Hard-coded English of mods (Text.literal in their code, so no language file reaches it): Prominent's artifact and
 * item tooltips, Eldritch End's corruption tooltip and infusion names. Every literal text the game shows passes here
 * (LiteralTextMixin); a literal is translated when the language has the key
 * "prominence_perf_fixes.lit." + md5(text)[:12]. Numbers in a literal ("12 Corruption") are keyed as '#'
 * ("# Corruption") and put back in order into the '#' of the translation; a few literals that carry a name are matched
 * by TEMPLATES (%s). Without a key (English game, other texts) the literal stays as it is. Results are cached per
 * language; the cache is small and reset when it grows (chat lines and the like are literals too).
 * Intermediary: class_2477 Language (method_10517 getInstance, method_4678 hasTranslation, method_48307 get).
 */
public final class HardText {
    static final String PREFIX = "prominence_perf_fixes.lit.";
    private static final Pattern LETTER = Pattern.compile("[A-Za-z]{2}");
    private static final Pattern NUM = Pattern.compile("\\d+(?:[.,]\\d+)?");
    /** literals with a name inside: the English with %s, matched whole; the key is the md5 of this template */
    private static final String[] TEMPLATES = {
            "Obtained through the \"Mastery of %s\" Eternal Challenge.",
    };
    private static final Pattern[] TEMPLATE_RX = new Pattern[TEMPLATES.length];
    private static final Map<String, String> CACHE = new ConcurrentHashMap<>();
    private static final org.apache.logging.log4j.Logger LOG = org.apache.logging.log4j.LogManager.getLogger("prominence_perf_fixes");
    private static volatile class_2477 lang;

    static {
        for (int i = 0; i < TEMPLATES.length; i++) {
            String[] parts = TEMPLATES[i].split("%s", -1);
            StringBuilder rx = new StringBuilder();
            for (int j = 0; j < parts.length; j++) {
                if (j > 0) rx.append("(.+?)");
                rx.append(Pattern.quote(parts[j]));
            }
            TEMPLATE_RX[i] = Pattern.compile(rx.toString());
        }
    }

    private HardText() {
    }

    /** the text to show for one literal: our translation, or the literal itself */
    public static String of(String s) {
        if (s == null || s.length() < 2 || s.length() > 300) return s;
        class_2477 l = class_2477.method_10517();
        if (l != lang) {
            CACHE.clear();
            if (lang == null) LOG.info("[prominence_perf_fixes] hard-coded mod texts: translated by hash when the language has them");
            lang = l;
        }
        String hit = CACHE.get(s);
        if (hit != null) return hit;
        String out = s;
        try {
            if (LETTER.matcher(s).find()) out = translate(l, s);
        } catch (Throwable t) {
            out = s;
        }
        if (CACHE.size() > 4096) CACHE.clear();
        CACHE.put(s, out);
        return out;
    }

    private static String translate(class_2477 l, String s) {
        String key = PREFIX + HashText.md5_12(s);
        if (l.method_4678(key)) return l.method_48307(key);
        Matcher m = NUM.matcher(s);
        if (m.find()) {
            List<String> nums = new ArrayList<>();
            StringBuilder tpl = new StringBuilder();
            int last = 0;
            m.reset();
            while (m.find()) {
                tpl.append(s, last, m.start()).append('#');
                nums.add(m.group());
                last = m.end();
            }
            tpl.append(s.substring(last));
            key = PREFIX + HashText.md5_12(tpl.toString());
            if (l.method_4678(key)) {
                String ru = l.method_48307(key);
                StringBuilder sb = new StringBuilder();
                int n = 0;
                for (int i = 0; i < ru.length(); i++) {
                    char c = ru.charAt(i);
                    if (c == '#' && n < nums.size()) sb.append(nums.get(n++));
                    else sb.append(c);
                }
                return n == nums.size() ? sb.toString() : s;
            }
        }
        for (int i = 0; i < TEMPLATES.length; i++) {
            Matcher t = TEMPLATE_RX[i].matcher(s);
            if (!t.matches()) continue;
            key = PREFIX + HashText.md5_12(TEMPLATES[i]);
            if (!l.method_4678(key)) return s;
            Object[] args = new Object[t.groupCount()];
            for (int g = 0; g < args.length; g++) args[g] = t.group(g + 1);
            try {
                return String.format(l.method_48307(key), args);
            } catch (Exception e) {
                return s;
            }
        }
        return s;
    }
}
