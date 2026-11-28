package prominence.smooth.mixin;

import net.minecraft.class_18;
import net.minecraft.class_2487;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;
import prominence.smooth.SavedDataWriter;

import java.io.File;
import java.io.IOException;

/** PersistentState.save(File): the compressed write goes to the background writer (see SavedDataWriter) */
@Mixin(value = class_18.class, remap = false)
public abstract class SavedDataMixin {
    @Redirect(method = "method_17919(Ljava/io/File;)V", require = 0,
            at = @At(value = "INVOKE", target = "Lnet/minecraft/class_2507;method_30614(Lnet/minecraft/class_2487;Ljava/io/File;)V"))
    private void prominence$writeInBackground(class_2487 nbt, File file) throws IOException {
        SavedDataWriter.write(nbt, file);
    }
}
