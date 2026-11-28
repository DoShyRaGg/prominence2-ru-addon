package prominence.taczscaling;

import net.minecraft.class_2960;
import net.puffish.skillsmod.api.Category;

import java.lang.reflect.Method;
import java.util.stream.Stream;

/**
 * Simply Skills "Dynamic Attribute Scaling" gives every mob within 64 blocks of a player +1.6 max health, +0.15 attack,
 * +0.05 armor/toughness, +0.001 speed and +0.03 knockback resistance per skill point the player has (spent + unspent)
 * in ALL unlocked Pufferfish's Skills categories. Our seven puffish_skills:guns_* trees are not part of the original
 * pack, so their points must not make mobs tougher: SkillsDasMixin filters them out of that count.
 * Config: prominence_tacz_scaling.json "gunTreesScaleMobs" (default false).
 */
public final class SkillsDas {
    private static final String TARGET = "net.sweenus.simplyskills.util.DynamicDamage";

    private SkillsDas() {
    }

    public static boolean isGunTree(Category c) {
        class_2960 id = c.getId();
        return "puffish_skills".equals(id.method_12836()) && id.method_12832().startsWith("guns_"); // getNamespace, getPath
    }

    /** the category stream DynamicDamage.getSpentPoints/getUnspentPoints sum over */
    public static Stream<Category> filter(Stream<Category> categories) {
        return Scaling.gunTreesScaleMobs() ? categories : categories.filter(c -> !isGunTree(c));
    }

    /** loads DynamicDamage at start-up (no static init) so the log shows whether the mixin applied */
    public static void check() {
        try {
            Class<?> cls = Class.forName(TARGET);
            int hooks = 0;
            for (Method m : cls.getDeclaredMethods()) {
                if (m.getName().contains("prominence$noGunTrees")) {
                    hooks++;
                }
            }
            GunPerks.LOG.info("[prominence_tacz_scaling] Simply Skills mob scaling: gun trees {} ({} hook(s))",
                    Scaling.gunTreesScaleMobs() ? "counted (config)" : "excluded", hooks);
        } catch (ClassNotFoundException e) {
            GunPerks.LOG.info("[prominence_tacz_scaling] Simply Skills not installed, mob scaling hook skipped");
        } catch (Throwable t) {
            GunPerks.LOG.warn("[prominence_tacz_scaling] Simply Skills mob scaling check failed: {}", t.toString());
        }
    }
}
