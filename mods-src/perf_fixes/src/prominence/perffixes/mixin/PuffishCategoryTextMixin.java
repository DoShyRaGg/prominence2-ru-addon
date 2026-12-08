package prominence.perffixes.mixin;

import net.minecraft.class_2561;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Mutable;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import prominence.perffixes.HashText;

/** Pufferfish's Skills 0.17: the category title and descriptions from the server, as PuffishSkillTextMixin. */
@Mixin(targets = "net.puffish.skillsmod.client.config.ClientCategoryConfig", remap = false)
public abstract class PuffishCategoryTextMixin {
    @Shadow
    @Final
    @Mutable
    private class_2561 title;
    @Shadow
    @Final
    @Mutable
    private class_2561 description;
    @Shadow
    @Final
    @Mutable
    private class_2561 extraDescription;

    @Inject(method = "<init>*", at = @At("RETURN"), require = 0)
    private void prominence$hashKeys(CallbackInfo ci) {
        title = HashText.skill(title);
        description = HashText.skill(description);
        extraDescription = HashText.skill(extraDescription);
    }
}
