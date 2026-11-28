package prominence.smooth;

import dev.ftb.mods.ftbchunks.client.FTBChunksClientConfig;
import dev.ftb.mods.ftbchunks.client.gui.ChunkScreen;
import dev.ftb.mods.ftblibrary.ui.ScreenWrapper;
import net.minecraft.class_310;

/**
 * FTB Chunks rebuilds its minimap texture in renderHud (15x15 chunks from the map regions, loading regions from disk
 * under a lock its map thread holds) and only then returns because the minimap is switched off (minimap.enabled = false
 * here; Xaero's minimap is used). Skipping that rebuild while the minimap is off changes nothing on screen, EXCEPT the
 * claim screen (ChunkScreen, "Claim Manager"): it draws that same minimap texture under its chunk grid, so while it is
 * open the rebuild runs (v1.4.2; before that the claim map was an empty grid). The rebuild flag is never cleared while
 * skipped, so the texture is built as soon as the screen opens.
 */
public final class FtbCompat {
    static volatile boolean used;

    private FtbCompat() {
    }

    public static boolean minimapHidden() {
        if (!SmoothConfig.ftbSkipHiddenMinimap) {
            return false;
        }
        used = true;
        if (Boolean.TRUE.equals(FTBChunksClientConfig.MINIMAP_ENABLED.get())) {
            return false;
        }
        return !claimScreenOpen();
    }

    /** class_310.field_1755 = MinecraftClient.currentScreen; FTB Library wraps its screens in ScreenWrapper */
    private static boolean claimScreenOpen() {
        try {
            class_310 mc = class_310.method_1551();
            return mc != null && mc.field_1755 instanceof ScreenWrapper w && w.getGui() instanceof ChunkScreen;
        } catch (Throwable t) {
            return true; // unknown: rebuild rather than show an empty map
        }
    }
}
