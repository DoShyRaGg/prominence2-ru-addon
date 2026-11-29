package prominence.perffixes.mixin;

import net.minecraft.class_276;
import net.minecraft.class_310;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import prominence.perffixes.PerfLog;

import java.lang.reflect.Method;

/**
 * TACZ-Refabricated adds a stencil buffer to the main framebuffer the first time it draws a gun or attachment model that
 * needs a stencil mask (scopes, e.g. in the gun smith table). Enabling it resizes the framebuffer, which recreates its
 * depth texture while Iris and Distant Horizons keep using the old one: DH terrain is then drawn through walls with
 * smeared streaks until the shader pack is reloaded. Enable the stencil once at startup, before any shader pipeline
 * exists, so TACZ's later call does nothing. Uses reflection, so it is a no-op when TACZ is not installed.
 */
@Mixin(value = class_310.class, remap = false)
public abstract class TaczStencilMixin {
    @Inject(method = "<init>", at = @At("RETURN"), require = 0)
    private void prominence$stencilAtStartup(CallbackInfo ci) {
        class_276 fb = ((class_310) (Object) this).method_1522();
        try {
            Method enabled = fb.getClass().getMethod("tacz$isStencilEnabled");
            if (!(Boolean) enabled.invoke(fb)) {
                fb.getClass().getMethod("tacz$enableStencil").invoke(fb);
                PerfLog.LOG.info("[prominence_perf_fixes] main framebuffer stencil enabled at startup (TACZ)");
            }
        } catch (NoSuchMethodException e) {
            // TACZ not installed
        } catch (Throwable t) {
            PerfLog.LOG.warn("[prominence_perf_fixes] could not enable TACZ stencil early: {}", t.toString());
        }
    }
}
