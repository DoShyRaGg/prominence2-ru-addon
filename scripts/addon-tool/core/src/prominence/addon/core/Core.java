package prominence.addon.core;

import java.nio.file.Files;
import java.nio.file.Path;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;

/**
 * Prominence II addon core: runs after packwiz-installer (started by prominence-addon.jar, the pre-launch command).
 * Usage: java -jar addon-core.jar <minecraft dir> [apply|--rollback|--uninstall|--reapply|--enable|--status]
 * Rules: never block the game (every step catches its errors, exit code always 0); config patches once and never over
 * a value the player changed; text steps are idempotent (already converted text is not touched again) and re-run
 * when a file changed (e.g. after a pack update); originals go to prominence-addon/backup before the first change.
 */
public final class Core {
    /** the addon version the jar was built for: scripts/build_tools.py writes it from pack/pack.toml */
    public static final String VERSION = readVersion();

    private Core() {
    }

    private static String readVersion() {
        try (java.io.InputStream in = Core.class.getResourceAsStream("version.txt")) {
            if (in != null) return new String(in.readAllBytes(), java.nio.charset.StandardCharsets.UTF_8).trim();
        } catch (Exception ignored) {
            // fall through
        }
        return "unknown";
    }

    public static void main(String[] args) {
        Path mc = Path.of(args.length > 0 ? args[0] : ".").toAbsolutePath().normalize();
        String mode = args.length > 1 ? args[1] : "apply";
        Ctx c = new Ctx(mc);
        try {
            c.loadState();
            c.log("addon core " + VERSION + ", mode " + mode + ", game folder " + mc);
            switch (mode) {
                case "--rollback" -> Steps.rollback(c, false);
                case "--uninstall" -> Steps.rollback(c, true);
                case "--enable" -> {
                    c.state.remove("disabled");
                    c.log("enabled again; the next launch applies the addon");
                }
                case "--reapply" -> {
                    c.state.remove("patches");
                    c.state.remove("packsEnabled");
                    c.state.remove("keys");
                    c.state.remove("localDataInputs");
                    c.state.remove("languagePacks");
                    c.state.remove("disabled");
                    c.log("reapply: patch records cleared, applying now");
                    apply(c);
                }
                case "--status" -> c.log("state: " + Json.write(c.state).replace("\n", " "));
                default -> apply(c);
            }
        } catch (Throwable t) {
            c.error("core", t);
        } finally {
            try {
                c.saveState();
            } catch (Throwable ignored) {
            }
            c.flushLog();
        }
        System.exit(0);
    }

    @SuppressWarnings("unchecked")
    /** "lite" or "full" by the index packwiz installed last (packwiz.json lists its files); null without packwiz.json. */
    static String installedProfile(Path mc) {
        try {
            Path p = mc.resolve("packwiz.json");
            if (!Files.exists(p)) return null;
            return Files.readString(p).contains("\"mods/ftb-quests-fabric.lite.pw.toml\"") ? "lite" : "full";
        } catch (Exception e) {
            return null;
        }
    }

