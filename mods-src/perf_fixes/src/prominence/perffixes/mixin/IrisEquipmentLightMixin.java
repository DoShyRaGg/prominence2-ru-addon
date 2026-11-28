package prominence.perffixes.mixin;

import it.unimi.dsi.fastutil.objects.Object2IntFunction;
import net.irisshaders.iris.shaderpack.materialmap.NamespacedId;
import net.minecraft.class_1268;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import prominence.perffixes.EquipmentLight;

/**
 * Iris gives shader packs only the two held items (heldItemId/heldItemId2 and heldBlockLightValue/heldBlockLightValue2),
 * so light from trinkets, accessories, armor and the backpack light upgrade only worked through LambDynLights' remeshing.
 * When that equipment light is brighter than the off-hand item, present the off hand as a torch of that brightness:
 * the light value covers Complementary / Photon (no colored lights) / Insanity / Pastel / Hysteria, and the torch item id
 * (looked up in the active pack's item.properties) covers packs that pick handheld light by item id (Bliss, Photon
 * colored lights). Complementary adds both hands, the max keeps the off-hand item itself from being counted twice.
 */
@Mixin(targets = "net.irisshaders.iris.uniforms.IdMapUniforms$HeldItemSupplier", remap = false)
public abstract class IrisEquipmentLightMixin {
    @Shadow @Final private class_1268 hand;
    @Shadow @Final private Object2IntFunction<NamespacedId> itemIdMap;
    @Shadow private int intID;
    @Shadow private int lightValue;
    @Unique private int prominence$torchId = Integer.MIN_VALUE;

    @Inject(method = "update", at = @At("RETURN"), require = 0)
    private void prominence$equipmentLight(CallbackInfo ci) {
        if (hand == null || hand.ordinal() != 1) return;
        int equipment = EquipmentLight.get();
        if (equipment <= lightValue) return;
        lightValue = equipment;
        if (prominence$torchId == Integer.MIN_VALUE) {
            int id = -1;
            try {
                if (itemIdMap != null) id = itemIdMap.applyAsInt(new NamespacedId("minecraft", "torch"));
            } catch (Throwable ignored) {
            }
            prominence$torchId = id;
        }
        if (prominence$torchId >= 0) intID = prominence$torchId;
    }
}
