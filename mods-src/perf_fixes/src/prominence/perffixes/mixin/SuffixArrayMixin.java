package prominence.perffixes.mixin;

import it.unimi.dsi.fastutil.ints.IntArrayList;
import it.unimi.dsi.fastutil.ints.IntList;
import net.minecraft.class_1128;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import prominence.perffixes.FastSuffixSort;

/**
 * SuffixArray.build (class_1128.method_4807) with counting sorts instead of a comparator quicksort; see FastSuffixSort.
 * EMI's search bake ("Baking search", 36 s at the 2026-11-24 join) and vanilla's creative / recipe book search use it.
 * Fields: field_5505 characters, field_5504 suffix -> object index, field_5506 suffix -> offset in text, field_5502 max text length.
 * Any failure (or the no-round case) leaves the call to vanilla.
 */
@Mixin(value = class_1128.class, remap = false)
public abstract class SuffixArrayMixin {
    @Shadow
    @Final
    private IntList field_5505;
    @Shadow
    private IntList field_5504;
    @Shadow
    private IntList field_5506;
    @Shadow
    private int field_5502;

    @Inject(method = "method_4807()V", at = @At("HEAD"), cancellable = true, require = 0)
    private void prominence$fastBuild(CallbackInfo ci) {
        long t0 = System.nanoTime();
        int[] sa;
        int[] rounds = new int[1];
        int n = this.field_5505.size();
        try {
            sa = FastSuffixSort.sort(this.field_5505.toIntArray(), this.field_5502, rounds);
            if (sa == null) {
                return;
            }
            IntList objs = this.field_5504;
            IntList offs = this.field_5506;
            IntArrayList newObjs = new IntArrayList(objs.size());
            IntArrayList newOffs = new IntArrayList(offs.size());
            for (int p : sa) {
                newObjs.add(objs.getInt(p));
                newOffs.add(offs.getInt(p));
            }
            this.field_5504 = newObjs;
            this.field_5506 = newOffs;
        } catch (Throwable e) {
            org.apache.logging.log4j.LogManager.getLogger("prominence_perf_fixes")
                    .warn("[prominence_perf_fixes] fast search index failed, vanilla sort runs instead: {}", e.toString());
            return;
        }
        ci.cancel();
        long ms = (System.nanoTime() - t0) / 1_000_000L;
        if (ms >= 200 || n >= 1_000_000) {
            org.apache.logging.log4j.LogManager.getLogger("prominence_perf_fixes")
                    .info("[prominence_perf_fixes] search index: {} chars, {} rounds, sorted in {} ms on {}", n, rounds[0], ms, Thread.currentThread().getName());
        }
    }
}
