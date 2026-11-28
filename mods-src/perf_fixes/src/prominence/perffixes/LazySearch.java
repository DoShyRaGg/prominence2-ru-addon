package prominence.perffixes;

import net.minecraft.class_1123;
import net.minecraft.class_1124;

import java.util.List;

/** A vanilla search tree that is built on its first search (and rebuilt on the first search after a reload). See LazySearchMixin. */
public final class LazySearch<T> implements class_1123<T> {
    private final class_1124.class_7456<T> factory;
    private final List<T> values;
    private class_1123<T> built;
    private boolean stale = true;

    public LazySearch(class_1124.class_7456<T> factory, List<T> values) {
        this.factory = factory;
        this.values = values;
    }

    @Override
    public void method_4799() {
        this.stale = true;
    }

    @Override
    public List<T> method_4810(String text) {
        if (this.stale) {
            long t0 = System.nanoTime();
            if (this.built == null) {
                this.built = this.factory.apply(this.values);
            }
            this.built.method_4799();
            this.stale = false;
            org.apache.logging.log4j.LogManager.getLogger("prominence_perf_fixes")
                    .info("[prominence_perf_fixes] vanilla search tree ({} entries) built on first search in {} ms",
                            this.values.size(), (System.nanoTime() - t0) / 1_000_000L);
        }
        return this.built.method_4810(text);
    }
}
