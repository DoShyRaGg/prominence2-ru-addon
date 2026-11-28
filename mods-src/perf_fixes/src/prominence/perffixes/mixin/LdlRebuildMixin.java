package prominence.perffixes.mixin;

import dev.lambdaurora.lambdynlights.mixin.LevelRendererAccessor;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;
import prominence.perffixes.LdlBackgroundRebuild;

/** Marks the chunk rebuilds LambDynLights 4.4 requests, see {@link LdlBackgroundRebuild}. */
@Mixin(targets = "dev.lambdaurora.lambdynlights.LambDynLights", remap = false)
public abstract class LdlRebuildMixin {
    @Redirect(method = "scheduleChunkRebuild(Lnet/minecraft/class_761;III)V", require = 0,
            at = @At(value = "INVOKE", target = "Ldev/lambdaurora/lambdynlights/mixin/LevelRendererAccessor;lambdynlights$scheduleChunkRebuild(IIIZ)V"))
    private static void prominence$backgroundRebuild(LevelRendererAccessor renderer, int x, int y, int z, boolean important) {
        LdlBackgroundRebuild.depth++;
        try {
            renderer.lambdynlights$scheduleChunkRebuild(x, y, z, important);
        } finally {
            LdlBackgroundRebuild.depth--;
        }
    }
}
