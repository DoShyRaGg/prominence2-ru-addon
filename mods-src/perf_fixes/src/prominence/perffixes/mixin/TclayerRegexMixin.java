package prominence.perffixes.mixin;

import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

import java.util.concurrent.ConcurrentHashMap;
import java.util.regex.Pattern;

/**
 * Accessories' Trinkets compatibility layer (tclayer 3.8.1-beta.14) maps every slot name through
 * WrappingTrinketsUtils.filterGroupInfo = value.replaceAll("(trinket_group_).*-", ""), and String.replaceAll compiles
 * the regex again on every call. Every Trinkets API query (Spell Engine's spell HUD, Botania, Icarus, BetterEnd
 * elytra, Artifacts, Winterly...) runs it for every slot, many times per frame: 1.6% of the render thread in the
 * 2026-11-10 profiles. The function is pure, so precompile the pattern and remember the results (the slot name set
 * is small; the cache is capped anyway).
 */
@Mixin(targets = "dev.emi.trinkets.compat.WrappingTrinketsUtils", remap = false)
public abstract class TclayerRegexMixin {
    @Unique
    private static final Pattern PROMINENCE$GROUP_PREFIX = Pattern.compile("(trinket_group_).*-");
    @Unique
    private static final ConcurrentHashMap<String, String> PROMINENCE$CACHE = new ConcurrentHashMap<>();

    @Inject(method = "filterGroupInfo", at = @At("HEAD"), cancellable = true, require = 0)
    private static void prominence$cachedFilter(String value, CallbackInfoReturnable<String> cir) {
        if (value == null) return;
        String result = PROMINENCE$CACHE.get(value);
        if (result == null) {
            result = PROMINENCE$GROUP_PREFIX.matcher(value).replaceAll("");
            if (PROMINENCE$CACHE.size() < 4096) PROMINENCE$CACHE.put(value, result);
        }
        cir.setReturnValue(result);
    }
}
