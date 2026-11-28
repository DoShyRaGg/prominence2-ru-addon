package prominence.smooth.mixin;

import it.unimi.dsi.fastutil.ints.Int2ObjectLinkedOpenHashMap;
import it.unimi.dsi.fastutil.objects.Object2IntMap;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;
import prominence.smooth.IrisCompat;

/** Iris: the block state -> shader id table is built once per loaded shader pack, not on every dimension change. */
@Mixin(targets = "net.irisshaders.iris.shaderpack.materialmap.BlockMaterialMapping", remap = false)
public abstract class IrisBlockIdMixin {
    @SuppressWarnings({"rawtypes", "unchecked"})
    @Inject(method = "createBlockStateIdMap", at = @At("HEAD"), cancellable = true, require = 0)
    private static void prominence$cachedIds(Int2ObjectLinkedOpenHashMap blocks, Int2ObjectLinkedOpenHashMap tags, CallbackInfoReturnable<Object2IntMap> cir) {
        Object2IntMap hit = IrisCompat.cachedIds(blocks, tags);
        if (hit != null) {
            cir.setReturnValue(hit);
        }
    }

    @SuppressWarnings({"rawtypes", "unchecked"})
    @Inject(method = "createBlockStateIdMap", at = @At("RETURN"), require = 0)
    private static void prominence$storeIds(Int2ObjectLinkedOpenHashMap blocks, Int2ObjectLinkedOpenHashMap tags, CallbackInfoReturnable<Object2IntMap> cir) {
        IrisCompat.store(blocks, tags, cir.getReturnValue());
    }
}
