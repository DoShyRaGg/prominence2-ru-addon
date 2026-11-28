package prominence.taczscaling;

import net.minecraft.class_1799;
import net.minecraft.class_2960;
import net.puffish.skillsmod.api.calculation.operation.OperationFactory;
import net.puffish.skillsmod.api.calculation.prototype.BuiltinPrototypes;

/**
 * Pufferfish's Skills operations on an item stack, used by the guns_* trees' experience.json:
 * prominence:gun_any = any TACZ gun, prominence:gun_<class> = a TACZ gun of that class (pistol, smg, ...).
 * Example: "is_class": {"operations": [{"type": "get_weapon_item_stack"}, {"type": "prominence:gun_sniper"}]}
 */
public final class SkillsCompat {
    private SkillsCompat() {
    }

    public static void register() {
        for (String c : GunAttrs.CLASSES) {
            final boolean any = GunAttrs.ALL_GUNS.equals(c);
            final String cls = c;
            BuiltinPrototypes.ITEM_STACK.registerOperation(new class_2960("prominence", any ? "gun_any" : "gun_" + cls),
                    BuiltinPrototypes.BOOLEAN,
                    OperationFactory.<class_1799, Boolean>create(stack -> {
                        String k = GunClasses.ofStack(stack);
                        return k != null && (any || cls.equals(k));
                    }));
        }
    }
}
