package prominence.addon.core;

import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.LinkedHashMap;
import java.util.Map;

/**
 * The player's switches: config/prominence-addon.json (not in the pack, so packwiz never overwrites it; the core
 * creates it with the defaults on the first run). Read once per launch; a change takes effect on the next launch.
 * <ul>
 * <li>{@code russian}: {@code auto} (default) = the Russian-only parts follow the game language in options.txt;
 * {@code on} = always; {@code off} = never. The game language itself is never changed by the addon.</li>
 * <li>{@code profile}: {@code full} (default) = the whole addon; {@code lite} = only what keeps the game able to join a
 * stock Prominence II server (pack-lite.toml: translation, client mods and fixes; the core leaves quest and skill files,
 * gameplay configs and base mods that register content as the base pack has them). The launcher reads it too, to pick
 * the pack. Any other value is reported in the log and treated as {@code full}.</li>
 * </ul>
 */
final class Settings {
    static final String FILE = "config/prominence-addon.json";

    final String russianSetting, profile;
    final boolean russian;
    final String why;

    private Settings(String russianSetting, String profile, boolean russian, String why) {
        this.russianSetting = russianSetting;
        this.profile = profile;
        this.russian = russian;
        this.why = why;
    }

    @SuppressWarnings("unchecked")
    static Settings load(Ctx c) {
        Path f = c.mc.resolve(FILE);
        Map<String, Object> j = null;
        if (Files.exists(f)) {
            try {
                j = (Map<String, Object>) Json.parse(Files.readString(f, StandardCharsets.UTF_8));
            } catch (Exception e) {
                c.log("settings: " + FILE + " is not valid JSON (" + e.getMessage() + "), using the defaults; the file is left as is");
            }
            Object help = defaults().get("help");
            if (j != null && !help.equals(j.get("help"))) {
                try { // the help text of an older core: refresh it, the player's values stay
                    Map<String, Object> out = new LinkedHashMap<>(j);
                    out.put("help", help);
                    Files.writeString(f, Json.write(out), StandardCharsets.UTF_8);
                    c.log("settings: help text in " + FILE + " updated (values kept)");
                } catch (Exception e) {
                    c.error("updating the help text in " + FILE, e);
                }
            }
        } else {
            try {
                Files.createDirectories(f.getParent());
                Files.writeString(f, Json.write(defaults()), StandardCharsets.UTF_8);
                c.log("settings: created " + FILE + " (russian: auto, profile: full)");
            } catch (Exception e) {
                c.error("creating " + FILE, e);
            }
        }
        String ru = str(j, "russian", "auto");
        if (!ru.equals("auto") && !ru.equals("on") && !ru.equals("off")) {
            c.log("settings: russian \"" + ru + "\" is not auto/on/off, using auto");
            ru = "auto";
        }
        String profile = str(j, "profile", "full");
        if (!profile.equals("full") && !profile.equals("lite")) {
            c.log("settings: profile \"" + profile + "\" is not full/lite, using full");
            profile = "full";
        }
        String lang = c.gameLanguage();
        boolean russian = switch (ru) {
            case "on" -> true;
            case "off" -> false;
            default -> lang.startsWith("ru");
        };
        String why = ru.equals("auto") ? "russian: auto, game language " + lang : "russian: " + ru;
        return new Settings(ru, profile, russian, why);
    }

    private static String str(Map<String, Object> j, String key, String def) {
        Object v = j == null ? null : j.get(key);
        return v == null ? def : v.toString().trim().toLowerCase();
    }

    private static Map<String, Object> defaults() {
        Map<String, Object> m = new LinkedHashMap<>();
        m.put("russian", "auto");
        m.put("profile", "full");
        Map<String, Object> help = new LinkedHashMap<>();
        help.put("russian", "auto = Russian books, guides, tips and NPC texts only when the game language is Russian; on = always; off = never."
                + " Takes effect on the next launch. / auto = русские книги, гайды, советы и тексты NPC только при русском языке игры;"
                + " on = всегда; off = никогда. Действует со следующего запуска.");
        help.put("profile", "full = the whole addon; lite = translation and client mods only, for joining ordinary Prominence II servers."
                + " Switch it in the installer window (prominence-addon.jar of the latest release); takes effect on the next launch."
                + " / full = весь аддон; lite = только перевод и клиентские моды, чтобы заходить на обычные серверы Prominence II."
                + " Меняется в окне установщика (prominence-addon.jar из последнего релиза); действует со следующего запуска.");
        m.put("help", help);
        return m;
    }
}
