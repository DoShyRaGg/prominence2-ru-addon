package prominence.smooth.mixin;

import com.natamus.collective_common_fabric.functions.ConfigFunctions;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;
import prominence.smooth.IdListCache;

/**
 * Ore Harvester's per-world-load ore list: its isInIdList(list, id) calls go to the compiled-once cache (see IdListCache).
 * The redirect sits in the caller because Collective's ConfigFunctions is loaded before mixins can apply to it.
 */
@Mixin(targets = "com.serilum.oreharvester_common_fabric.processing.OreBlockLists", remap = false)
public abstract class IdListMixin {
    @Redirect(method = "processOreBlockLists(Lnet/minecraft/class_1937;)V", require = 0,
            at = @At(value = "INVOKE", target = "Lcom/natamus/collective_common_fabric/functions/ConfigFunctions;isInIdList(Ljava/lang/String;Ljava/lang/String;)Z"))
    private static boolean prominence$cachedIdList(String list, String id) {
        Boolean r = IdListCache.isInIdList(list, id);
        return r != null ? r : ConfigFunctions.isInIdList(list, id);
    }
}
