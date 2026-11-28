package prominence.perffixes.mixin;

import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import net.minecraft.class_2588;
import net.minecraft.class_5250;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;

import java.util.Locale;

/**
 * Tierify 1.2.0 ReforgeScreenHandler.getReforgeSound builds the sound id from the TRANSLATED tier label:
 * "tiered:reforge_sound_" + Text.translatable(tier + ".label").getString().toLowerCase(). With the Russian pack the label
 * is Cyrillic ("необычный"), new Identifier throws, and reforge() dies right after re-rolling the item, so the reforge
 * materials were never used up and the anvil-damage step never ran (session 2026-11-26: 10 reforges, all free).
 * The label is replaced by the rarity word of the tier id (tiered:uncommon_armor_2.label -> "uncommon"), which is what the
 * English label gives and what assets/tiered/sounds.json defines; an unknown tier gives "none" = no sound, no crash.
 * Intermediary: class_5250 MutableText, class_2588 TranslatableTextContent (method_11022 getKey), method_10851 getContent.
 */
@Mixin(targets = "elocindev.tierify.screen.ReforgeScreenHandler", remap = false)
public abstract class TierifyReforgeSoundMixin {
    @Unique
    private static final String[] RARITIES = {"mythic", "legendary", "epic", "rare", "uncommon", "common"};

    @WrapOperation(method = "getReforgeSound", at = @At(value = "INVOKE", target = "Lnet/minecraft/class_5250;getString()Ljava/lang/String;"), require = 0)
    private static String prominence$englishTier(class_5250 text, Operation<String> original) {
        String s = original.call(text);
        if (s != null && s.toLowerCase(Locale.ROOT).matches("[a-z0-9/._-]+")) {
            return s;
        }
        if (text.method_10851() instanceof class_2588 t) {
            String key = t.method_11022();
            String path = key.substring(key.indexOf(':') + 1);
            for (String r : RARITIES) {
                if (path.startsWith(r)) {
                    return r;
                }
            }
        }
        return "none";
    }
}
