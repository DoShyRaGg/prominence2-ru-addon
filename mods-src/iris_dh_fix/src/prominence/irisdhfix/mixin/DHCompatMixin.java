package prominence.irisdhfix.mixin;

import net.irisshaders.iris.compat.dh.DHCompat;
import net.irisshaders.iris.uniforms.CapturedRenderingState;
import org.joml.Matrix4f;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * Iris 1.7.6 builds the Distant Horizons projection (the dhProjection uniform that shader packs use to draw LODs)
 * as a clean perspective from the frame's FOV and aspect only: new Matrix4f().setPerspective(fov, aspect, near, far).
 * In 1.20.1 the frame projection also carries view bobbing, hurt shake, nausea and anything mods add to it
 * (TACZ camera animations, aiming), so LODs and normal chunks drift apart - a seam at the vanilla render distance.
 *
 * Fix: keep the real frame projection M and only replace its depth row with DH's near/far planes. With M = P * B
 * (P a perspective, B affine), row3(M) = -row2(B), so the depth row for new planes is -A * row3(M) + (0, 0, 0, B')
 * where A = (f + n) / (n - f) and B' = 2fn / (n - f). Rows 0, 1 and 3 stay untouched, so LODs land on exactly the
 * same screen pixels as chunks.
 */
@Mixin(value = DHCompat.class, remap = false)
public abstract class DHCompatMixin {
    @Shadow
    private static boolean dhPresent;

    @Inject(method = "getProjection", at = @At("HEAD"), cancellable = true)
    private static void prominence$fullProjection(CallbackInfoReturnable<Matrix4f> cir) {
        if (!dhPresent) {
            return;
        }
        Matrix4f m = new Matrix4f(CapturedRenderingState.INSTANCE.getGbufferProjection());
        float n = DHCompat.getNearPlane();
        float f = DHCompat.getFarPlane();
        if (!(n > 0f) || !(f > n)) {
            return;  // DH not ready yet: fall back to Iris' own matrix
        }
        float a = (f + n) / (n - f);
        float b = 2f * f * n / (n - f);
        // JOML: mCR = column C, row R. Depth row = row 2, w row = row 3.
        m.m02(-a * m.m03());
        m.m12(-a * m.m13());
        m.m22(-a * m.m23());
        m.m32(-a * m.m33() + b);
        cir.setReturnValue(m);
    }
}
