package prominence.smooth;

import com.mojang.blaze3d.systems.RenderSystem;
import net.minecraft.class_1011;
import net.minecraft.class_1058;
import net.minecraft.class_1059;
import net.minecraft.class_2960;
import net.minecraft.class_310;
import net.minecraft.class_7764;
import prominence.smooth.mixin.SpriteContentsAccessor;

/**
 * Xaero's minimap / world map ("accurate" block colours) averages each block's texture the first time it sees the
 * block state. It does that by looking the PNG up through the resource manager (every mod pack is asked) and
 * decoding it with ImageIO on the render thread: 83 frames of up to 1 s in a 6 h session. The same pixels are
 * already in memory as the block atlas sprite's original image, so the average is computed from there, with
 * Xaero's own sampling (min(w, h) square, step max(1, min(4, size / 8)), pixels with alpha <= 10 skipped).
 * Anything unusual (another thread, not in the block atlas, freed image, all black) goes back to Xaero's code.
 */
public final class XaeroColours {
    public static int fromAtlas;
    public static int fallback;

    private XaeroColours() {
    }

    /** Xaero's ARGB average for "ns:path.png" (a block atlas sprite id plus ".png"), or null to let Xaero read the file */
    public static Integer averageColour(class_2960 file, boolean rejectBlack) {
        if (!SmoothConfig.xaeroAtlasColours || !RenderSystem.isOnRenderThread()) {
            fallback++;
            return null;
        }
        try {
            String path = file.method_12832();
            if (!path.endsWith(".png")) {
                fallback++;
                return null;
            }
            class_2960 id = new class_2960(file.method_12836(), path.substring(0, path.length() - 4));
            class_1058 sprite = class_310.method_1551().method_1549(class_1059.field_5275).apply(id);
            class_7764 contents = sprite == null ? null : sprite.method_45851();
            if (contents == null || !id.equals(contents.method_45816())) {
                fallback++;
                return null;
            }
            class_1011 image = ((SpriteContentsAccessor) contents).getProminenceImage();
            int size = Math.min(image.method_4307(), image.method_4323());
            long r = 0, g = 0, b = 0, a = 0;
            int n = 0;
            if (size > 0) {
                int step = Math.max(1, Math.min(4, size / 8));
                int count = size / step;
                for (int i = 0; i < count; i++) {
                    for (int j = 0; j < count; j++) {
                        int abgr = image.method_4315(i * step, j * step);  // NativeImage stores ABGR
                        int alpha = abgr >>> 24;
                        if (abgr == 0 || alpha <= 10) {
                            continue;
                        }
                        r += abgr & 255;
                        g += (abgr >> 8) & 255;
                        b += (abgr >> 16) & 255;
                        a += alpha;
                        n++;
                    }
                }
            }
            if (n == 0) {
                n = 1;
            }
            int ar = (int) (r / n), ag = (int) (g / n), ab = (int) (b / n), aa = (int) (a / n);
            if (rejectBlack && ar == 0 && ag == 0 && ab == 0) {
                fallback++;
                return null;  // Xaero reports these itself (and falls back to the material colour)
            }
            fromAtlas++;
            return aa << 24 | ar << 16 | ag << 8 | ab;
        } catch (Throwable e) {
            fallback++;
            return null;
        }
    }
}
