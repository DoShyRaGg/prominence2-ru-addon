package prominence.perffixes;

import net.minecraft.class_1297;
import net.minecraft.class_2487;

import java.lang.reflect.Field;
import java.lang.reflect.Method;

/**
 * More Mob Variants 1.3.1 renderer mixins (zombie, skeleton, spider, cat, chicken, cow, pig, sheep, wolf) pick the
 * texture by calling Entity.writeNbt (method_5647) on every mob, every frame, and then read one key, "VariantID".
 * A full writeNbt serializes the whole entity: attributes, brain, equipment, Cardinal Components and Fabric data
 * attachments (Accessories encodes its data through codecs). In the 2026-11-10 blood moon profile this was 1.7% of
 * the render thread.
 *
 * MMV's entity mixins keep the variant in a field of type MobVariant and write exactly
 * nbt.putString("VariantID", variant.getIdentifier().toString()), so this writes that one key straight from the field.
 * If the field cannot be found (another MMV version, another entity type) the original writeNbt runs instead.
 */
public final class MmvFast {
    private static final org.apache.logging.log4j.Logger LOG = org.apache.logging.log4j.LogManager.getLogger("prominence_perf_fixes");
    private static final String VARIANT_TYPE = "com.github.nyuppo.variant.MobVariant";
    private static final ClassValue<Field> FIELD = new ClassValue<>() {
        @Override
        protected Field computeValue(Class<?> type) {
            for (Class<?> c = type; c != null && c != Object.class; c = c.getSuperclass()) {
                for (Field f : c.getDeclaredFields()) {
                    if (f.getType().getName().equals(VARIANT_TYPE)) {
                        try {
                            f.setAccessible(true);
                            return f;
                        } catch (Throwable t) {
                            return null;
                        }
                    }
                }
            }
            return null;
        }
    };
    private static volatile Method getIdentifier;
    private static volatile boolean broken;

    private MmvFast() {
    }

    public static class_2487 writeNbt(class_1297 entity, class_2487 nbt) {
        if (!broken && entity != null && nbt != null) {
            try {
                Field field = FIELD.get(entity.getClass());
                if (field != null) {
                    Object variant = field.get(entity);
                    if (variant != null) {
                        Method m = getIdentifier;
                        if (m == null) {
                            m = variant.getClass().getMethod("getIdentifier");
                            getIdentifier = m;
                        }
                        nbt.method_10582("VariantID", String.valueOf(m.invoke(variant)));
                        return nbt;
                    }
                }
            } catch (Throwable t) {
                broken = true;
                LOG.warn("[prominence_perf_fixes] More Mob Variants fast path disabled, using writeNbt again: {}", t.toString());
            }
        }
        return entity.method_5647(nbt);
    }
}
