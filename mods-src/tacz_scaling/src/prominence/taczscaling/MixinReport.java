package prominence.taczscaling;

import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.ArrayList;
import java.util.List;
import java.util.Set;
import java.util.concurrent.ConcurrentHashMap;
import net.fabricmc.loader.api.FabricLoader;
import org.apache.logging.log4j.LogManager;
import org.apache.logging.log4j.Logger;
import org.objectweb.asm.tree.ClassNode;
import org.spongepowered.asm.mixin.extensibility.IMixinConfigPlugin;
import org.spongepowered.asm.mixin.extensibility.IMixinInfo;

/**
 * The mixins that used to be in a required config (a target renamed by a TaCZ or Minecraft update crashed the game at
 * start) are optional now; this makes their failure loud instead of silent. As the config plugin it notes every mixin
 * that really applied; check() then loads the target classes (without initialising them, the mixins apply on load) and
 * compares: a missing one gets an ERROR line "MIXIN NOT APPLIED", logs/prominence_mixins_<modid>.json (read by the
 * addon core on the next launch: log line + a one-time window) and a toast on the title screen.
 */
public final class MixinReport implements IMixinConfigPlugin {
    static final String MOD = "prominence_tacz_scaling";
    static final Logger LOG = LogManager.getLogger(MOD);
    static final Set<String> APPLIED = ConcurrentHashMap.newKeySet();
    private static volatile String[] toast; // {title fallback, body fallback, count} once something is missing

    record Expect(String mixin, String target, String effect, String effectRu) {
    }

    static final List<Expect> EXPECTED = List.of(
            new Expect("KineticBulletMixin", "com.tacz.guns.entity.EntityKineticBullet",
                    "firearm damage does not grow with the ranged damage attribute and skills",
                    "урон огнестрела не растёт с атрибутом дальнего урона и навыками"),
            new Expect("PlayerAttributesMixin", "net.minecraft.class_1657",
                    "the firearms skill trees' attributes are not given to the player",
                    "атрибуты деревьев навыков огнестрела не выдаются игроку"),
            new Expect("SkillsDasMixin", "net.sweenus.simplyskills.util.DynamicDamage",
                    "points in the firearms trees count in Simply Skills mob scaling again",
                    "очки деревьев огнестрела снова учитываются в усилении мобов Simply Skills"));

    // ------------------------------------------------------------------ config plugin

    @Override
    public void onLoad(String mixinPackage) {
    }

    @Override
    public String getRefMapperConfig() {
        return null;
    }

    @Override
    public boolean shouldApplyMixin(String targetClassName, String mixinClassName) {
        return true;
    }

    @Override
    public void acceptTargets(Set<String> myTargets, Set<String> otherTargets) {
    }

    @Override
    public List<String> getMixins() {
        return null;
    }

    @Override
    public void preApply(String targetClassName, ClassNode targetClass, String mixinClassName, IMixinInfo mixinInfo) {
    }

    @Override
    public void postApply(String targetClassName, ClassNode targetClass, String mixinClassName, IMixinInfo mixinInfo) {
        APPLIED.add(mixinClassName.substring(mixinClassName.lastIndexOf('.') + 1));
    }

    // ------------------------------------------------------------------ check

    /** after the mods are loaded: load each target, compare, report */
    static void check() {
        List<Expect> missing = new ArrayList<>();
        int checked = 0;
        for (Expect e : EXPECTED) {
            try {
                Class.forName(e.target(), false, MixinReport.class.getClassLoader());
            } catch (Throwable t) { // the target mod is not installed: nothing to fix there
                LOG.info("[" + MOD + "] mixin check: {} skipped, {} not present", e.mixin(), e.target());
                continue;
            }
            checked++;
            if (!APPLIED.contains(e.mixin())) missing.add(e);
        }
        for (Expect e : missing) {
            LOG.error("[" + MOD + "] MIXIN NOT APPLIED: {} -> {} (target {}; probably a mod update changed it)", e.mixin(), e.effect(), e.target());
        }
        if (missing.isEmpty()) LOG.info("[" + MOD + "] mixin check: all {} checked mixins applied", checked);
        write(missing, checked);
        if (!missing.isEmpty()) {
            toast = new String[] {"Prominence addon: " + missing.size() + " fix(es) not applied",
                    "Firearms scaling is affected. Details: logs/latest.log, \"MIXIN NOT APPLIED\"", String.valueOf(missing.size())};
        }
    }

    private static void write(List<Expect> missing, int checked) {
        try {
            String version = FabricLoader.getInstance().getModContainer(MOD).map(m -> m.getMetadata().getVersion().getFriendlyString()).orElse("?");
            StringBuilder b = new StringBuilder("{\n  \"mod\": \"" + MOD + "\",\n  \"version\": \"" + version + "\",\n  \"time\": \""
                    + LocalDateTime.now().format(DateTimeFormatter.ISO_LOCAL_DATE_TIME).substring(0, 19) + "\",\n  \"expected\": " + checked
                    + ",\n  \"missing\": [");
            for (int i = 0; i < missing.size(); i++) {
                Expect e = missing.get(i);
                b.append(i == 0 ? "\n" : ",\n").append("    {\"mixin\": \"").append(e.mixin()).append("\", \"target\": \"").append(e.target())
                        .append("\", \"effect\": \"").append(e.effect()).append("\", \"effect_ru\": \"").append(e.effectRu()).append("\"}");
            }
            b.append(missing.isEmpty() ? "]\n}\n" : "\n  ]\n}\n");
            Path p = FabricLoader.getInstance().getGameDir().resolve("logs").resolve("prominence_mixins_" + MOD + ".json");
            Files.createDirectories(p.getParent());
            Files.writeString(p, b.toString(), StandardCharsets.UTF_8);
        } catch (Throwable t) {
            LOG.warn("[" + MOD + "] mixin check: could not write the report: {}", t.toString());
        }
    }

    /** from TitleToastMixin, every title screen frame: one toast once the loading overlay is gone */
    public static void titleFrame() {
        String[] t = toast;
        if (t == null) return;
        net.minecraft.class_310 mc = net.minecraft.class_310.method_1551();
        if (mc.method_18506() != null) return; // the resource loading overlay is still up
        toast = null;
        net.minecraft.class_370.method_27024(mc.method_1566(), net.minecraft.class_370.class_371.field_39915,
                net.minecraft.class_2561.method_48322("prominence.mixins.toast.title", t[0], t[2]),
                net.minecraft.class_2561.method_48322("prominence.mixins.toast.body.tacz", t[1]));
    }
}
