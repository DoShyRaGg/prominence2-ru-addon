package prominence.taczscaling;

import net.minecraft.class_310;
import net.minecraft.class_746;

/** client-only helpers (class_310 MinecraftClient, class_746 ClientPlayerEntity) */
public final class GunPerksClient {
    private static boolean logged;

    private GunPerksClient() {
    }

    /** camera recoil multiplier for the local player's held gun class, used by CameraRecoilMixin */
    public static float recoilFactor() {
        class_746 p = class_310.method_1551().field_1724; // MinecraftClient.getInstance().player
        if (p == null) {
            return 1f;
        }
        if (!logged) {
            logged = true;
            GunPerks.LOG.info("[prominence_tacz_scaling] gun recoil hook active");
        }
        String cls = GunClasses.ofStack(p.method_6047()); // getMainHandStack
        return (float) Math.max(0.1, 1.0 - GunAttrs.get(p, cls, GunAttrs.Stat.RECOIL));
    }
}
