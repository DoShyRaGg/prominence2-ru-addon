package prominence.taczscaling.mixin;

import net.minecraft.class_3222;
import net.puffish.skillsmod.api.Category;
import net.puffish.skillsmod.api.SkillsAPI;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;
import prominence.taczscaling.SkillsDas;

import java.util.stream.Stream;

/** Simply Skills 1.7.2 DynamicDamage: keep our guns_* trees out of the skill-point count that buffs nearby mobs */
@Mixin(targets = "net.sweenus.simplyskills.util.DynamicDamage", remap = false)
public abstract class SkillsDasMixin {
    // require = 2 (one call in each method): on a mismatch Mixin logs "Mixin apply ... failed" (config not required),
    // nothing is merged and SkillsDas.check() reports 0 hooks; DynamicDamage is loaded at start-up so the menu shows it
    @Redirect(method = {"getSpentPoints", "getUnspentPoints"}, require = 2, remap = false,
            at = @At(value = "INVOKE", remap = false,
                    target = "Lnet/puffish/skillsmod/api/SkillsAPI;streamUnlockedCategories(Lnet/minecraft/class_3222;)Ljava/util/stream/Stream;"))
    private static Stream<Category> prominence$noGunTrees(class_3222 player) {
        return SkillsDas.filter(SkillsAPI.streamUnlockedCategories(player));
    }
}
