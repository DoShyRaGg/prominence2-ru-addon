package prominence.smooth;

import net.minecraft.class_310;
import net.minecraft.class_434;
import net.minecraft.class_435;
import net.minecraft.class_638;
import net.minecraft.class_761;

/**
 * The fixes. Intermediary: class_761 WorldRenderer (method_3279 reload, method_18146 scheduleBlockRenders),
 * class_638 ClientWorld (method_23784 reloadColor, method_31607 getBottomY, method_31600 getTopY),
 * class_310 MinecraftClient (field_1690 options, method_42503 view distance option, method_1493 isPaused).
 */
public final class SmoothHooks {
    static volatile boolean seasonHookSeen, pauseHookSeen, ambientHookSeen;

    static volatile int loadingScreenSavesSkipped;
    private static long lastPauseSave;
    private static boolean pauseSavePending;

    private SmoothHooks() {
    }

    /**
     * Serene Seasons calls WorldRenderer.reload() on every sub-season change to refresh grass and leaf colours: the
     * renderer is torn down and every chunk is re-meshed at once (a multi-second freeze with pop-in). Clearing the
     * colour cache and marking the loaded sections dirty gives the same result gradually, in the background.
     */
    public static void seasonChanged(class_761 renderer) {
        seasonHookSeen = true;
        class_310 mc = class_310.method_1551();
        if (!SmoothConfig.seasonChangeWithoutReload || mc.field_1687 == null || mc.field_1724 == null) {
            renderer.method_3279();
            return;
        }
        try {
            class_638 world = mc.field_1687;
            world.method_23784();
            int r = (mc.field_1690.method_42503().method_41753() + 2) * 16;
            int x = (int) mc.field_1724.method_23317(), z = (int) mc.field_1724.method_23321();
            renderer.method_18146(x - r, world.method_31607(), z - r, x + r, world.method_31600() - 1, z + r);
            FreezeRecorder.note("season change: chunks within " + r + " blocks re-meshed in the background (no renderer reload)");
        } catch (Throwable t) {
            renderer.method_3279();
        }
    }

    /** pause transition: true = do the vanilla full save now */
    public static boolean pauseSaveNow() {
        pauseHookSeen = true;
        if (SmoothConfig.noSaveOnLoadingScreens) {
            // ProgressScreen (class_435) pauses the game while a respawn/dimension change loads: that is not the player
            // pausing, and a full save of all ~40 dimensions there only delays the new dimension's chunks
            Object screen = class_310.method_1551().field_1755;
            if (screen instanceof class_435 || screen instanceof class_434) {
                loadingScreenSavesSkipped++;
                return false;
            }
        }
        long now = System.nanoTime();
        long min = SmoothConfig.pauseSaveMinIntervalSec * 1_000_000_000L;
        if (min == 0 || lastPauseSave == 0 || now - lastPauseSave >= min) {
            lastPauseSave = now;
            pauseSavePending = false;
            return true;
        }
        pauseSavePending = true; // saved a moment ago: wait, and save later if the game is still paused
        return false;
    }

    /** every integrated-server tick: true = the skipped pause save is due and the game is still paused */
    public static boolean pauseSaveDue() {
        if (!pauseSavePending) {
            return false;
        }
        if (!class_310.method_1551().method_1493()) {
            pauseSavePending = false; // unpaused: autosave takes over again
            return false;
        }
        long now = System.nanoTime();
        if (now - lastPauseSave >= SmoothConfig.pauseSaveMinIntervalSec * 1_000_000_000L) {
            lastPauseSave = now;
            pauseSavePending = false;
            return true;
        }
        return false;
    }

    /** Sodium: should a block update near the camera block the frame? (the player's own changes arrive as "important" anyway) */
    public static boolean ambientRebuildsInBackground() {
        ambientHookSeen = true;
        return SmoothConfig.ambientRebuildsNonBlocking;
    }
}
