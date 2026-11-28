package prominence.smooth.mixin;

import dev.ftb.mods.ftbchunks.client.FTBChunksClient;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;
import prominence.smooth.FtbCompat;

/**
 * FTB Chunks renderHud: "is a minimap texture rebuild scheduled?" answers no while the minimap is switched off, so the
 * 15x15-chunk rebuild (region loads under the map thread's lock) is skipped; the flag stays set, so switching the minimap
 * back on rebuilds it at once. The dimension bookkeeping before it is untouched. (180 = GETFIELD)
 */
@Mixin(value = FTBChunksClient.class, remap = false)
public abstract class FtbMinimapMixin {
    @Shadow
    private boolean updateMinimapScheduled;

    @Redirect(method = "renderHud(Lnet/minecraft/class_332;F)V", require = 0,
            at = @At(value = "FIELD", target = "Ldev/ftb/mods/ftbchunks/client/FTBChunksClient;updateMinimapScheduled:Z", opcode = 180))
    private boolean prominence$minimapRebuild(FTBChunksClient self) {
        return this.updateMinimapScheduled && !FtbCompat.minimapHidden();
    }
}
