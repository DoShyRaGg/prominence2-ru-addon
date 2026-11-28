package prominence.smooth.mixin;

import net.minecraft.class_1011;
import net.minecraft.class_7764;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Accessor;

/** SpriteContents.originalImage (the sprite's full-size image, kept in memory while the atlas is loaded) */
@Mixin(value = class_7764.class, remap = false)
public interface SpriteContentsAccessor {
    @Accessor(value = "field_40539", remap = false)
    class_1011 getProminenceImage();
}
