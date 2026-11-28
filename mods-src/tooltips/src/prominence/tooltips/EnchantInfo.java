package prominence.tooltips;

import net.minecraft.class_1074;
import net.minecraft.class_124;
import net.minecraft.class_1282;
import net.minecraft.class_1310;
import net.minecraft.class_1738;
import net.minecraft.class_1799;
import net.minecraft.class_1802;
import net.minecraft.class_1887;
import net.minecraft.class_1890;
import net.minecraft.class_2487;
import net.minecraft.class_2561;
import net.minecraft.class_2960;
import net.minecraft.class_310;
import net.minecraft.class_638;
import net.minecraft.class_7923;
import net.minecraft.class_8109;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.function.Function;

/**
 * Hold W over anything enchanted (gear or book): what each enchantment actually does at its level. Texts, in order:
 * 1. prominence_tooltips.e.<ns>.<path>: our own lines with the real numbers (Expr templates: L level, M max level,
 *    A 0 other / 1 armor / 2 book) - vanilla (+ Better Combat sweeping), Zenith, Spell Power, Combat Roll...;
 * 2. otherwise the mod's own description (enchantment.<ns>.<path>.desc; idwtialsimmoedm already shows it on books, so
 *    not repeated there) plus numbers read from the enchantment itself: getAttackDamage per mob group and
 *    getProtectionAmount per damage type (each protection point = -4% damage, all of them together at most -80%);
 * 3. always: max level (Zenith's, live) and the enchantments it cannot be combined with (on this item).
 * Without the key held, one hint line. The block is rebuilt only when the hovered item or the language changes.
 * Intermediary: class_1890.method_8222 EnchantmentHelper.get (books included), class_1887 Enchantment (method_8179 name,
 * method_8183 max level, method_8196 attack damage, method_8181 protection amount, method_8188 canCombine,
 * method_8192 isAcceptableItem, method_8184 translation key), class_1310 EntityGroup (field_6290 default, 6289 undead,
 * 6293 arthropod, 6291 illager, 6292 aquatic), class_8109 DamageSources (method_48830 generic, 48794 inFire, 48827 fall,
 * 48819 explosion, 48803 arrow, 48831 magic), class_1802.field_8598 enchanted book, class_1738 ArmorItem.
 */
final class EnchantInfo {
    private static final int MAX_INCOMPATIBLE = 8;
    private static String lastKey;
    private static List<class_2561> lastBlock = List.of();

    private EnchantInfo() {
    }

    static void append(class_1799 stack, List<class_2561> lines, boolean ru) {
        Map<class_1887, Integer> enchants = class_1890.method_8222(stack);
        if (enchants.isEmpty()) {
            return;
        }
        boolean book = stack.method_31574(class_1802.field_8598);
        class_2487 nbt = stack.method_7969();
        if (!book && nbt != null && (nbt.method_10550("HideFlags") & 1) != 0) {
            return;
        }
        int key = HoldKey.keyFor(stack);
        if (!HoldKey.down(key)) {
            lines.add(class_2561.method_43469("prominence_tooltips.hint", HoldKey.label(key)).method_27692(class_124.field_1063));
            return;
        }
        String cacheKey = stack.method_7909() + "|" + nbt + "|" + (ru ? "ru" : "en") + "|" + class_310.method_1551().field_1687;
        if (!cacheKey.equals(lastKey)) {
            List<class_2561> block = new ArrayList<>();
            block.add(class_2561.method_43471("prominence_tooltips.header").method_27692(class_124.field_1065));
            double kind = book ? 2 : stack.method_7909() instanceof class_1738 ? 1 : 0;
            for (Map.Entry<class_1887, Integer> en : enchants.entrySet()) {
                describe(en.getKey(), en.getValue(), kind, stack, book, ru, block);
            }
            lastBlock = block;
            lastKey = cacheKey;
        }
        lines.addAll(lastBlock);
    }