    private static void apply(Ctx c) {
        if (Boolean.TRUE.equals(c.state.get("disabled"))) {
            c.log("the addon is switched off (after --rollback); run with --enable to turn it on");
            return;
        }
        c.state.put("core", VERSION);
        step(c, "settings", () -> {
            Settings s = Settings.load(c);
            c.russian = s.russian;
            // The files on disk decide: packwiz.json names the index packwiz installed. A launcher older than 1.2.0 always
            // installs the full index, so "profile": "lite" with it would mix full mods with lite settings.
            String installed = installedProfile(c.mc);
            String profile = installed != null ? installed : s.profile;
            if (installed != null && !installed.equals(s.profile))
                c.log("WARNING: " + Settings.FILE + " asks for profile " + s.profile + ", but packwiz installed the " + installed
                        + " pack (launcher older than 1.2.0, or packwiz failed): working as " + installed
                        + ". To switch, run the installer of the latest release (prominence-addon.jar) and pick the profile there");
            c.lite = profile.equals("lite");
            Object prevProfile = c.state.put("profile", profile);
            c.log("profile: " + profile + (c.lite ? " (server-compatible: quests, skill trees, gameplay configs and base mods stay as the base pack has them)" : "")
                    + (prevProfile != null && !prevProfile.equals(profile) ? " — changed since the last launch (was " + prevProfile + ")" : ""));
            String mode = s.russian ? "russian" : "english";
            Object prev = c.state.put("languageMode", mode);
            c.log("language: Russian-only parts " + (s.russian ? "ON" : "OFF") + " (" + s.why + "; " + Settings.FILE + ")"
                    + (prev != null && !prev.equals(mode) ? " — changed since the last launch (was " + prev + "): switching them now" : ""));
        });
        step(c, "mixin report", () -> MixinWarn.run(c));
        step(c, "remove-list", () -> Steps.removeList(c));
        Set<String> ruQuest = keys(c, "resourcepacks/Prominence_RU/assets/prominence_quests/lang/ru_ru.json");
        Set<String> ruAddon = keys(c, "resourcepacks/Prominence_RU/assets/prominence_addon/lang/ru_ru.json");
        Map<String, Object> en = harvested(c);
        Map<String, Object> data = new LinkedHashMap<>();
        try {
            Path d = c.addon.resolve("data_i18n.json");
            if (Files.exists(d)) data = (Map<String, Object>) Json.parse(Files.readString(d));
        } catch (Exception e) {
            c.error("reading data_i18n.json", e);
        }
        final Map<String, Object> dataF = data;
        if (c.lite) {
            // the perf-fixes mixins translate quests and skill trees by a hash of the English: the files stay original
            step(c, "lite: quest and skill files", () -> Steps.restoreFullOnly(c));
        } else {
            step(c, "quests", () -> new Quests(en, ruQuest).run(c));
            step(c, "patches after quests", () -> Steps.patches(c, "quests"));
            step(c, "skill trees", () -> Texts.skills(c, ruAddon));
        }
        step(c, "FancyMenu", () -> Texts.fancyMenu(c, ruAddon, en, (Map<String, Object>) dataF.getOrDefault("tips", Map.of()),
                (List<Object>) dataF.getOrDefault("tips_drop", List.of())));
        step(c, "config patches", () -> Steps.patches(c, "configs"));
        step(c, "books/data", () -> {
            if (dataF.containsKey("targets")) new LocalData(c, en).run(dataF);
        });
        step(c, "TaCZ recipe balance", () -> {
            Path b = c.addon.resolve("tacz_balance.json");
            if (!c.lite && Files.exists(b)) new TaczBalance(c).run((Map<String, Object>) Json.parse(Files.readString(b)));
            else if (Files.deleteIfExists(c.mc.resolve(TaczBalance.LOCAL_ZIP))) c.log("TaCZ balance: " + TaczBalance.LOCAL_ZIP + " removed (no TaCZ in this profile)");
        });
        step(c, "pictures", () -> {
            if (c.lite) return; // the gun skill icons and quest pictures belong to full-only content
            Path a = c.addon.resolve("art.json");
            if (Files.exists(a)) new Art(c).run((Map<String, Object>) Json.parse(Files.readString(a)));
        });
        step(c, "local English", () -> {
            Files.createDirectories(c.addon);
            Files.writeString(c.addon.resolve("en_harvest.json"), Json.write(en));
            Steps.writeLocalLang(c, en);
        });
        step(c, "keys", () -> Keys.run(c));
        step(c, "resource packs", () -> Steps.packs(c, List.of("file/Prominence_RU", "file/Prominence_RU_local")));
        step(c, "Russian guides pack", () -> Steps.languagePack(c, "file/Prominence_RU_guides", "file/Prominence_RU"));
        c.log("done");
    }

    interface Step {
        void run() throws Exception;
    }

    private static void step(Ctx c, String name, Step s) {
        try {
            s.run();
        } catch (Throwable t) {
            c.error(name, t);
        }
    }

    @SuppressWarnings("unchecked")
    private static Set<String> keys(Ctx c, String rel) {
        try {
            Path p = c.mc.resolve(rel);
            if (Files.exists(p)) return ((Map<String, Object>) Json.parse(Files.readString(p))).keySet();
            c.log("no " + rel + " (resource pack not installed yet?)");
        } catch (Exception e) {
            c.error("reading " + rel, e);
        }
        return new HashSet<>();
    }

    /** English strings taken from the player's files on earlier runs (the files now hold keys) */
    @SuppressWarnings("unchecked")
    private static Map<String, Object> harvested(Ctx c) {
        try {
            Path p = c.addon.resolve("en_harvest.json");
            if (Files.exists(p)) return (Map<String, Object>) Json.parse(Files.readString(p));
        } catch (Exception e) {
            c.error("reading en_harvest.json", e);
        }
        return new LinkedHashMap<>();
    }
}
