package prominence.perffixes.mixin;

import net.minecraft.class_1078;
import net.minecraft.class_3298;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

import java.util.List;
import java.util.Map;

/**
 * TranslationStorage.load(code, resources, map) (method_4676) reads one namespace's lang file from every pack, lowest
 * priority first, and only catches IOException. A malformed file throws JsonSyntaxException (a RuntimeException), so
 * the whole loop stops and every pack above it is skipped too ("Skipped language file: extendedae:lang/ru_ru.json").
 * ExtendedAE 1.0.2 and AdventureZ 1.4.20 ship such ru_ru.json files (a missing comma), which silently threw away the
 * Russian pack's complete translations of both mods.
 * Language Reload already @Redirects the Language.load call inside, so instead the method is run once per file
 * (a one-element list goes through unchanged, Language Reload's redirect included); a broken file only ends its own call.
 * Intermediary: class_1078 TranslationStorage, class_3298 Resource.
 */
@Mixin(value = class_1078.class, remap = false)
public abstract class LangFileMixin {
    @Shadow
    private static void method_4676(String code, List<class_3298> resources, Map<String, String> map) {
        throw new AssertionError();
    }

    @Inject(method = "method_4676(Ljava/lang/String;Ljava/util/List;Ljava/util/Map;)V", at = @At("HEAD"), cancellable = true, require = 0)
    private static void prominence$onePerFile(String code, List<class_3298> resources, Map<String, String> map, CallbackInfo ci) {
        if (resources == null || resources.size() < 2) {
            return;
        }
        ci.cancel();
        for (class_3298 r : resources) {
            try {
                method_4676(code, List.of(r), map);
            } catch (RuntimeException e) {
                org.apache.logging.log4j.LogManager.getLogger("prominence_perf_fixes")
                        .warn("[prominence_perf_fixes] skipped one broken {} language file, the packs above it still load: {}", code, e.toString());
            }
        }
    }
}
