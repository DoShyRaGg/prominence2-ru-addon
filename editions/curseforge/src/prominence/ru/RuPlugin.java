package prominence.ru;

import org.objectweb.asm.tree.ClassNode;
import org.spongepowered.asm.mixin.extensibility.IMixinConfigPlugin;
import org.spongepowered.asm.mixin.extensibility.IMixinInfo;

import java.util.List;
import java.util.Set;

/**
 * Turns the mixins off where the same work is already done (Compat): all of them with the addon; with Performance
 * &amp; Stability Fixes alone, the hash translation from 1.5.5 on and the other text fixes in any version.
 */
public class RuPlugin implements IMixinConfigPlugin {
    private static final org.apache.logging.log4j.Logger LOG = org.apache.logging.log4j.LogManager.getLogger("prominence_ru");
    private static final Set<String> HASH = Set.of("FtbQuestTextMixin", "FtbQuestDescriptionMixin", "PuffishSkillTextMixin", "PuffishCategoryTextMixin");
    private static final Set<String> PERF_FIXES_HAS = Set.of("LangFileMixin", "TierifyReforgeSoundMixin", "DfrTextMixin", "PatchouliOrdinalMixin");
    private boolean reported;

    @Override
    public void onLoad(String mixinPackage) {
    }

    @Override
    public String getRefMapperConfig() {
        return null;
    }

    @Override
    public boolean shouldApplyMixin(String targetClassName, String mixinClassName) {
        String name = mixinClassName.substring(mixinClassName.lastIndexOf('.') + 1);
        if (!reported) {
            reported = true;
            if (Compat.addon())
                LOG.info("[prominence_ru] the Prominence II RU addon is installed: its translation is used, this mod's mixins are off");
            else if (Compat.perfFixes(null))
                LOG.info("[prominence_ru] Performance & Stability Fixes {} is installed: the mixins it already has are off here", Compat.perfFixesVersion());
        }
        if (Compat.addon()) return false;
        if (HASH.contains(name)) return !Compat.perfFixes("1.5.5");
        if (PERF_FIXES_HAS.contains(name)) return !Compat.perfFixes(null);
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
    }
}
