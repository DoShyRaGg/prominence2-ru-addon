package prominence.perffixes.mixin;

import dev.ftb.mods.ftbquests.util.TextUtils;
import net.minecraft.class_2561;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;
import prominence.perffixes.HashText;

import java.util.List;

/**
 * A few original quests carry English, an "&amp;8English" marker and a Spanish copy in one description. The core drops
 * the marker and the Spanish when it keys the files; for quests that come as they are (another server, lite profile)
 * the same lines are dropped here, only when the English of that description is translated.
 */
@Mixin(targets = "dev.ftb.mods.ftbquests.quest.Quest", remap = false)
public abstract class FtbQuestDescriptionMixin {
    @Shadow
    private List<class_2561> cachedDescription;
    @Shadow
    @Final
    private List<String> rawDescription;

    @Inject(method = "getDescription", at = @At("HEAD"), cancellable = true, require = 0)
    private void prominence$languages(CallbackInfoReturnable<List<class_2561>> cir) {
        if (cachedDescription != null) return;
        List<String> kept = HashText.questDescription(rawDescription);
        if (kept == null) return;
        cachedDescription = kept.stream().map(TextUtils::parseRawText).toList();
        cir.setReturnValue(cachedDescription);
    }
}
