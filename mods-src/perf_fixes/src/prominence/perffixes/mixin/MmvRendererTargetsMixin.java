package prominence.perffixes.mixin;

import net.minecraft.class_882;
import net.minecraft.class_884;
import net.minecraft.class_929;
import net.minecraft.class_932;
import net.minecraft.class_941;
import net.minecraft.class_946;
import net.minecraft.class_949;
import net.minecraft.class_968;
import net.minecraft.class_969;
import org.spongepowered.asm.mixin.Mixin;

/**
 * Empty on purpose: it makes Mixin call PerfPlugin.postApply for the renderers More Mob Variants mixes into
 * (cat, chicken, cow, pig, sheep, skeleton, spider, zombie, wolf). Priority 5000 so it is applied after MMV's
 * mixins (default 1000) and their merged onGetTexture handlers already exist when the plugin rewrites them.
 */
@Mixin(value = {class_929.class, class_882.class, class_884.class, class_932.class, class_941.class, class_946.class,
        class_949.class, class_968.class, class_969.class}, priority = 5000, remap = false)
public abstract class MmvRendererTargetsMixin {
}