    private static void describe(class_1887 e, int level, double kind, class_1799 stack, boolean book, boolean ru, List<class_2561> out) {
        out.add(class_2561.method_43470("• ").method_27692(class_124.field_1063).method_10852(e.method_8179(level)));
        class_2960 id = class_7923.field_41176.method_10221(e);
        int max = e.method_8183();
        List<String> text = new ArrayList<>();
        String own = id == null ? null : "prominence_tooltips.e." + id.method_12836() + "." + id.method_12832();
        if (own != null && class_1074.method_4663(own)) {
            Map<String, Double> vars = new HashMap<>();
            vars.put("L", (double) level);
            vars.put("M", (double) Math.max(1, max));
            vars.put("A", kind);
            try {
                text.addAll(Expr.fill(Tooltips.raw(own), vars, ru));
            } catch (RuntimeException ex) {
                Tooltips.LOG.warn("bad template {}: {}", own, ex.getMessage());
            }
        } else {
            String desc = e.method_8184() + ".desc";
            if (!book && class_1074.method_4663(desc)) {
                text.add(Tooltips.raw(desc));
            }
            damageLines(e, level, ru, text);
            protectionLines(e, level, ru, text);
        }
        for (String t : text) {
            Tooltips.addWrapped(out, t, class_124.field_1080);
        }
        String foot = class_1074.method_4662("prominence_tooltips.max", max);
        List<String> bad = incompatible(e, stack, book);
        if (!bad.isEmpty()) {
            foot += " · " + class_1074.method_4662("prominence_tooltips.incompatible", String.join(", ", bad));
        }
        Tooltips.addWrapped(out, foot, class_124.field_1063);
    }

    /** getAttackDamage per mob group: "+X damage to everything" and the groups that get more */
    private static void damageLines(class_1887 e, int level, boolean ru, List<String> text) {
        float all = safe(() -> e.method_8196(level, class_1310.field_6290));
        if (all > 0) {
            text.add(class_1074.method_4662("prominence_tooltips.dmg.all", Expr.num(all, ru, 2)));
        }
        String[] names = {"undead", "arthropod", "illager", "aquatic"};
        class_1310[] groups = {class_1310.field_6289, class_1310.field_6293, class_1310.field_6291, class_1310.field_6292};
        for (int i = 0; i < groups.length; i++) {
            class_1310 g = groups[i];
            float d = safe(() -> e.method_8196(level, g));
            if (d > all) {
                text.add(class_1074.method_4662("prominence_tooltips.dmg." + names[i], Expr.num(d - all, ru, 2)));
            }
        }
    }

    /** getProtectionAmount per damage type, in % (4% per point) */
    private static void protectionLines(class_1887 e, int level, boolean ru, List<String> text) {
        class_638 world = class_310.method_1551().field_1687;
        if (world == null) {
            return;
        }
        class_8109 ds = world.method_48963();
        int generic = prot(e, level, () -> ds.method_48830());
        if (generic > 0) {
            text.add(class_1074.method_4662("prominence_tooltips.prot.all", Expr.num(generic * 4, ru, 0), generic));
        }
        String[] names = {"fire", "fall", "explosion", "projectile", "magic"};
        List<Function<class_8109, class_1282>> sources = List.of(class_8109::method_48794, class_8109::method_48827,
                d -> d.method_48819(null, null), d -> d.method_48803(null, null), class_8109::method_48831);
        boolean any = generic > 0;
        for (int i = 0; i < names.length; i++) {
            Function<class_8109, class_1282> f = sources.get(i);
            int p = prot(e, level, () -> f.apply(ds));
            if (p > generic) {
                text.add(class_1074.method_4662("prominence_tooltips.prot." + names[i], Expr.num(p * 4, ru, 0), p));
                any = true;
            }
        }
        if (any) {
            text.add(class_1074.method_4662("prominence_tooltips.prot.cap"));
        }
    }

    private static int prot(class_1887 e, int level, java.util.function.Supplier<class_1282> source) {
        try {
            return e.method_8181(level, source.get());
        } catch (RuntimeException ex) {
            return 0;
        }
    }

    private static float safe(java.util.function.Supplier<Float> f) {
        try {
            return f.get();
        } catch (RuntimeException ex) {
            return 0;
        }
    }

    /** enchantments that cannot sit together with e on this item (any item for a book) */
    private static List<String> incompatible(class_1887 e, class_1799 stack, boolean book) {
        List<String> names = new ArrayList<>();
        int more = 0;
        for (class_1887 o : class_7923.field_41176) {
            if (o == e || e.method_8188(o)) {
                continue;
            }
            boolean fits;
            try {
                fits = book || o.method_8192(stack);
            } catch (RuntimeException ex) {
                fits = false;
            }
            if (!fits) {
                continue;
            }
            if (names.size() < MAX_INCOMPATIBLE) {
                names.add(class_1074.method_4662(o.method_8184()));
            } else {
                more++;
            }
        }
        names.sort(String::compareTo);
        if (more > 0) {
            names.add(class_1074.method_4662("prominence_tooltips.more", more));
        }
        return names;
    }
}
