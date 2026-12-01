package prominence.addon.core;

import java.nio.file.DirectoryStream;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.LocalDate;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;

/**
 * Our mods whose mixins used to be required (a mismatch crashed the game at start) are optional now; when one does not
 * apply, the mod writes logs/prominence_mixins_<modid>.json at the game start (MixinReport in the mod). On the next
 * launch this step puts every such mixin into prominence-addon.log and shows the player one window (in the system
 * language: Russian for ru, else English) per mod version and set of missing mixins, so a feature that quietly stopped working (firearm damage scaling, the DH seam fix) is noticed.
 */
final class MixinWarn {
    private MixinWarn() {
    }

    @SuppressWarnings("unchecked")
    static void run(Ctx c) throws Exception {
        Path logs = c.mc.resolve("logs");
        if (!Files.isDirectory(logs)) return;
        Map<String, Object> warned = c.section("mixinWarned");
        List<String> lines = new ArrayList<>();
        // the window speaks the system language (Russian for ru, else English), not the addon's language mode
        boolean ru = java.util.Locale.getDefault().getLanguage().equals("ru");
        try (DirectoryStream<Path> ds = Files.newDirectoryStream(logs, "prominence_mixins_*.json")) {
            for (Path p : ds) {
                Map<String, Object> r;
                try {
                    r = (Map<String, Object>) Json.parse(Files.readString(p));
                } catch (Exception e) {
                    c.log("mixin report " + p.getFileName() + " unreadable: " + e);
                    continue;
                }
                String mod = String.valueOf(r.get("mod")), ver = String.valueOf(r.get("version"));
                List<Object> missing = (List<Object>) r.getOrDefault("missing", List.of());
                if (missing.isEmpty()) {
                    c.log("mixin report: " + mod + " " + ver + ": all " + r.getOrDefault("expected", "?") + " applied (" + r.get("time") + ")");
                    continue;
                }
                StringBuilder key = new StringBuilder(mod + " " + ver + ":");
                for (Object o : missing) {
                    Map<String, Object> m = (Map<String, Object>) o;
                    c.log("MIXIN NOT APPLIED in " + mod + " " + ver + ": " + m.get("mixin") + " -> " + m.get("effect")
                            + " (target " + m.get("target") + ", report " + r.get("time") + ")");
                    key.append(' ').append(m.get("mixin"));
                    lines.add("• " + mod + " " + ver + ": " + (ru ? m.getOrDefault("effect_ru", m.get("effect")) : m.get("effect")));
                }
                if (warned.containsKey(key.toString())) {
                    lines.removeIf(l -> l.startsWith("• " + mod + " " + ver + ":"));
                } else {
                    warned.put(key.toString(), LocalDate.now().toString());
                }
            }
        }
        if (lines.isEmpty()) return;
        String text = ru
                ? "Часть исправлений аддона Prominence II не применилась: вероятно, обновился мод, к которому они цепляются.\n\n"
                + String.join("\n", lines) + "\n\nИгра работает, но это не исправлено. Подробности — logs/prominence-addon.log;"
                + "\nсообщите об этом в issues репозитория аддона. Это окно больше не появится для этой версии."
                : "Some fixes of the Prominence II addon did not apply: probably a mod they hook into was updated.\n\n"
                + String.join("\n", lines) + "\n\nThe game works, but this is not fixed. Details: logs/prominence-addon.log;"
                + "\nplease report it in the addon's issues. This window does not show again for this version.";
        try {
            if (java.awt.GraphicsEnvironment.isHeadless()) throw new java.awt.HeadlessException();
            javax.swing.JOptionPane.showMessageDialog(null, text, "Prominence II addon", javax.swing.JOptionPane.WARNING_MESSAGE);
        } catch (Throwable t) {
            c.log("(no window: " + t.getClass().getSimpleName() + ")");
        }
    }
}
