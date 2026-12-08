package prominence.perffixes;

import org.spongepowered.asm.mixin.MixinEnvironment;
import org.spongepowered.asm.mixin.Mixins;
import org.spongepowered.asm.mixin.extensibility.IMixinConfig;
import org.spongepowered.asm.mixin.refmap.IReferenceMapper;
import org.spongepowered.asm.mixin.refmap.ReferenceMapper;
import org.spongepowered.asm.mixin.transformer.Config;

import java.lang.reflect.Field;
import java.util.ArrayList;
import java.util.Collection;
import java.util.List;

/**
 * Necronomicon 1.6.0 (Fabric, 1.20.1) ships its refmap (necronomicon-fabric-1.20.1-fabric-refmap.json) but its
 * necronomicon-common.mixins.json has no "refmap" entry, so its two injections look for Mojang names (getHoverName,
 * getGameInformation) and fail on every start ("No refMap loaded", issue #5). Called from PerfPlugin.onLoad, i.e. while
 * Mixin selects the configs and before any mixin is prepared or applied: points Necronomicon's config at the refmap
 * that is already in its own jar. A config selected before ours has left Mixins.getConfigs() and waits in the
 * processor's pendingConfigs: its (empty) mapper is replaced; one not selected yet only gets the refmap name. Does
 * nothing when the config is missing or already names a refmap (fixed upstream).
 */
final class NecronomiconRefmap {
    static final String CONFIG = "necronomicon-common.mixins.json";
    static final String REFMAP = "necronomicon-fabric-1.20.1-fabric-refmap.json";

    private NecronomiconRefmap() {
    }

    static void apply(org.apache.logging.log4j.Logger log) {
        try {
            Object mc = find();
            if (mc == null) {
                log.info("Necronomicon: no {} among the mixin configs, nothing to do", CONFIG);
                return;
            }
            // a config without "refmap" gets Mixin's default name (mixin.refmap.json) on selection and an empty mapper
            Field conf = field(mc.getClass(), "refMapperConfig");
            Field mapper = field(mc.getClass(), "refMapper");
            Object cur = conf.get(mc), m = mapper.get(mc);
            if (cur != null && !"mixin.refmap.json".equals(cur) || m instanceof IReferenceMapper r && !r.isDefault()) {
                log.info("Necronomicon: its mixin config already has a refmap ({}), nothing to do", cur);
                return;
            }
            if (NecronomiconRefmap.class.getClassLoader().getResource(REFMAP) == null) {
                log.info("Necronomicon: no {} on the classpath (another version?), left as is", REFMAP);
                return;
            }
            conf.set(mc, REFMAP);
            boolean selected = m != null;
            if (selected) mapper.set(mc, ReferenceMapper.read(REFMAP));
            log.info("Necronomicon: mixin config pointed at {} ({})", REFMAP, selected ? "mapper replaced" : "before its selection");
        } catch (Throwable t) {
            log.warn("Necronomicon refmap fix skipped: {}", t.toString());
        }
    }

    /** Necronomicon's MixinConfig: not selected yet (Mixins.getConfigs) or selected and waiting (processor lists). */
    private static Object find() throws ReflectiveOperationException {
        for (Config cfg : Mixins.getConfigs()) {
            if (CONFIG.equals(cfg.getName())) return cfg.getConfig();
        }
        Object transformer = MixinEnvironment.getCurrentEnvironment().getActiveTransformer();
        if (transformer == null) return null;
        Object processor = field(transformer.getClass(), "processor").get(transformer);
        List<Object> all = new ArrayList<>();
        for (String list : new String[]{"pendingConfigs", "configs"}) {
            all.addAll((Collection<?>) field(processor.getClass(), list).get(processor));
        }
        for (Object o : all) {
            if (o instanceof IMixinConfig c && CONFIG.equals(c.getName())) return o;
        }
        return null;
    }

    private static Field field(Class<?> k, String name) throws NoSuchFieldException {
        for (Class<?> c = k; c != null; c = c.getSuperclass()) {
            try {
                Field f = c.getDeclaredField(name);
                f.setAccessible(true);
                return f;
            } catch (NoSuchFieldException ignored) {
            }
        }
        throw new NoSuchFieldException(k.getName() + "." + name);
    }
}
