package prominence.perffixes.mixin;

import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import net.minecraft.class_1799;
import net.minecraft.class_2487;
import net.minecraft.class_759;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;

/**
 * HeldItemRenderer (class_759) updateHeldItems = method_3220 keeps the held stack only while ItemStack.areEqual
 * (method_7973) says it is unchanged; any NBT difference replays the lower-and-raise equip animation. Durability that
 * the server changes without the client predicting it (Zenith Life Mending repairing on every heal, Just Hammers
 * damaging per extra block of the 3x3) arrives as a new stack with another "Damage" value, so the pickaxe "nods".
 * Treat a stack that differs only in "Damage" as the same stack. Switching items or slots still animates.
 */
@Mixin(value = class_759.class, remap = false)
public abstract class ReequipMixin {
    @WrapOperation(method = "method_3220", require = 0,
            at = @At(value = "INVOKE", target = "Lnet/minecraft/class_1799;method_7973(Lnet/minecraft/class_1799;Lnet/minecraft/class_1799;)Z"))
    private boolean prominence$ignoreDamage(class_1799 held, class_1799 current, Operation<Boolean> original) {
        if (original.call(held, current)) return true;
        return prominence$sameButDamage(held, current);
    }

    @Unique
    private static boolean prominence$sameButDamage(class_1799 a, class_1799 b) {
        if (a == null || b == null || a.method_7909() != b.method_7909() || a.method_7947() != b.method_7947()) return false;
        class_2487 na = a.method_7969();
        class_2487 nb = b.method_7969();
        if (na == null || nb == null) return false;
        if (!na.method_10545("Damage") && !nb.method_10545("Damage")) return false;
        class_2487 ca = na.method_10553();
        class_2487 cb = nb.method_10553();
        ca.method_10551("Damage");
        cb.method_10551("Damage");
        return ca.equals(cb);
    }
}
