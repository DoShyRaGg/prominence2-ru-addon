package prominence.ru;

import net.minecraft.class_2477;

import java.util.ArrayList;
import java.util.List;
import java.util.regex.Pattern;

/**
 * Edition-only adapter: FancyMenu texts of the original pack by hash of the English. The addon's core writes the same
 * keys (prominence.menu.md5, tips from data_i18n.json) into FancyMenu's files on disk; a mod that may not touch the
 * pack's files does it at runtime instead. The keys and the md5 come from the base (HashText is generated from the
 * addon's Performance &amp; Stability Fixes source by edition.py), so nothing here is translation.
 */
public final class EditionText {
    private static final Pattern LETTER = Pattern.compile("[A-Za-z]");
    private static final Pattern AMP_CODE = Pattern.compile("&([0-9a-fk-orA-FK-OR])");
    private static final org.apache.logging.log4j.Logger LOG = org.apache.logging.log4j.LogManager.getLogger("prominence_ru");

    private EditionText() {
    }

    private static String md5_12(String s) {
        return HashText.md5_12(s);
    }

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
            // a label with colour codes may reach us with FancyMenu's '&' already turned into '§' (the key is of the file's
            // '&'); then the Russian, written with '&' codes too, needs the same '§' or the codes would show as text
            boolean section = false;
            if (!lang.method_4678(k) && v.indexOf('§') >= 0) {
                k = "prominence.menu." + md5_12(v.replace('§', '&'));
                section = true;
            }
            if (!lang.method_4678(k)) return v;
            if (!menuLogged) {
                menuLogged = true;
                LOG.info("FancyMenu texts translated by hash of the English (first: {})", k);
            }
            String ru = lang.method_48307(k).replace("%%", "%");
            return section ? AMP_CODE.matcher(ru).replaceAll("§$1") : ru;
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
