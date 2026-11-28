package prominence.perffixes.mixin;

import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * Spell Engine 0.15.12 HudRenderHelper.render builds the spell hotbar's preview ("mock") view model on every frame,
 * before it knows whether the HUD editor is open, and then replaces it with the real one. The mock resolves icon
 * textures through SpellRender.iconTexture, which Spellblade Next and Invoke both hook: about 1% of the render thread
 * in the 2026-11-10 profiles. The mock never changes, so build it once and hand back the same instance.
 */
@Mixin(targets = "net.spell_engine.client.gui.HudRenderHelper$SpellHotBarWidget$ViewModel", remap = false)
public abstract class SpellHudMockMixin {
    @Unique
    private static Object prominence$mock;

    @Inject(method = "mock", at = @At("HEAD"), cancellable = true, require = 0)
    @SuppressWarnings({"rawtypes", "unchecked"})
    private static void prominence$cachedMock(CallbackInfoReturnable cir) {
        Object cached = prominence$mock;
        if (cached != null) cir.setReturnValue(cached);
    }

    @Inject(method = "mock", at = @At("RETURN"), require = 0)
    @SuppressWarnings("rawtypes")
    private static void prominence$storeMock(CallbackInfoReturnable cir) {
        if (prominence$mock == null) prominence$mock = cir.getReturnValue();
    }
}
