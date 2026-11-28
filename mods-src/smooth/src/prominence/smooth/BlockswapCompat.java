package prominence.smooth;

import corgitaco.blockswap.config.BlockSwapConfig;
import corgitaco.blockswap.util.TickHelper;
import net.minecraft.class_2248;
import net.minecraft.class_2680;
import net.minecraft.class_2818;
import net.minecraft.class_2826;

import java.util.Map;

/**
 * Block Swap's retro-gen (retro_gen = true; it swaps Modern Industrialization ores for Tech Reborn ones) remembers a
 * checked chunk only in memory, so every chunk loaded from disk is scanned again: 98 304 World.getBlockState calls
 * on the Server thread (1.3-1.8 s ticks when a dimension or a new area loads). A section's palette lists every state it
 * can contain, so if no palette has a block to swap the scan cannot change anything: mark the chunk done and skip it.
 * A palette that may contain one (or the global palette of a very mixed section) still gets the full original scan.
 * Intermediary: class_2826 ChunkSection (method_19523 hasAny(Predicate<BlockState>)), class_2680 BlockState (method_26204 getBlock).
 */
public final class BlockswapCompat {
    static volatile long skipped, scanned;

    private BlockswapCompat() {
    }

    /** true = nothing to swap in this chunk: it was marked checked and the scan can be skipped */
    public static boolean skipRetroGen(class_2826[] sections, class_2818 chunk) {
        if (!SmoothConfig.blockswapPaletteCheck || sections == null) {
            return false;
        }
        BlockSwapConfig config = BlockSwapConfig.getConfig(false);
        if (!config.retroGen() || ((TickHelper) chunk).markTickDirty()) {
            return false; // the original returns at once anyway
        }
        Map<class_2248, class_2248> blocks = config.blockBlockMap();
        Map<class_2680, class_2680> states = config.blockStateBlockStateMap();
        for (class_2826 section : sections) {
            if (section != null && section.method_19523(s -> blocks.containsKey(s.method_26204()) || states.containsKey(s))) {
                scanned++;
                return false;
            }
        }
        ((TickHelper) chunk).setTickDirty();
        skipped++;
        return true;
    }
}
