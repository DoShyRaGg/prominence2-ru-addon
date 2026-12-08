package prominence.perffixes.mixin;

import net.minecraft.class_2561;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;
import prominence.perffixes.HashText;

/**
 * FTB Quests 2001.4: every quest text (chapter, quest, task and reward titles, subtitles, description lines) goes
 * through TextUtils.parseRawText. An English string whose hash key (prominence.quest.*) the current language has is
 * returned as that translation, so quests sent by a server with the original files are translated too (HashText).
 */
@Mixin(targets = "dev.ftb.mods.ftbquests.util.TextUtils", remap = false)
public abstract class FtbQuestTextMixin {
    @Inject(method = "parseRawText", at = @At("HEAD"), cancellable = true, require = 0)
    private static void prominence$hashKey(String raw, CallbackInfoReturnable<class_2561> cir) {
        class_2561 t = HashText.quest(raw);
        if (t != null) cir.setReturnValue(t);
    }
}
